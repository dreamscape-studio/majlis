import 'dart:convert';

import 'package:flutter_test/flutter_test.dart';
import 'package:majlis_app/features/activity/activity.dart';
import 'package:majlis_app/features/saves/save_manager.dart';

// Q97: DurableActivityRepository (Q90 packet step 2) over an
// injected SaveStore-shaped KV. The rules under test are the
// anti-fake ones: true only after the write lands, restart
// reopen keeps absence + outcome, corrupt payloads throw
// instead of faking an empty inbox, and a write failure keeps
// the decision queued. The backend here is InMemorySaveStore
// (test double for the KV shape, not durable itself); the
// shipped backend (secure store) and router-default swap landed
// in Q112; see secure_activity_store_test.dart for that stack.

ActivityEvent _event(
  String id, {
  String screenId = 'approvals',
  ActivityKind kind = ActivityKind.approval,
}) => ActivityEvent(
  id: id,
  screenId: screenId,
  kind: kind,
  title: 'title $id',
  actor: 'agent',
  at: DateTime.utc(2026, 12, 31, 12),
  detail: 'detail $id',
);

/// SaveStore double: delegates to memory, can be told to fail
/// writes, and counts them so "false writes nothing" is exact.
class _TestStore implements SaveStore {
  _TestStore(this.inner);

  final InMemorySaveStore inner;
  bool failWrites = false;
  int writes = 0;

  /// Runs synchronously inside write, before it completes, so a
  /// test can observe repository state mid-persist.
  void Function()? onWrite;

  @override
  Future<String?> read(String key) => inner.read(key);

  @override
  Future<void> write(String key, String value) async {
    writes++;
    onWrite?.call();
    if (failWrites) throw StateError('planted write failure');
    await inner.write(key, value);
  }

  @override
  Future<void> delete(String key) => inner.delete(key);

  @override
  Future<List<String>> keysWithPrefix(String prefix) =>
      inner.keysWithPrefix(prefix);
}

void main() {
  group('DurableActivityRepository', () {
    test('absent key is a genuinely empty inbox', () async {
      final repo = DurableActivityRepository(InMemorySaveStore());
      await repo.open();
      expect(await repo.load('approvals'), isEmpty);
      expect(repo.outcomeOf('a'), isNull);
    });

    test('record then restart-reopen: event survives with fields',
        () async {
      final store = InMemorySaveStore();
      final repo = DurableActivityRepository(store);
      expect(await repo.record(_event('a')), isTrue);
      expect(await repo.record(_event('b')), isTrue);

      final reopened = DurableActivityRepository(store);
      final events = await reopened.load('approvals');
      expect(events.map((e) => e.id), ['a', 'b']);
      expect(events.first.title, 'title a');
      expect(events.first.kind, ActivityKind.approval);
      expect(events.first.at, DateTime.utc(2026, 12, 31, 12));
      expect(events.first.detail, 'detail a');
    });

    test('resolve then restart-reopen: absence and outcome hold',
        () async {
      final store = InMemorySaveStore();
      final repo = DurableActivityRepository(store);
      await repo.record(_event('a'));
      await repo.record(_event('b'));
      expect(
        await repo.resolveDecision(
          screenId: 'approvals',
          decisionId: 'a',
          outcome: DecisionOutcome.rejected,
        ),
        isTrue,
      );

      final reopened = DurableActivityRepository(store);
      await reopened.open();
      expect(reopened.outcomeOf('a'), DecisionOutcome.rejected);
      expect(reopened.outcomeOf('b'), isNull);
      expect((await reopened.load('approvals')).map((e) => e.id), ['b']);
      // Repeat resolution after restart still reports false and
      // the first outcome stands.
      expect(
        await reopened.resolveDecision(
          screenId: 'approvals',
          decisionId: 'a',
          outcome: DecisionOutcome.approved,
        ),
        isFalse,
      );
      expect(reopened.outcomeOf('a'), DecisionOutcome.rejected);
    });

    test('persist-before-true: outcome not visible mid-write',
        () async {
      final store = _TestStore(InMemorySaveStore());
      final repo = DurableActivityRepository(store);
      await repo.record(_event('a'));
      DecisionOutcome? seenMidWrite;
      var writeObserved = false;
      store.onWrite = () {
        writeObserved = true;
        seenMidWrite = repo.outcomeOf('a');
      };
      expect(
        await repo.resolveDecision(
          screenId: 'approvals',
          decisionId: 'a',
          outcome: DecisionOutcome.approved,
        ),
        isTrue,
      );
      expect(writeObserved, isTrue);
      // The cache mutates only after the write lands; true is
      // reported only after that.
      expect(seenMidWrite, isNull);
      expect(repo.outcomeOf('a'), DecisionOutcome.approved);
    });

    test(
        'planted fake-true probe: write failure on resolve throws, '
        'decision stays queued here and after reopen', () async {
      final inner = InMemorySaveStore();
      final store = _TestStore(inner);
      final repo = DurableActivityRepository(store);
      await repo.record(_event('a'));

      store.failWrites = true;
      await expectLater(
        repo.resolveDecision(
          screenId: 'approvals',
          decisionId: 'a',
          outcome: DecisionOutcome.approved,
        ),
        throwsStateError,
      );
      // Not resolved in this instance...
      expect(repo.outcomeOf('a'), isNull);
      expect((await repo.load('approvals')).map((e) => e.id), ['a']);
      // ...and not resolved in the persisted document either: a
      // fake-true implementation that mutated state without a
      // landed write would fail one of these two checks.
      final reopened = DurableActivityRepository(inner);
      await reopened.open();
      expect(reopened.outcomeOf('a'), isNull);
      expect((await reopened.load('approvals')).map((e) => e.id), ['a']);

      // Once writes work again the same decision resolves for real.
      store.failWrites = false;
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

    test('write failure on record throws and records nothing',
        () async {
      final inner = InMemorySaveStore();
      final store = _TestStore(inner)..failWrites = true;
      final repo = DurableActivityRepository(store);
      await expectLater(repo.record(_event('a')), throwsStateError);
      expect(await repo.load('approvals'), isEmpty);
      final reopened = DurableActivityRepository(inner);
      expect(await reopened.load('approvals'), isEmpty);
    });

    test('corrupt payload throws on load, never fake-empty, '
        'and keeps throwing on retry', () async {
      final store = InMemorySaveStore();
      store.raw[DurableActivityRepository.defaultStorageKey] = 'not json';
      final repo = DurableActivityRepository(store);
      await expectLater(repo.load('approvals'), throwsFormatException);
      await expectLater(repo.load('approvals'), throwsFormatException);
      await expectLater(repo.open(), throwsFormatException);
    });

    test('structurally corrupt documents throw', () async {
      final corruptDocuments = <String, Object?>{
        'unknown version': {'v': 99, 'events': {}, 'outcomes': {}},
        'events not a map': {'v': 1, 'events': [], 'outcomes': {}},
        'unknown outcome': {
          'v': 1,
          'events': {},
          'outcomes': {'a': 'maybe'},
        },
        'corrupt event record': {
          'v': 1,
          'events': {
            'approvals': [
              {..._event('a').toJson(), 'kind': 'teleport'},
            ],
          },
          'outcomes': {},
        },
        'event filed under wrong screen': {
          'v': 1,
          'events': {
            'overview': [_event('a').toJson()],
          },
          'outcomes': {},
        },
      };
      for (final entry in corruptDocuments.entries) {
        final store = InMemorySaveStore();
        store.raw[DurableActivityRepository.defaultStorageKey] =
            jsonEncode(entry.value);
        final repo = DurableActivityRepository(store);
        await expectLater(
          repo.load('approvals'),
          throwsFormatException,
          reason: entry.key,
        );
      }
    });

    test('unknown id and non-approval report false, write nothing',
        () async {
      final store = _TestStore(InMemorySaveStore());
      final repo = DurableActivityRepository(store);
      await repo.record(_event('s', kind: ActivityKind.system));
      final writesAfterRecord = store.writes;
      expect(
        await repo.resolveDecision(
          screenId: 'approvals',
          decisionId: 'missing',
          outcome: DecisionOutcome.approved,
        ),
        isFalse,
      );
      expect(
        await repo.resolveDecision(
          screenId: 'approvals',
          decisionId: 's',
          outcome: DecisionOutcome.approved,
        ),
        isFalse,
      );
      expect(store.writes, writesAfterRecord);
      expect((await repo.load('approvals')).map((e) => e.id), ['s']);
    });

    test('duplicate record dedupes; resolved id cannot resurrect',
        () async {
      final store = _TestStore(InMemorySaveStore());
      final repo = DurableActivityRepository(store);
      expect(await repo.record(_event('a')), isTrue);
      final writesAfterRecord = store.writes;
      expect(await repo.record(_event('a')), isFalse);
      expect(store.writes, writesAfterRecord);
      expect((await repo.load('approvals')).length, 1);

      await repo.resolveDecision(
        screenId: 'approvals',
        decisionId: 'a',
        outcome: DecisionOutcome.approved,
      );
      expect(await repo.record(_event('a')), isFalse);
      final reopened = DurableActivityRepository(store.inner);
      expect(await reopened.load('approvals'), isEmpty);
    });

    test('duplicate copies in stored document dedupe on load',
        () async {
      final store = InMemorySaveStore();
      store.raw[DurableActivityRepository.defaultStorageKey] = jsonEncode({
        'v': 1,
        'events': {
          'approvals': [_event('a').toJson(), _event('a').toJson()],
        },
        'outcomes': {},
      });
      final repo = DurableActivityRepository(store);
      expect((await repo.load('approvals')).length, 1);
    });

    test('empty id or screenId record is refused loudly', () async {
      final repo = DurableActivityRepository(InMemorySaveStore());
      await expectLater(repo.record(_event('')), throwsArgumentError);
      await expectLater(
        repo.record(_event('a', screenId: '')),
        throwsArgumentError,
      );
    });
    test('recordAll: one write, dedupe batch/existing/resolved', () async {
      final store = _TestStore(InMemorySaveStore());
      final repo = DurableActivityRepository(store);
      await repo.record(_event('old'));
      await repo.record(_event('done'));
      await repo.resolveDecision(
        screenId: 'approvals',
        decisionId: 'done',
        outcome: DecisionOutcome.approved,
      );
      final writesBefore = store.writes;
      final recorded = await repo.recordAll([
        _event('a'),
        _event('a'),
        _event('old'),
        _event('done'),
        _event('b', screenId: 'activity'),
      ]);
      expect(recorded, 2);
      expect(store.writes, writesBefore + 1);
      expect(
        (await repo.load('approvals')).map((e) => e.id),
        ['old', 'a'],
      );
      expect((await repo.load('activity')).map((e) => e.id), ['b']);
      expect(await repo.recordAll([_event('a')]), 0);
      expect(store.writes, writesBefore + 1);
    });

    test('recordAll: invalid event or write failure records nothing',
        () async {
      final store = _TestStore(InMemorySaveStore());
      final repo = DurableActivityRepository(store);
      await expectLater(
        repo.recordAll([_event('a'), _event('')]),
        throwsArgumentError,
      );
      expect(await repo.load('approvals'), isEmpty);
      expect(store.writes, 0);
      store.failWrites = true;
      await expectLater(
        repo.recordAll([_event('a'), _event('b')]),
        throwsStateError,
      );
      store.failWrites = false;
      expect(await repo.load('approvals'), isEmpty);
    });

  });
}
