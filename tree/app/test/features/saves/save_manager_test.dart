// O5 — conflict, tamper, snapshot and recovery-key tests for the save
// manager. Every rule in save_manager.dart's header has a test here that
// fails if the rule is removed.
import 'dart:convert';
import 'dart:math';
import 'dart:typed_data';

import 'package:flutter_test/flutter_test.dart';
import 'package:majlis_app/features/saves/recovery_key.dart';
import 'package:majlis_app/features/saves/save_manager.dart';

Uint8List testKey(int seed) =>
    Uint8List.fromList(List.generate(32, (i) => (seed + i * 7) & 0xff));

void main() {
  late InMemorySaveStore store;
  late SaveManager manager;
  var tick = 0;

  setUp(() {
    store = InMemorySaveStore();
    tick = 0;
    manager = SaveManager(
      store: store,
      masterKey: testKey(1),
      namespace: 'account-1',
      clock: () => DateTime.utc(2026, 12, 30).add(Duration(seconds: tick++)),
      random: Random(42),
    );
  });

  group('basic save/load', () {
    test('create then load round-trips payload and revision', () async {
      final saved = await manager.save('profile', {
        'name': 'Nero',
        'level': 3,
        'tags': ['a', 'b'],
        'nested': {'x': 1.5, 'ok': true, 'none': null},
      }, expectedRevision: 0);
      expect(saved.revision, 1);
      final loaded = await manager.load('profile');
      expect(loaded!.revision, 1);
      expect(loaded.payload['name'], 'Nero');
      expect((loaded.payload['nested'] as Map)['x'], 1.5);
      expect(loaded.contentHash, saved.contentHash);
    });

    test('absent document loads as null, not an error', () async {
      expect(await manager.load('nope'), isNull);
    });

    test('key order does not change the content hash', () async {
      final a = await manager.save('a', {'x': 1, 'y': 2}, expectedRevision: 0);
      final b = await manager.save('b', {'y': 2, 'x': 1}, expectedRevision: 0);
      expect(a.contentHash, b.contentHash);
    });

    test('int 1 and double 1.0 are different content', () async {
      final a = await manager.save('a', {'x': 1}, expectedRevision: 0);
      final b = await manager.save('b', {'x': 1.0}, expectedRevision: 0);
      expect(a.contentHash, isNot(b.contentHash));
    });

    test('mutating the caller payload after save changes nothing', () async {
      final payload = <String, Object?>{
        'items': [1, 2],
      };
      await manager.save('doc', payload, expectedRevision: 0);
      (payload['items'] as List).add(3);
      final loaded = await manager.load('doc');
      expect(loaded!.payload['items'], [1, 2]);
      (loaded.payload['items'] as List).add(99);
      expect((await manager.load('doc'))!.payload['items'], [1, 2]);
    });

    test('invalid ids and non-JSON payloads are rejected', () async {
      expect(
        () => manager.save('../evil', {}, expectedRevision: 0),
        throwsArgumentError,
      );
      expect(
        () => manager.save('ok', {'x': double.nan}, expectedRevision: 0),
        throwsArgumentError,
      );
      expect(
        () => manager.save('ok', {'x': Object()}, expectedRevision: 0),
        throwsArgumentError,
      );
    });
  });

  group('conflicts — no silent overwrite', () {
    test('stale expectedRevision is rejected and writes nothing', () async {
      await manager.save('doc', {'v': 'one'}, expectedRevision: 0);
      await manager.save('doc', {'v': 'two'}, expectedRevision: 1);
      await expectLater(
        manager.save('doc', {'v': 'stale'}, expectedRevision: 1),
        throwsA(
          isA<SaveConflictException>()
              .having(
                (SaveConflictException e) => e.currentRevision,
                'currentRevision',
                2,
              )
              .having(
                (SaveConflictException e) => e.currentHash,
                'currentHash',
                isNotNull,
              ),
        ),
      );
      expect((await manager.load('doc'))!.payload['v'], 'two');
    });

    test('creating over an existing document conflicts', () async {
      await manager.save('doc', {'v': 1}, expectedRevision: 0);
      await expectLater(
        manager.save('doc', {'v': 2}, expectedRevision: 0),
        throwsA(isA<SaveConflictException>()),
      );
    });

    test('updating a missing document conflicts', () async {
      await expectLater(
        manager.save('ghost', {'v': 1}, expectedRevision: 3),
        throwsA(
          isA<SaveConflictException>().having(
            (SaveConflictException e) => e.currentRevision,
            'currentRevision',
            0,
          ),
        ),
      );
    });

    test(
      'expectedHash mismatch conflicts even at the right revision',
      () async {
        final saved = await manager.save('doc', {'v': 1}, expectedRevision: 0);
        await expectLater(
          manager.save(
            'doc',
            {'v': 2},
            expectedRevision: 1,
            expectedHash: 'f' * 64,
          ),
          throwsA(isA<SaveConflictException>()),
        );
        final ok = await manager.save(
          'doc',
          {'v': 2},
          expectedRevision: 1,
          expectedHash: saved.contentHash,
        );
        expect(ok.revision, 2);
        expect(ok.previousHash, saved.contentHash);
      },
    );

    test('two concurrent saves on one revision: exactly one wins', () async {
      await manager.save('doc', {'v': 'base'}, expectedRevision: 0);
      final results = await Future.wait<String>([
        manager
            .save('doc', {'v': 'writer-a'}, expectedRevision: 1)
            .then((_) => 'a-ok')
            .onError<SaveConflictException>((_, _) => 'a-conflict'),
        manager
            .save('doc', {'v': 'writer-b'}, expectedRevision: 1)
            .then((_) => 'b-ok')
            .onError<SaveConflictException>((_, _) => 'b-conflict'),
      ]);
      expect(results.where((r) => r.endsWith('ok')).length, 1);
      expect(results.where((r) => r.endsWith('conflict')).length, 1);
      expect((await manager.load('doc'))!.revision, 2);
    });

    test('concurrent creates: exactly one wins', () async {
      final results = await Future.wait<String>([
        manager
            .save('doc', {'v': 'a'}, expectedRevision: 0)
            .then((_) => 'ok')
            .onError<SaveConflictException>((_, _) => 'conflict'),
        manager
            .save('doc', {'v': 'b'}, expectedRevision: 0)
            .then((_) => 'ok')
            .onError<SaveConflictException>((_, _) => 'conflict'),
      ]);
      expect(results.where((r) => r == 'ok').length, 1);
    });

    test('delete is revision-guarded', () async {
      await manager.save('doc', {'v': 1}, expectedRevision: 0);
      await expectLater(
        manager.delete('doc', expectedRevision: 0),
        throwsA(isA<SaveConflictException>()),
      );
      await manager.delete('doc', expectedRevision: 1);
      expect(await manager.load('doc'), isNull);
    });
  });

  group('tamper evidence', () {
    Future<void> seed() =>
        manager.save('doc', {'gold': 100, 'name': 'hero'}, expectedRevision: 0);

    Map<String, dynamic> rawDoc() =>
        jsonDecode(store.raw['doc/doc']!) as Map<String, dynamic>;

    void writeRaw(Map<String, dynamic> record) =>
        store.raw['doc/doc'] = jsonEncode(record);

    test('flipped payload value is rejected, payload never returned', () async {
      await seed();
      final record = rawDoc();
      (record['payload'] as Map)['gold'] = 999999;
      writeRaw(record);
      await expectLater(
        manager.load('doc'),
        throwsA(isA<SaveTamperedException>()),
      );
    });

    test('inflated revision is rejected', () async {
      await seed();
      writeRaw(rawDoc()..['revision'] = 999);
      await expectLater(
        manager.load('doc'),
        throwsA(isA<SaveTamperedException>()),
      );
    });

    test('injected extra field is rejected', () async {
      await seed();
      writeRaw(rawDoc()..['admin'] = true);
      await expectLater(
        manager.load('doc'),
        throwsA(isA<SaveTamperedException>()),
      );
    });

    test('version downgrade is rejected', () async {
      await seed();
      writeRaw(rawDoc()..['v'] = 0);
      await expectLater(
        manager.load('doc'),
        throwsA(isA<SaveTamperedException>()),
      );
    });

    test('truncated / garbage record is tamper, not "no save"', () async {
      await seed();
      store.raw['doc/doc'] = store.raw['doc/doc']!.substring(0, 20);
      await expectLater(
        manager.load('doc'),
        throwsA(isA<SaveTamperedException>()),
      );
      store.raw['doc/doc'] = 'not json at all';
      await expectLater(
        manager.load('doc'),
        throwsA(isA<SaveTamperedException>()),
      );
    });

    test('record transplanted to another id is rejected', () async {
      await seed();
      store.raw['doc/other'] = store.raw['doc/doc']!;
      await expectLater(
        manager.load('other'),
        throwsA(isA<SaveTamperedException>()),
      );
    });

    test('record from another namespace / master key is rejected', () async {
      await seed();
      final otherNamespace = SaveManager(
        store: store,
        masterKey: testKey(1),
        namespace: 'account-2',
      );
      await expectLater(
        otherNamespace.load('doc'),
        throwsA(isA<SaveTamperedException>()),
      );
      final otherKey = SaveManager(
        store: store,
        masterKey: testKey(99),
        namespace: 'account-1',
      );
      await expectLater(
        otherKey.load('doc'),
        throwsA(isA<SaveTamperedException>()),
      );
    });

    test(
      'saving over a tampered record refuses instead of healing it',
      () async {
        await seed();
        final record = rawDoc();
        (record['payload'] as Map)['gold'] = 5;
        writeRaw(record);
        await expectLater(
          manager.save('doc', {'gold': 1}, expectedRevision: 1),
          throwsA(isA<SaveTamperedException>()),
        );
      },
    );
  });

  group('snapshots', () {
    test(
      'snapshot then restore creates a new revision, never rewinds',
      () async {
        await manager.save('doc', {'v': 'one'}, expectedRevision: 0);
        final snap = await manager.snapshot('doc', label: 'before boss');
        await manager.save('doc', {'v': 'two'}, expectedRevision: 1);
        await manager.save('doc', {'v': 'three'}, expectedRevision: 2);
        final restored = await manager.restore(
          'doc',
          snap.snapshotId,
          expectedRevision: 3,
        );
        expect(restored.revision, 4);
        expect(restored.payload['v'], 'one');
        expect(snap.sourceRevision, 1);
        expect(snap.label, 'before boss');
      },
    );

    test('restore survives document deletion', () async {
      await manager.save('doc', {'v': 'keep'}, expectedRevision: 0);
      final snap = await manager.snapshot('doc');
      await manager.delete('doc', expectedRevision: 1);
      final restored = await manager.restore(
        'doc',
        snap.snapshotId,
        expectedRevision: 0,
      );
      expect(restored.revision, 1);
      expect(restored.payload['v'], 'keep');
    });

    test('restore over newer work conflicts', () async {
      await manager.save('doc', {'v': 1}, expectedRevision: 0);
      final snap = await manager.snapshot('doc');
      await manager.save('doc', {'v': 2}, expectedRevision: 1);
      await expectLater(
        manager.restore('doc', snap.snapshotId, expectedRevision: 1),
        throwsA(isA<SaveConflictException>()),
      );
      expect((await manager.load('doc'))!.payload['v'], 2);
    });

    test('tampered snapshot is rejected and document is untouched', () async {
      await manager.save('doc', {'v': 'safe'}, expectedRevision: 0);
      final snap = await manager.snapshot('doc');
      final key = 'snap/doc/${snap.snapshotId}';
      final record = jsonDecode(store.raw[key]!) as Map<String, dynamic>;
      (record['payload'] as Map)['v'] = 'pwned';
      store.raw[key] = jsonEncode(record);
      await expectLater(
        manager.restore('doc', snap.snapshotId, expectedRevision: 1),
        throwsA(isA<SaveTamperedException>()),
      );
      await expectLater(
        manager.listSnapshots('doc'),
        throwsA(isA<SaveTamperedException>()),
      );
      expect((await manager.load('doc'))!.payload['v'], 'safe');
    });

    test('snapshot of a missing document conflicts', () async {
      await expectLater(
        manager.snapshot('ghost'),
        throwsA(isA<SaveConflictException>()),
      );
    });

    test('prune keeps latest N and never deletes pinned', () async {
      await manager.save('doc', {'v': 0}, expectedRevision: 0);
      final pinned = await manager.snapshot('doc', pinned: true);
      for (var i = 1; i <= 4; i++) {
        await manager.save('doc', {'v': i}, expectedRevision: i);
        await manager.snapshot('doc');
      }
      expect((await manager.listSnapshots('doc')).length, 5);
      final pruned = await manager.pruneSnapshots('doc', keepLatest: 2);
      expect(pruned, 2);
      final remaining = await manager.listSnapshots('doc');
      expect(remaining.length, 3);
      expect(remaining.first.snapshotId, pinned.snapshotId);
    });
  });

  group('recovery key', () {
    test('format/parse round-trips, forgiving case and separators', () {
      final key = RecoveryKey.generate(random: Random(7));
      final text = key.format();
      expect(text, startsWith('MJLS-'));
      expect(RecoveryKey.parse(text).bytes, key.bytes);
      expect(
        RecoveryKey.parse(text.toLowerCase().replaceAll('-', ' ')).bytes,
        key.bytes,
      );
    });

    test('a single-character typo fails the checksum', () {
      final key = RecoveryKey.generate(random: Random(7));
      final chars = key.format().split('');
      // Flip one body character to a different valid alphabet character.
      final i = chars.indexWhere(
        (c) => '0123456789ABCDEFGHJKMNPQRSTVWXYZ'.contains(c),
        5,
      );
      chars[i] = chars[i] == '0' ? '1' : '0';
      expect(
        () => RecoveryKey.parse(chars.join()),
        throwsA(isA<RecoveryFailedException>()),
      );
    });

    test('full device-loss flow: recover manager and load saves', () async {
      await manager.save('doc', {'v': 'precious'}, expectedRevision: 0);
      final (:key, :bundle) = manager.createRecoveryBundle();
      // Simulate a new device: only the bundle text + typed key survive.
      final revived = SaveManager.recover(
        store: store,
        bundle: RecoveryBundle.decode(bundle.encode()),
        recoveryKey: RecoveryKey.parse(key.format()),
      );
      expect((await revived.load('doc'))!.payload['v'], 'precious');
    });

    test('wrong recovery key fails closed', () async {
      final (:key, :bundle) = manager.createRecoveryBundle();
      final wrong = RecoveryKey.generate(random: Random(1234));
      expect(wrong.bytes, isNot(key.bytes));
      expect(
        () => SaveManager.recover(
          store: store,
          bundle: bundle,
          recoveryKey: wrong,
        ),
        throwsA(isA<RecoveryFailedException>()),
      );
    });

    test('every tampered bundle field fails closed', () {
      final (:key, :bundle) = manager.createRecoveryBundle();
      Map<String, dynamic> json() =>
          jsonDecode(bundle.encode()) as Map<String, dynamic>;

      for (final field in ['salt', 'nonce', 'sealed']) {
        final tampered = json();
        final bytes = base64Decode(tampered[field] as String);
        bytes[0] ^= 0xff;
        tampered[field] = base64Encode(bytes);
        expect(
          () => unwrapMasterKey(
            bundle: RecoveryBundle.decode(jsonEncode(tampered)),
            recoveryKey: key,
          ),
          throwsA(isA<RecoveryFailedException>()),
          reason: 'tampered $field must not open',
        );
      }
      // Namespace transplant: bundle relabelled for another account.
      final relabelled = json()..['namespace'] = 'account-2';
      expect(
        () => unwrapMasterKey(
          bundle: RecoveryBundle.decode(jsonEncode(relabelled)),
          recoveryKey: key,
        ),
        throwsA(isA<RecoveryFailedException>()),
      );
      // Version downgrade / garbage.
      expect(
        () => RecoveryBundle.decode(jsonEncode(json()..['v'] = 0)),
        throwsA(isA<RecoveryFailedException>()),
      );
      expect(
        () => RecoveryBundle.decode('garbage'),
        throwsA(isA<RecoveryFailedException>()),
      );
    });

    test('rotation requires the current key and retires it', () {
      final (:key, :bundle) = manager.createRecoveryBundle();
      final newKey = RecoveryKey.generate(random: Random(9));
      expect(
        () => rotateRecoveryKey(
          bundle: bundle,
          currentKey: RecoveryKey.generate(random: Random(10)),
          newKey: newKey,
        ),
        throwsA(isA<RecoveryFailedException>()),
      );
      final rotated = rotateRecoveryKey(
        bundle: bundle,
        currentKey: key,
        newKey: newKey,
        random: Random(11),
      );
      expect(
        () => unwrapMasterKey(bundle: rotated, recoveryKey: key),
        throwsA(isA<RecoveryFailedException>()),
      );
      expect(unwrapMasterKey(bundle: rotated, recoveryKey: newKey), testKey(1));
    });
  });
}
