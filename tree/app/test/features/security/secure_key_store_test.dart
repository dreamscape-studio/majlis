import 'package:flutter_test/flutter_test.dart';
import 'package:majlis_app/features/security/secure_key_store.dart';

class _FakeBackend implements KeyStore {
  final Map<String, String> values = {};

  @override
  Future<void> write(String key, String value) async => values[key] = value;

  @override
  Future<String?> read(String key) async => values[key];

  @override
  Future<void> delete(String key) async => values.remove(key);

  @override
  Future<bool> contains(String key) async => values.containsKey(key);
}

void main() {
  group('NamespacedKeyStore', () {
    late _FakeBackend backend;
    late NamespacedKeyStore store;

    setUp(() {
      backend = _FakeBackend();
      store = NamespacedKeyStore(backend);
    });

    test('round-trips a secret under the majlis namespace', () async {
      await store.write('device.identity', 's3cret');
      expect(backend.values, {'majlis.device.identity': 's3cret'});
      expect(await store.read('device.identity'), 's3cret');
      expect(await store.contains('device.identity'), isTrue);
    });

    test('missing key reads null and contains is false', () async {
      expect(await store.read('relay.token'), isNull);
      expect(await store.contains('relay.token'), isFalse);
    });

    test('delete removes only the named secret', () async {
      await store.write('a.key', '1');
      await store.write('b.key', '2');
      await store.delete('a.key');
      expect(await store.read('a.key'), isNull);
      expect(await store.read('b.key'), '2');
    });

    test('rejects invalid keys', () async {
      for (final bad in ['', 'UPPER', 'has space', '-lead', 'x' * 129]) {
        expect(() => store.write(bad, 'v'), throwsArgumentError, reason: bad);
        expect(() => store.read(bad), throwsArgumentError, reason: bad);
      }
    });

    test('rejects empty secret values', () {
      expect(() => store.write('device.identity', ''), throwsArgumentError);
    });

    test('custom namespace isolates stores', () async {
      final other = NamespacedKeyStore(backend, namespace: 'majlis-test');
      await store.write('device.identity', 'prod');
      await other.write('device.identity', 'test');
      expect(await store.read('device.identity'), 'prod');
      expect(await other.read('device.identity'), 'test');
    });
  });

  test('createKeyStore builds the production store without touching '
      'the platform channel', () {
    expect(createKeyStore(), isA<NamespacedKeyStore>());
  });
}
