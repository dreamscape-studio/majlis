// O5 — recovery key for the Majlis save manager.
//
// The save manager's master key never leaves the device in plain form.
// For device loss the user holds a human-transcribable recovery key;
// the master key is wrapped (AES-256-GCM, key derived with HKDF-SHA256)
// under it, and only the wrapped bundle may be backed up or synced.
//
// A wrong or mistyped recovery key, and any tampering with the bundle,
// fails closed: [RecoveryFailedException], no partial key material.
//
// HONEST LIMIT: inherits the non-constant-time limit of
// crypto_primitives.dart (see its header). Functional/staging grade
// until platform crypto replaces the primitives behind the same API.
import 'dart:convert';
import 'dart:math';
import 'dart:typed_data';

import 'package:majlis_app/features/chat/crypto_primitives.dart';

class RecoveryFailedException implements Exception {
  const RecoveryFailedException(this.reason);
  final String reason;
  @override
  String toString() => 'RecoveryFailedException: $reason';
}

/// Crockford base32 alphabet (no I, L, O, U — avoids transcription traps).
const _alphabet = '0123456789ABCDEFGHJKMNPQRSTVWXYZ';

String _encodeBase32(List<int> bytes) {
  final out = StringBuffer();
  var buffer = 0;
  var bits = 0;
  for (final b in bytes) {
    buffer = (buffer << 8) | b;
    bits += 8;
    while (bits >= 5) {
      bits -= 5;
      out.write(_alphabet[(buffer >> bits) & 31]);
    }
  }
  if (bits > 0) {
    out.write(_alphabet[(buffer << (5 - bits)) & 31]);
  }
  return out.toString();
}

Uint8List? _decodeBase32(String text, int expectedBytes) {
  final out = <int>[];
  var buffer = 0;
  var bits = 0;
  for (final ch in text.split('')) {
    final v = _alphabet.indexOf(ch);
    if (v < 0) return null;
    buffer = (buffer << 5) | v;
    bits += 5;
    if (bits >= 8) {
      bits -= 8;
      out.add((buffer >> bits) & 0xff);
    }
  }
  if (out.length != expectedBytes) return null;
  // Trailing padding bits must be zero, else two different strings would
  // decode to the same key and the checksum could be bypassed by editing
  // only padding.
  if (bits > 0 && (buffer & ((1 << bits) - 1)) != 0) return null;
  return Uint8List.fromList(out);
}

Uint8List _checksum(List<int> keyBytes) => Uint8List.fromList(
  sha256([...utf8.encode('majlis-recovery-v1'), ...keyBytes]).sublist(0, 2),
);

/// A 256-bit recovery key, shown to the user exactly once as grouped
/// Crockford base32 with a 16-bit checksum, e.g.
/// `MJLS-XXXXX-XXXXX-...` (52 key chars + 4 checksum chars).
class RecoveryKey {
  RecoveryKey._(this.bytes);

  final Uint8List bytes;

  static const int byteLength = 32;

  factory RecoveryKey.generate({Random? random}) {
    final rng = random ?? Random.secure();
    return RecoveryKey._(
      Uint8List.fromList(List.generate(byteLength, (_) => rng.nextInt(256))),
    );
  }

  /// Parses user input. Case, spaces and dashes are ignored; the
  /// confusable letters O/I/L are read as 0/1/1. A checksum mismatch
  /// (typo or tampering) throws [RecoveryFailedException].
  factory RecoveryKey.parse(String input) {
    var text = input.toUpperCase().replaceAll(RegExp(r'[\s-]'), '');
    // Strip the prefix before confusable-letter folding, or the L in
    // MJLS would fold to 1 and the prefix would never match.
    if (text.startsWith('MJLS')) text = text.substring(4);
    text = text.replaceAll('O', '0').replaceAll('I', '1').replaceAll('L', '1');
    // 32 bytes -> 52 base32 chars; 2 checksum bytes -> 4 chars.
    if (text.length != 56) {
      throw const RecoveryFailedException('recovery key has wrong length');
    }
    final keyBytes = _decodeBase32(text.substring(0, 52), byteLength);
    final givenChecksum = _decodeBase32(text.substring(52), 2);
    if (keyBytes == null || givenChecksum == null) {
      throw const RecoveryFailedException(
        'recovery key has invalid characters',
      );
    }
    final expected = _checksum(keyBytes);
    var diff = 0;
    for (var i = 0; i < 2; i++) {
      diff |= expected[i] ^ givenChecksum[i];
    }
    if (diff != 0) {
      throw const RecoveryFailedException('recovery key checksum mismatch');
    }
    return RecoveryKey._(keyBytes);
  }

  String format() {
    final body = _encodeBase32(bytes) + _encodeBase32(_checksum(bytes));
    final groups = <String>[
      for (var i = 0; i < body.length; i += 4)
        body.substring(i, i + 4 <= body.length ? i + 4 : body.length),
    ];
    return 'MJLS-${groups.join('-')}';
  }

  @override
  String toString() => 'RecoveryKey(redacted)';
}

/// The wrapped master key. Safe to back up: it reveals nothing without
/// the recovery key, and every field is authenticated.
class RecoveryBundle {
  const RecoveryBundle({
    required this.namespace,
    required this.salt,
    required this.nonce,
    required this.sealedMasterKey,
  });

  static const int version = 1;

  /// Binds the bundle to one account/vault; a bundle transplanted into
  /// another namespace will not open (it is part of the GCM AAD).
  final String namespace;
  final Uint8List salt;
  final Uint8List nonce;

  /// AES-256-GCM ciphertext || tag of the 32-byte master key.
  final Uint8List sealedMasterKey;

  Map<String, Object?> toJson() => {
    'v': version,
    'kind': 'majlis-recovery-bundle',
    'namespace': namespace,
    'salt': base64Encode(salt),
    'nonce': base64Encode(nonce),
    'sealed': base64Encode(sealedMasterKey),
  };

  String encode() => jsonEncode(toJson());

  factory RecoveryBundle.decode(String text) {
    Object? raw;
    try {
      raw = jsonDecode(text);
    } on FormatException {
      throw const RecoveryFailedException('recovery bundle is not valid JSON');
    }
    if (raw is! Map<String, dynamic>) {
      throw const RecoveryFailedException('recovery bundle has wrong shape');
    }
    final map = raw;
    if (map['v'] != version || map['kind'] != 'majlis-recovery-bundle') {
      throw const RecoveryFailedException(
        'unsupported recovery bundle version',
      );
    }
    final namespace = map['namespace'];
    if (namespace is! String || namespace.isEmpty || namespace.length > 128) {
      throw const RecoveryFailedException('recovery bundle namespace invalid');
    }
    Uint8List field(String name, int length) {
      final value = map[name];
      if (value is! String) {
        throw RecoveryFailedException('recovery bundle field $name missing');
      }
      Uint8List decoded;
      try {
        decoded = base64Decode(value);
      } on FormatException {
        throw RecoveryFailedException('recovery bundle field $name corrupt');
      }
      if (decoded.length != length) {
        throw RecoveryFailedException('recovery bundle field $name wrong size');
      }
      return decoded;
    }

    return RecoveryBundle(
      namespace: namespace,
      salt: field('salt', 16),
      nonce: field('nonce', 12),
      // 32-byte master key + 16-byte GCM tag.
      sealedMasterKey: field('sealed', 48),
    );
  }
}

Uint8List _wrappingKey(RecoveryKey key, List<int> salt, String namespace) =>
    hkdfSha256(
      ikm: key.bytes,
      salt: salt,
      info: utf8.encode('majlis-recovery-wrap-v1:$namespace'),
      length: 32,
    );

List<int> _aad(String namespace) =>
    utf8.encode('majlis-recovery-bundle-v1:$namespace');

/// Wraps [masterKey] (32 bytes) under [recoveryKey] for [namespace].
RecoveryBundle wrapMasterKey({
  required Uint8List masterKey,
  required RecoveryKey recoveryKey,
  required String namespace,
  Random? random,
}) {
  if (masterKey.length != 32) {
    throw ArgumentError('master key must be 32 bytes');
  }
  if (namespace.isEmpty || namespace.length > 128) {
    throw ArgumentError('namespace must be 1..128 chars');
  }
  final rng = random ?? Random.secure();
  final salt = Uint8List.fromList(List.generate(16, (_) => rng.nextInt(256)));
  final nonce = Uint8List.fromList(List.generate(12, (_) => rng.nextInt(256)));
  final sealed = aes256GcmSeal(
    key: _wrappingKey(recoveryKey, salt, namespace),
    nonce: nonce,
    plaintext: masterKey,
    aad: _aad(namespace),
  );
  return RecoveryBundle(
    namespace: namespace,
    salt: salt,
    nonce: nonce,
    sealedMasterKey: sealed,
  );
}

/// Opens [bundle] with [recoveryKey]. Wrong key, wrong namespace or any
/// tampered byte throws [RecoveryFailedException]; never returns a
/// partially recovered key.
Uint8List unwrapMasterKey({
  required RecoveryBundle bundle,
  required RecoveryKey recoveryKey,
}) {
  final opened = aes256GcmOpen(
    key: _wrappingKey(recoveryKey, bundle.salt, bundle.namespace),
    nonce: bundle.nonce,
    ciphertextAndTag: bundle.sealedMasterKey,
    aad: _aad(bundle.namespace),
  );
  if (opened == null || opened.length != 32) {
    throw const RecoveryFailedException(
      'recovery key does not open this bundle (wrong key or tampered bundle)',
    );
  }
  return opened;
}

/// Re-wraps the same master key under a new recovery key. The old bundle
/// must open first, so rotation cannot be used to launder a stolen bundle
/// without knowing the current key.
RecoveryBundle rotateRecoveryKey({
  required RecoveryBundle bundle,
  required RecoveryKey currentKey,
  required RecoveryKey newKey,
  Random? random,
}) {
  final masterKey = unwrapMasterKey(bundle: bundle, recoveryKey: currentKey);
  return wrapMasterKey(
    masterKey: masterKey,
    recoveryKey: newKey,
    namespace: bundle.namespace,
    random: random,
  );
}
