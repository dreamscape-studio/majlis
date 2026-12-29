// Dart port of the Majlis E2EE sealed envelope v1 (tree/e2ee/src/
// envelope.ts) — same wire format, same derivation, so an envelope
// sealed here opens in the TypeScript reference and vice versa
// (interop fixture pinned in test/features/chat/sealed_envelope_test.dart):
//   ephemeral X25519 keypair per message
//   -> shared secret with recipient static public key
//   -> HKDF-SHA256 (salt = ephemeralPub || recipientPub,
//      info = "majlis/e2ee/v1") -> AES-256-GCM key
//   -> AES-256-GCM, random 96-bit nonce, header bound as AAD.
//
// What this is NOT (same honest limits as the TS reference):
// - No sender authentication: anyone who knows a recipient public key
//   can seal a message to it. Sender signing is Nero's pending decision
//   (deniable vs non-deniable, inside vs outside the envelope); do NOT
//   implement signing here before that decision.
// - No forward secrecy against recipient-key compromise (static key).
// - Replay: message ids are bound in AAD; remembering seen ids is the
//   caller's job (ChatController does it for its session).
import 'dart:convert';
import 'dart:math';
import 'dart:typed_data';

import 'crypto_primitives.dart';

const int envelopeVersion = 1;
final _hkdfInfo = utf8.encode('majlis/e2ee/v1');

class EnvelopeException implements Exception {
  EnvelopeException(this.code, this.message);
  final String
  code; // MALFORMED | UNSUPPORTED_VERSION | WRONG_RECIPIENT | AUTH_FAILED
  final String message;
  @override
  String toString() => 'EnvelopeException($code): $message';
}

/// A recipient device identity. The private key never leaves the device;
/// persist it only through the secure key store (features/security).
class DeviceIdentity {
  DeviceIdentity.fromPrivateKey(Uint8List privateKey)
    : privateKey = Uint8List.fromList(privateKey),
      publicKey = x25519PublicKey(privateKey) {
    if (privateKey.length != 32) {
      throw EnvelopeException('MALFORMED', 'private key must be 32 bytes');
    }
  }

  factory DeviceIdentity.generate([Random? random]) {
    final rng = random ?? Random.secure();
    return DeviceIdentity.fromPrivateKey(
      Uint8List.fromList(List.generate(32, (_) => rng.nextInt(256))),
    );
  }

  final Uint8List privateKey;
  final Uint8List publicKey;

  String get publicKeyB64 => b64UrlEncode(publicKey);

  /// SHA-256 of the raw public key, lowercase hex. For pairing checks.
  String get fingerprint => fingerprintOf(publicKey);
}

String fingerprintOf(List<int> rawPublicKey) =>
    sha256(rawPublicKey).map((b) => b.toRadixString(16).padLeft(2, '0')).join();

String b64UrlEncode(List<int> bytes) =>
    base64Url.encode(bytes).replaceAll('=', '');

Uint8List b64UrlDecode(String text, String field) {
  if (!RegExp(r'^[A-Za-z0-9_-]+$').hasMatch(text)) {
    throw EnvelopeException('MALFORMED', 'field $field is not base64url');
  }
  final padded = text + '=' * ((4 - text.length % 4) % 4);
  try {
    return base64Url.decode(padded);
  } on FormatException {
    throw EnvelopeException('MALFORMED', 'field $field is not base64url');
  }
}

class SealedEnvelope {
  const SealedEnvelope({
    required this.v,
    required this.to,
    required this.id,
    required this.epk,
    required this.nonce,
    required this.ct,
  });

  final int v;

  /// Recipient fingerprint (hex), bound as AAD.
  final String to;

  /// Caller-supplied unique message id, bound as AAD.
  final String id;

  /// Ephemeral X25519 public key, base64url (32 bytes).
  final String epk;

  /// AES-GCM nonce, base64url (12 bytes).
  final String nonce;

  /// Ciphertext including the 16-byte GCM tag, base64url.
  final String ct;

  String serialize() => jsonEncode({
    'v': v,
    'to': to,
    'id': id,
    'epk': epk,
    'nonce': nonce,
    'ct': ct,
  });

  static SealedEnvelope parse(String text) {
    Object? value;
    try {
      value = jsonDecode(text);
    } on FormatException {
      throw EnvelopeException('MALFORMED', 'envelope is not JSON');
    }
    if (value is! Map<String, dynamic> ||
        value['v'] is! num ||
        value['to'] is! String ||
        value['id'] is! String ||
        value['epk'] is! String ||
        value['nonce'] is! String ||
        value['ct'] is! String) {
      throw EnvelopeException('MALFORMED', 'envelope fields missing');
    }
    return SealedEnvelope(
      v: (value['v'] as num).toInt(),
      to: value['to'] as String,
      id: value['id'] as String,
      epk: value['epk'] as String,
      nonce: value['nonce'] as String,
      ct: value['ct'] as String,
    );
  }
}

Uint8List _deriveMessageKey(
  Uint8List sharedSecret,
  Uint8List ephemeralRaw,
  Uint8List recipientRaw,
) => hkdfSha256(
  ikm: sharedSecret,
  salt: [...ephemeralRaw, ...recipientRaw],
  info: _hkdfInfo,
  length: 32,
);

List<int> _aadBytes(String to, String id) =>
    utf8.encode('majlis/e2ee/v$envelopeVersion:$to:$id');

/// Seal UTF-8 plaintext to a recipient public key (base64url raw).
/// [random] is injectable for tests only; production uses Random.secure.
SealedEnvelope sealMessage({
  required String recipientPublicKeyB64,
  required String messageId,
  required String plaintext,
  Random? random,
}) {
  if (messageId.isEmpty) {
    throw EnvelopeException('MALFORMED', 'message id required');
  }
  final recipientRaw = b64UrlDecode(
    recipientPublicKeyB64,
    'recipientPublicKey',
  );
  if (recipientRaw.length != 32) {
    throw EnvelopeException(
      'MALFORMED',
      'recipient public key must be 32 bytes',
    );
  }
  final rng = random ?? Random.secure();
  final ephemeralPrivate = Uint8List.fromList(
    List.generate(32, (_) => rng.nextInt(256)),
  );
  final ephemeralRaw = x25519PublicKey(ephemeralPrivate);
  final shared = x25519(ephemeralPrivate, recipientRaw);
  if (shared == null) {
    throw EnvelopeException('AUTH_FAILED', 'key agreement failed');
  }
  final key = _deriveMessageKey(shared, ephemeralRaw, recipientRaw);
  final to = fingerprintOf(recipientRaw);
  final nonce = Uint8List.fromList(List.generate(12, (_) => rng.nextInt(256)));
  final ct = aes256GcmSeal(
    key: key,
    nonce: nonce,
    plaintext: utf8.encode(plaintext),
    aad: _aadBytes(to, messageId),
  );
  return SealedEnvelope(
    v: envelopeVersion,
    to: to,
    id: messageId,
    epk: b64UrlEncode(ephemeralRaw),
    nonce: b64UrlEncode(nonce),
    ct: b64UrlEncode(ct),
  );
}

/// Open an envelope with the recipient identity. Any tampering with
/// header, ephemeral key, nonce, or ciphertext throws
/// EnvelopeException('AUTH_FAILED'); plaintext is never returned for an
/// unauthenticated envelope.
String openMessage(DeviceIdentity recipient, SealedEnvelope envelope) {
  if (envelope.v != envelopeVersion) {
    throw EnvelopeException(
      'UNSUPPORTED_VERSION',
      'envelope version not supported',
    );
  }
  if (envelope.to != recipient.fingerprint) {
    throw EnvelopeException(
      'WRONG_RECIPIENT',
      'envelope is not addressed to this key',
    );
  }
  if (envelope.id.isEmpty) {
    throw EnvelopeException('MALFORMED', 'message id required');
  }
  final ephemeralRaw = b64UrlDecode(envelope.epk, 'epk');
  final nonce = b64UrlDecode(envelope.nonce, 'nonce');
  final ct = b64UrlDecode(envelope.ct, 'ct');
  if (ephemeralRaw.length != 32 || nonce.length != 12 || ct.length < 16) {
    throw EnvelopeException('MALFORMED', 'envelope field lengths invalid');
  }
  final shared = x25519(recipient.privateKey, ephemeralRaw);
  if (shared == null) {
    throw EnvelopeException('AUTH_FAILED', 'key agreement failed');
  }
  final key = _deriveMessageKey(shared, ephemeralRaw, recipient.publicKey);
  final plain = aes256GcmOpen(
    key: key,
    nonce: nonce,
    ciphertextAndTag: ct,
    aad: _aadBytes(envelope.to, envelope.id),
  );
  if (plain == null) {
    throw EnvelopeException('AUTH_FAILED', 'envelope authentication failed');
  }
  return utf8.decode(plain);
}
