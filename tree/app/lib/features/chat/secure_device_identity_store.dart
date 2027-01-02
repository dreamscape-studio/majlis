// Persistent device identity over the device KeyStore.
//
// Until this slice the shipped loopback generated a fresh
// DeviceIdentity on every launch, so the device fingerprint (and
// its loopback queue) changed across restarts and no peer could
// ever pin this device. This store load-or-creates exactly one
// identity in the OS credential store (flutter_secure_storage via
// createKeyStore(), already adopted/licenced — zero new
// dependencies), under the dotted key the key-store rules accept.
//
// Fail-closed rules, each pinned by
// test/features/chat/secure_device_identity_store_test.dart:
//  * A stored record that does not parse strictly (bad JSON,
//    wrong version, missing/extra fields, non-canonical base64url,
//    wrong key length, fingerprint not matching the derived
//    public key) throws and is NEVER overwritten: silently
//    minting a replacement would change the device fingerprint
//    and orphan anything sealed to the old key.
//  * A read or write failure propagates; no ephemeral identity
//    is returned as a fallback, because callers would then pin
//    or seal to a key that vanishes on restart.
//  * A newly generated identity is written, then read back and
//    verified byte-for-byte before it is returned, so a store
//    that acknowledges a write it did not keep is caught here,
//    not at the next launch.
//  * Concurrent loadOrCreate calls on one instance serialize, so
//    two callers cannot mint two identities and race the write.
//    Cross-process races (two app instances first-launching at
//    once) are NOT solved by this layer and remain NOT TESTED.
//  * The private key exists only inside the KeyStore value and
//    the returned DeviceIdentity; it is never logged. Real-device
//    secure-storage behaviour is NOT TESTED (no android/ios
//    platform folders in the tree yet), same limit as
//    SecureActivityStore.
import 'dart:convert';
import 'dart:math';
import 'dart:typed_data';

import '../security/secure_key_store.dart';
import 'sealed_envelope.dart';

class SecureDeviceIdentityStore {
  SecureDeviceIdentityStore(
    this._keyStore, {
    DeviceIdentity Function()? generate,
  }) : _generate = generate ?? (() => DeviceIdentity.generate());

  /// Dotted key for the identity record; key-store keys match
  /// `^[a-z][a-z0-9._-]{0,127}$` (see NamespacedKeyStore).
  static const String storageKey = 'device.identity.v1';

  static const int _recordVersion = 1;

  final KeyStore _keyStore;
  final DeviceIdentity Function() _generate;

  /// Tail of the load-or-create chain; see the header. A failed
  /// attempt propagates to its own caller only; a later call
  /// retries against the store as it then stands.
  Future<void> _tail = Future<void>.value();

  Future<DeviceIdentity> loadOrCreate() {
    final run = _tail.then((_) => _loadOrCreateOnce());
    _tail = run.then((_) {}, onError: (_) {});
    return run;
  }

  Future<DeviceIdentity> _loadOrCreateOnce() async {
    final stored = await _keyStore.read(storageKey);
    if (stored != null) return _parse(stored);

    final identity = _generate();
    final record = _serialize(identity);
    await _keyStore.write(storageKey, record);
    final readBack = await _keyStore.read(storageKey);
    if (readBack != record) {
      throw StateError(
        'device identity write was not kept by the key store; '
        'refusing to use an identity that would change on restart',
      );
    }
    return identity;
  }

  String _serialize(DeviceIdentity identity) => jsonEncode({
    'v': _recordVersion,
    'privateKey': b64UrlEncode(identity.privateKey),
    'fingerprint': identity.fingerprint,
  });

  DeviceIdentity _parse(String stored) {
    Object? decoded;
    try {
      decoded = jsonDecode(stored);
    } on FormatException {
      throw const FormatException(
        'stored device identity is not JSON; refusing to overwrite it',
      );
    }
    if (decoded is! Map<String, dynamic> ||
        decoded.length != 3 ||
        decoded['v'] != _recordVersion ||
        decoded['privateKey'] is! String ||
        decoded['fingerprint'] is! String) {
      throw const FormatException(
        'stored device identity record is malformed; '
        'refusing to overwrite it',
      );
    }
    final privateKeyText = decoded['privateKey'] as String;
    final Uint8List privateKey;
    try {
      privateKey = b64UrlDecode(privateKeyText, 'privateKey');
    } on EnvelopeException {
      throw const FormatException(
        'stored device identity key is not base64url; '
        'refusing to overwrite it',
      );
    }
    // Canonical form only: padded or otherwise re-encodable text
    // means the record was not written by this store.
    if (privateKey.length != 32 || b64UrlEncode(privateKey) != privateKeyText) {
      throw const FormatException(
        'stored device identity key is not a canonical 32-byte key; '
        'refusing to overwrite it',
      );
    }
    final identity = DeviceIdentity.fromPrivateKey(privateKey);
    if (identity.fingerprint != decoded['fingerprint']) {
      throw const FormatException(
        'stored device identity fingerprint does not match its key; '
        'refusing to overwrite it',
      );
    }
    return identity;
  }
}

/// The shipped wiring: identity record over the production
/// namespaced OS credential store. [random] is a test seam only.
SecureDeviceIdentityStore createSecureDeviceIdentityStore({Random? random}) =>
    SecureDeviceIdentityStore(
      createKeyStore(),
      generate: random == null ? null : () => DeviceIdentity.generate(random),
    );
