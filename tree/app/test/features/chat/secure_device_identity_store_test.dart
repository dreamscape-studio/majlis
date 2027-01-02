import 'dart:convert';
import 'dart:typed_data';

import 'package:flutter_test/flutter_test.dart';
import 'package:majlis_app/features/chat/sealed_envelope.dart';
import 'package:majlis_app/features/chat/secure_device_identity_store.dart';
import 'package:majlis_app/features/security/secure_key_store.dart';

class _FakeKeyStore implements KeyStore {
  final Map<String, String> values = {};
  int writes = 0;
  Object? readError;
  Object? writeError;

  /// When true, writes are acknowledged but not kept.
  bool dropWrites = false;

  @override
  Future<void> write(String key, String value) async {
    writes++;
    final error = writeError;
    if (error != null) throw error;
    if (!dropWrites) values[key] = value;
  }

  @override
  Future<String?> read(String key) async {
    final error = readError;
    if (error != null) throw error;
    return values[key];
  }

  @override
  Future<void> delete(String key) async => values.remove(key);

  @override
  Future<bool> contains(String key) async => values.containsKey(key);
}

DeviceIdentity _fixedIdentity(int seed) => DeviceIdentity.fromPrivateKey(
  Uint8List.fromList(List.generate(32, (i) => (seed + i) & 0xff)),
);

void main() {
  group('SecureDeviceIdentityStore', () {
    late _FakeKeyStore keyStore;

    setUp(() => keyStore = _FakeKeyStore());

    test('first load creates, persists, and restart loads the same '
        'identity', () async {
      final created = _fixedIdentity(7);
      final store = SecureDeviceIdentityStore(
        keyStore,
        generate: () => created,
      );
      final first = await store.loadOrCreate();
      expect(first.fingerprint, created.fingerprint);
      expect(keyStore.writes, 1);
      expect(keyStore.values.keys, [SecureDeviceIdentityStore.storageKey]);

      // Restart: a new store over the same backend must load, not
      // mint — generate throws to prove it is never called.
      final restarted = SecureDeviceIdentityStore(
        keyStore,
        generate: () => throw StateError('must not generate'),
      );
      final second = await restarted.loadOrCreate();
      expect(second.fingerprint, created.fingerprint);
      expect(second.privateKey, created.privateKey);
      expect(keyStore.writes, 1);
    });

    test('stored record is versioned and carries the fingerprint', () async {
      final created = _fixedIdentity(3);
      await SecureDeviceIdentityStore(
        keyStore,
        generate: () => created,
      ).loadOrCreate();
      final record = jsonDecode(
        keyStore.values[SecureDeviceIdentityStore.storageKey]!,
      ) as Map<String, dynamic>;
      expect(record['v'], 1);
      expect(record['fingerprint'], created.fingerprint);
      expect(record['privateKey'], b64UrlEncode(created.privateKey));
    });

    test('corrupt records throw and are never overwritten', () async {
      final good = _fixedIdentity(11);
      final goodRecord = {
        'v': 1,
        'privateKey': b64UrlEncode(good.privateKey),
        'fingerprint': good.fingerprint,
      };
      final corrupt = <String, String>{
        'not json': 'not json',
        'wrong version': jsonEncode({...goodRecord, 'v': 2}),
        'missing field': jsonEncode({'v': 1, 'privateKey': 'x'}),
        'extra field': jsonEncode({...goodRecord, 'extra': true}),
        'not base64url': jsonEncode({
          ...goodRecord,
          'privateKey': 'not!base64',
        }),
        'padded base64url': jsonEncode({
          ...goodRecord,
          'privateKey': '${b64UrlEncode(good.privateKey)}=',
        }),
        'short key': jsonEncode({
          ...goodRecord,
          'privateKey': b64UrlEncode(Uint8List(16)),
        }),
        'fingerprint mismatch': jsonEncode({
          ...goodRecord,
          'fingerprint': _fixedIdentity(99).fingerprint,
        }),
      };
      for (final entry in corrupt.entries) {
        keyStore.values[SecureDeviceIdentityStore.storageKey] = entry.value;
        keyStore.writes = 0;
        final store = SecureDeviceIdentityStore(
          keyStore,
          generate: () => _fixedIdentity(42),
        );
        await expectLater(
          store.loadOrCreate(),
          throwsFormatException,
          reason: entry.key,
        );
        expect(keyStore.writes, 0, reason: entry.key);
        expect(
          keyStore.values[SecureDeviceIdentityStore.storageKey],
          entry.value,
          reason: entry.key,
        );
      }
    });

    test('read failure propagates and nothing is generated', () async {
      keyStore.readError = StateError('store unavailable');
      var generated = false;
      final store = SecureDeviceIdentityStore(
        keyStore,
        generate: () {
          generated = true;
          return _fixedIdentity(1);
        },
      );
      await expectLater(store.loadOrCreate(), throwsStateError);
      expect(generated, isFalse);
      expect(keyStore.writes, 0);
    });

    test('write failure propagates; no ephemeral identity returned', () async {
      keyStore.writeError = StateError('store unavailable');
      final store = SecureDeviceIdentityStore(
        keyStore,
        generate: () => _fixedIdentity(1),
      );
      await expectLater(store.loadOrCreate(), throwsStateError);
      expect(keyStore.values, isEmpty);
    });

    test('acknowledged-but-dropped write is caught by read-back', () async {
      keyStore.dropWrites = true;
      final store = SecureDeviceIdentityStore(
        keyStore,
        generate: () => _fixedIdentity(1),
      );
      await expectLater(store.loadOrCreate(), throwsStateError);
    });

    test('concurrent first loads mint exactly one identity', () async {
      var generations = 0;
      final store = SecureDeviceIdentityStore(
        keyStore,
        generate: () => _fixedIdentity(++generations),
      );
      final results = await Future.wait([
        store.loadOrCreate(),
        store.loadOrCreate(),
        store.loadOrCreate(),
      ]);
      expect(generations, 1);
      expect(keyStore.writes, 1);
      expect(results.map((id) => id.fingerprint).toSet(), hasLength(1));
    });

    test('a failed attempt does not poison later calls', () async {
      keyStore.writeError = StateError('store unavailable');
      final store = SecureDeviceIdentityStore(
        keyStore,
        generate: () => _fixedIdentity(5),
      );
      await expectLater(store.loadOrCreate(), throwsStateError);
      keyStore.writeError = null;
      final identity = await store.loadOrCreate();
      expect(identity.fingerprint, _fixedIdentity(5).fingerprint);
    });
  });
}
