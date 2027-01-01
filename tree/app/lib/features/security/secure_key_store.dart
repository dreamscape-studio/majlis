// Majlis device key storage boundary.
//
// All long-lived secrets (device identity key, relay tokens, agent
// credentials) go through [KeyStore] so the backing implementation can be
// swapped and tested without platform channels. The production backend is
// flutter_secure_storage (BSD-3-Clause, see docs/KEY-STORAGE.md):
// Android KeyStore-wrapped AES-GCM, iOS/macOS Keychain, and the platform
// credential store elsewhere. Secrets are never written to plain files,
// preferences, logs, or backups by this layer.
import 'package:flutter_secure_storage/flutter_secure_storage.dart';

/// A namespaced string secret store. Keys are logical names such as
/// `device.identity`; implementations prefix them so Majlis secrets can
/// never collide with other features sharing the same OS store.
abstract interface class KeyStore {
  Future<void> write(String key, String value);
  Future<String?> read(String key);
  Future<void> delete(String key);
  Future<bool> contains(String key);
}

/// Validates and namespaces keys. Kept separate from the platform backend
/// so the rules are unit-testable and identical on every platform.
class NamespacedKeyStore implements KeyStore {
  NamespacedKeyStore(this._backend, {this.namespace = 'majlis'});

  final KeyStore _backend;
  final String namespace;

  static final RegExp _validKey = RegExp(r'^[a-z][a-z0-9._-]{0,127}$');

  String _scoped(String key) {
    if (!_validKey.hasMatch(key)) {
      throw ArgumentError.value(
        key,
        'key',
        'must be lowercase [a-z0-9._-], start with a letter, max 128 chars',
      );
    }
    return '$namespace.$key';
  }

  // Every method is async-bodied on purpose: validation failures
  // must complete the returned Future with an error, never throw
  // synchronously out of a Future-returning call. A sync throw
  // escapes expectLater/.catchError/unawaited callers entirely --
  // it made the Q112 slash-key read test fail in a way pipefail-
  // less CI then reported green (false-green, 2027-01-01).
  @override
  Future<void> write(String key, String value) async {
    if (value.isEmpty) {
      throw ArgumentError.value(value, 'value', 'secret must not be empty');
    }
    await _backend.write(_scoped(key), value);
  }

  @override
  Future<String?> read(String key) async {
    final value = await _backend.read(_scoped(key));
    return value;
  }

  @override
  Future<void> delete(String key) async {
    await _backend.delete(_scoped(key));
  }

  @override
  Future<bool> contains(String key) async {
    final present = await _backend.contains(_scoped(key));
    return present;
  }
}

/// Production backend backed by the OS credential store via
/// flutter_secure_storage.
///
/// Android: AES-GCM data encryption with an RSA-OAEP wrapped key held in
/// the Android KeyStore (plugin v11 default). `migrateWithBackup` stays
/// false so secrets are not carried into device backups; the app must
/// also exclude the plugin's storage from Auto Backup once the Android
/// platform folder exists (see docs/KEY-STORAGE.md, open item).
/// Apple: Keychain items readable after first unlock, so background agent
/// work can use keys while the device is locked after boot.
class PlatformKeyStore implements KeyStore {
  PlatformKeyStore([FlutterSecureStorage? storage])
    : _storage =
          storage ??
          const FlutterSecureStorage(
            aOptions: AndroidOptions(migrateWithBackup: false),
            iOptions: IOSOptions(
              accessibility: KeychainAccessibility.first_unlock,
            ),
            mOptions: MacOsOptions(
              accessibility: KeychainAccessibility.first_unlock,
            ),
          );

  final FlutterSecureStorage _storage;

  // Async-bodied like NamespacedKeyStore: a synchronous plugin
  // throw must surface as a Future error, not escape the call.
  @override
  Future<void> write(String key, String value) async {
    await _storage.write(key: key, value: value);
  }

  @override
  Future<String?> read(String key) async {
    final value = await _storage.read(key: key);
    return value;
  }

  @override
  Future<void> delete(String key) async {
    await _storage.delete(key: key);
  }

  @override
  Future<bool> contains(String key) async {
    final present = await _storage.containsKey(key: key);
    return present;
  }
}

/// The store the app should use: namespaced rules over the OS backend.
KeyStore createKeyStore() => NamespacedKeyStore(PlatformKeyStore());
