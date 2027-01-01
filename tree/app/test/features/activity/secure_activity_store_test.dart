import 'package:flutter_test/flutter_test.dart';
import 'package:majlis_app/features/activity/activity.dart';
import 'package:majlis_app/features/security/secure_key_store.dart';

// Q112: SecureActivityStore (Q108 packet option A) — SaveStore
// over the device KeyStore, shipped as the durable backend for
// DurableActivityRepository in main.dart. The rules under test
// are the anti-fake ones from the packet: dotted key accepted,
// the repository's slash default rejected loudly (never silently
// rewritten), keysWithPrefix throws instead of faking an empty
// list, an over-cap write throws and writes nothing (never
// truncates), and a backend write failure keeps the decision
// queued through the whole adapter stack (planted fake-true
// probe re-pinned here, first pinned at repository level in Q97).
// The backend here is a fake KeyStore behind the real
// NamespacedKeyStore rules; real-device secure storage is
// NOT TESTED (no android/ios platform folders yet).

ActivityEvent _event(String id) => ActivityEvent(
  id: id,
  screenId: 'approvals',
  kind: ActivityKind.approval,
  title: 'title $id',
  actor: 'agent',
  at: DateTime.utc(2026, 12, 31, 12),
  detail: 'detail $id',
);

/// KeyStore double: raw map, can be told to fail writes, counts
/// them so "writes nothing" is exact.
class _FakeKeyStore implements KeyStore {
  final Map<String, String> values = {};
  bool failWrites = false;
  int writes = 0;

  @override
  Future<void> write(String key, String value) async {
    writes++;
    if (failWrites) throw StateError('planted write failure');
    values[key] = value;
  }

  @override
  Future<String?> read(String key) async => values[key];

  @override
  Future<void> delete(String key) async => values.remove(key);

  @override
  Future<bool> contains(String key) async => values.containsKey(key);
}

DurableActivityRepository _repoOver(
  _FakeKeyStore backend, {
  int? maxDocumentBytes,
}) => DurableActivityRepository(
  SecureActivityStore(
    NamespacedKeyStore(backend),
    maxDocumentBytes:
        maxDocumentBytes ?? SecureActivityStore.defaultMaxDocumentBytes,
  ),
  storageKey: SecureActivityStore.storageKey,
);

void main() {
  group('SecureActivityStore', () {
    test('storage key is the dotted activity.v1', () {
      expect(SecureActivityStore.storageKey, 'activity.v1');
    });

    test('dotted key round-trips under the majlis namespace', () async {
      final backend = _FakeKeyStore();
      final store = SecureActivityStore(NamespacedKeyStore(backend));
      await store.write(SecureActivityStore.storageKey, '{"v":1}');
      expect(backend.values, {'majlis.activity.v1': '{"v":1}'});
      expect(await store.read(SecureActivityStore.storageKey), '{"v":1}');
      expect(await store.read('activity.missing'), isNull);
    });

    test('slash key (repository default) throws, writes nothing', () async {
      final backend = _FakeKeyStore();
      final store = SecureActivityStore(NamespacedKeyStore(backend));
      // The Q108 trap: wiring DurableActivityRepository's default
      // key into the key store must fail loudly, never be
      // silently rewritten to a different key.
      expect(DurableActivityRepository.defaultStorageKey, contains('/'));
      await expectLater(
        store.write(DurableActivityRepository.defaultStorageKey, '{}'),
        throwsArgumentError,
      );
      await expectLater(
        store.read(DurableActivityRepository.defaultStorageKey),
        throwsArgumentError,
      );
      expect(backend.values, isEmpty);
      expect(backend.writes, 0);
    });

    // Planted false-green probe (2027-01-01): read/delete used to
    // be non-async delegates, so an invalid key threw
    // synchronously out of the call -- before expectLater could
    // even receive the Future. That made the slash-key test above
    // fail for real while pipefail-less CI reported green. Every
    // invalid-key error must arrive through the returned Future:
    // merely obtaining the Future must not throw. Reverting read
    // or delete to a non-async delegate fails this test at the
    // assignment line, which is exactly the point.
    test('invalid key errors arrive via the Future, never as a '
        'synchronous throw', () async {
      final backend = _FakeKeyStore();
      final keys = NamespacedKeyStore(backend);
      final store = SecureActivityStore(keys);
      const bad = 'activity/v1';
      final Future<String?> pendingRead = store.read(bad);
      final Future<void> pendingDelete = store.delete(bad);
      final Future<void> pendingWrite = store.write(bad, '{}');
      final Future<bool> pendingContains = keys.contains(bad);
      await expectLater(pendingRead, throwsArgumentError);
      await expectLater(pendingDelete, throwsArgumentError);
      await expectLater(pendingWrite, throwsArgumentError);
      await expectLater(pendingContains, throwsArgumentError);
      expect(backend.values, isEmpty);
      expect(backend.writes, 0);
    });

    test('delete delegates to the key store', () async {
      final backend = _FakeKeyStore();
      final store = SecureActivityStore(NamespacedKeyStore(backend));
      await store.write(SecureActivityStore.storageKey, '{"v":1}');
      await store.delete(SecureActivityStore.storageKey);
      expect(await store.read(SecureActivityStore.storageKey), isNull);
      expect(backend.values, isEmpty);
    });

    test('keysWithPrefix throws instead of faking an empty list', () async {
      final store = SecureActivityStore(NamespacedKeyStore(_FakeKeyStore()));
      await expectLater(
        store.keysWithPrefix('activity'),
        throwsUnsupportedError,
      );
    });

    test('empty value throws, writes nothing', () async {
      final backend = _FakeKeyStore();
      final store = SecureActivityStore(NamespacedKeyStore(backend));
      await expectLater(
        store.write(SecureActivityStore.storageKey, ''),
        throwsArgumentError,
      );
      expect(backend.values, isEmpty);
      expect(backend.writes, 0);
    });

    test('over-cap write throws and writes nothing; at-cap lands', () async {
      final backend = _FakeKeyStore();
      final store = SecureActivityStore(
        NamespacedKeyStore(backend),
        maxDocumentBytes: 8,
      );
      await store.write(SecureActivityStore.storageKey, '12345678');
      expect(backend.writes, 1);
      await expectLater(
        store.write(SecureActivityStore.storageKey, '123456789'),
        throwsStateError,
      );
      // Nothing written, previous document intact: truncation
      // would corrupt the document and fake-empty the inbox.
      expect(backend.writes, 1);
      expect(await store.read(SecureActivityStore.storageKey), '12345678');
    });

    test('cap counts UTF-8 bytes, not characters', () async {
      final backend = _FakeKeyStore();
      final store = SecureActivityStore(
        NamespacedKeyStore(backend),
        maxDocumentBytes: 4,
      );
      // Two Arabic letters: 2 characters, 4 UTF-8 bytes — lands.
      await store.write(SecureActivityStore.storageKey, 'مج');
      // Three Arabic letters: 3 characters, 6 UTF-8 bytes — over.
      await expectLater(
        store.write(SecureActivityStore.storageKey, 'مجل'),
        throwsStateError,
      );
      expect(await store.read(SecureActivityStore.storageKey), 'مج');
    });

    test('non-positive cap is refused loudly', () {
      expect(
        () => SecureActivityStore(
          NamespacedKeyStore(_FakeKeyStore()),
          maxDocumentBytes: 0,
        ),
        throwsArgumentError,
      );
    });

    test('absent key through the repository is honest empty', () async {
      final repo = _repoOver(_FakeKeyStore());
      await repo.open();
      expect(await repo.load('approvals'), isEmpty);
      expect(repo.outcomeOf('a'), isNull);
    });

    test('restart-reopen over the adapter: event and outcome '
        'survive a new repository over the same store', () async {
      final backend = _FakeKeyStore();
      final repo = _repoOver(backend);
      expect(await repo.record(_event('a')), isTrue);
      expect(await repo.record(_event('b')), isTrue);
      expect(
        await repo.resolveDecision(
          screenId: 'approvals',
          decisionId: 'a',
          outcome: DecisionOutcome.approved,
        ),
        isTrue,
      );
      // The document really landed under the namespaced dotted key.
      expect(backend.values.keys, ['majlis.activity.v1']);

      final reopened = _repoOver(backend);
      await reopened.open();
      expect(reopened.outcomeOf('a'), DecisionOutcome.approved);
      expect((await reopened.load('approvals')).map((e) => e.id), ['b']);
    });

    test('planted fake-true probe through the adapter: backend '
        'write failure on resolve throws, decision stays queued '
        'here and after reopen', () async {
      final backend = _FakeKeyStore();
      final repo = _repoOver(backend);
      await repo.record(_event('a'));

      backend.failWrites = true;
      await expectLater(
        repo.resolveDecision(
          screenId: 'approvals',
          decisionId: 'a',
          outcome: DecisionOutcome.approved,
        ),
        throwsStateError,
      );
      // Not resolved in this instance, and no silent fallback
      // (memory/stub) papered over the backend failure...
      expect(repo.outcomeOf('a'), isNull);
      expect((await repo.load('approvals')).map((e) => e.id), ['a']);
      // ...and not resolved in the persisted document either.
      final reopened = _repoOver(backend);
      await reopened.open();
      expect(reopened.outcomeOf('a'), isNull);
      expect((await reopened.load('approvals')).map((e) => e.id), ['a']);

      // Once writes work again the same decision resolves for real.
      backend.failWrites = false;
      expect(
        await repo.resolveDecision(
          screenId: 'approvals',
          decisionId: 'a',
          outcome: DecisionOutcome.approved,
        ),
        isTrue,
      );
      expect(repo.outcomeOf('a'), DecisionOutcome.approved);
    });

    test('over-cap document through the repository throws and '
        'keeps the previous document', () async {
      final backend = _FakeKeyStore();
      // Cap large enough for the empty-ish first document is not
      // the point: record one event under a generous cap, then
      // reopen under a tiny cap and prove resolve throws with
      // the decision still queued instead of truncating.
      final repo = _repoOver(backend);
      await repo.record(_event('a'));
      final persisted = backend.values['majlis.activity.v1'];

      final capped = _repoOver(backend, maxDocumentBytes: 16);
      await capped.open();
      await expectLater(
        capped.resolveDecision(
          screenId: 'approvals',
          decisionId: 'a',
          outcome: DecisionOutcome.approved,
        ),
        throwsStateError,
      );
      expect(capped.outcomeOf('a'), isNull);
      expect((await capped.load('approvals')).map((e) => e.id), ['a']);
      expect(backend.values['majlis.activity.v1'], persisted);
    });
  });
}
