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
// Envelope v2 (sealAuthenticatedMessage/openAuthenticatedMessage,
// A46 2026-12-30, mirror of tree/e2ee) adds DENIABLE sender
// authentication with no new key type and no non-repudiation: sender
// public key inside the ciphertext (relay never learns it), HMAC-
// SHA256 over the transcript keyed by HKDF(X25519(senderStatic,
// recipientStatic)). A third party knowing both public keys cannot
// forge as the sender; the recipient can compute the same MAC, which
// is the deniability. v1 stays UNAUTHENTICATED for interop; the v2
// open path rejects v1 (no silent downgrade).
//
// What this is NOT (same honest limits as the TS reference):
// - No forward secrecy against recipient-key compromise (static key).
// - Replay: message ids are bound in AAD; remembering seen ids is the
//   caller's job (ChatController does it for its session).
import 'dart:convert';
import 'dart:math';
import 'dart:typed_data';

import 'crypto_primitives.dart';

const int envelopeVersion = 1;
const int authenticatedEnvelopeVersion = 2;

class EnvelopeException implements Exception {
  EnvelopeException(this.code, this.message);
  final String
  code; // MALFORMED | UNSUPPORTED_VERSION | WRONG_RECIPIENT | AUTH_FAILED
  // | SENDER_AUTH_FAILED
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

/// Relay queue a device polls, derived from its fingerprint.
/// Both sides derive both names from the exchanged public keys,
/// so no queue negotiation exists to get wrong. 16 hex chars
/// (64 bits) keeps names short; a collision would need two
/// paired devices sharing a 64-bit fingerprint prefix, and the
/// envelope recipient check still rejects wrong-key mail.
String deviceQueueName(String fingerprint) =>
    'device-${fingerprint.substring(0, 16)}';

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
    this.auth,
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

  /// v2 only: sender-auth HMAC-SHA256 (32 bytes), base64url. The
  /// sender public key itself is inside the ciphertext, not here.
  final String? auth;

  String serialize() => jsonEncode({
    'v': v,
    'to': to,
    'id': id,
    'epk': epk,
    'nonce': nonce,
    'ct': ct,
    if (auth != null) 'auth': auth,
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
        value['ct'] is! String ||
        (value['auth'] != null && value['auth'] is! String)) {
      throw EnvelopeException('MALFORMED', 'envelope fields missing');
    }
    return SealedEnvelope(
      v: (value['v'] as num).toInt(),
      to: value['to'] as String,
      id: value['id'] as String,
      epk: value['epk'] as String,
      nonce: value['nonce'] as String,
      ct: value['ct'] as String,
      auth: value['auth'] as String?,
    );
  }
}

Uint8List _deriveMessageKey(
  Uint8List sharedSecret,
  Uint8List ephemeralRaw,
  Uint8List recipientRaw, [
  int version = envelopeVersion,
]) => hkdfSha256(
  ikm: sharedSecret,
  salt: [...ephemeralRaw, ...recipientRaw],
  info: utf8.encode('majlis/e2ee/v$version'),
  length: 32,
);

List<int> _aadBytes(String to, String id, [int version = envelopeVersion]) =>
    utf8.encode('majlis/e2ee/v$version:$to:$id');

List<int> _authTranscript(SealedEnvelope env, String senderFingerprint) =>
    utf8.encode(
      [
        'majlis/e2ee/v2-auth',
        env.to,
        env.id,
        env.epk,
        env.nonce,
        env.ct,
        senderFingerprint,
      ].join('\n'),
    );

/// HMAC keyed by HKDF over the static-static DH secret; salt order
/// (ephemeral || sender || recipient) binds direction, so an A->B
/// envelope reflected to A does not verify as B->A.
Uint8List _senderAuthMac({
  required Uint8List myPrivateKey,
  required Uint8List peerRaw,
  required Uint8List ephemeralRaw,
  required Uint8List senderRaw,
  required Uint8List recipientRaw,
  required List<int> transcript,
}) {
  final dh = x25519(myPrivateKey, peerRaw);
  if (dh == null) {
    throw EnvelopeException(
      'SENDER_AUTH_FAILED',
      'sender key agreement failed',
    );
  }
  final macKey = hkdfSha256(
    ikm: dh,
    salt: [...ephemeralRaw, ...senderRaw, ...recipientRaw],
    info: utf8.encode('majlis/e2ee/v2/sender-auth'),
    length: 32,
  );
  return hmacSha256(macKey, transcript);
}

bool _constantTimeEqual(List<int> a, List<int> b) {
  if (a.length != b.length) return false;
  var diff = 0;
  for (var i = 0; i < a.length; i++) {
    diff |= a[i] ^ b[i];
  }
  return diff == 0;
}

/// Seal UTF-8 plaintext to a recipient public key (base64url raw).
/// v1: UNAUTHENTICATED sender. Prefer [sealAuthenticatedMessage].
/// [random] is injectable for tests only; production uses Random.secure.
SealedEnvelope sealMessage({
  required String recipientPublicKeyB64,
  required String messageId,
  required String plaintext,
  Random? random,
}) => _sealCore(
  envelopeVersion,
  recipientPublicKeyB64: recipientPublicKeyB64,
  messageId: messageId,
  plaintext: plaintext,
  random: random,
);

SealedEnvelope _sealCore(
  int version, {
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
  final key = _deriveMessageKey(shared, ephemeralRaw, recipientRaw, version);
  final to = fingerprintOf(recipientRaw);
  final nonce = Uint8List.fromList(List.generate(12, (_) => rng.nextInt(256)));
  final ct = aes256GcmSeal(
    key: key,
    nonce: nonce,
    plaintext: utf8.encode(plaintext),
    aad: _aadBytes(to, messageId, version),
  );
  return SealedEnvelope(
    v: version,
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
String openMessage(DeviceIdentity recipient, SealedEnvelope envelope) =>
    _openCore(recipient, envelope, envelopeVersion);

String _openCore(
  DeviceIdentity recipient,
  SealedEnvelope envelope,
  int version,
) {
  if (envelope.v != version) {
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
  final key = _deriveMessageKey(
    shared,
    ephemeralRaw,
    recipient.publicKey,
    version,
  );
  final plain = aes256GcmOpen(
    key: key,
    nonce: nonce,
    ciphertextAndTag: ct,
    aad: _aadBytes(envelope.to, envelope.id, version),
  );
  if (plain == null) {
    throw EnvelopeException('AUTH_FAILED', 'envelope authentication failed');
  }
  return utf8.decode(plain);
}

/// A v2 message whose sender MAC verified. [senderFingerprint] is the
/// paired-identity check value; it is deniable authentication, not a
/// signature a third party can verify.
class AuthenticatedMessage {
  const AuthenticatedMessage({
    required this.text,
    required this.senderPublicKeyB64,
    required this.senderFingerprint,
  });
  final String text;
  final String senderPublicKeyB64;
  final String senderFingerprint;
}

/// v2 seal: sender-authenticated (deniable), sender key hidden in ct.
SealedEnvelope sealAuthenticatedMessage({
  required DeviceIdentity sender,
  required String recipientPublicKeyB64,
  required String messageId,
  required String plaintext,
  Random? random,
}) {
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
  final wrapper = jsonEncode({'from': sender.publicKeyB64, 'text': plaintext});
  final env = _sealCore(
    authenticatedEnvelopeVersion,
    recipientPublicKeyB64: recipientPublicKeyB64,
    messageId: messageId,
    plaintext: wrapper,
    random: random,
  );
  final mac = _senderAuthMac(
    myPrivateKey: sender.privateKey,
    peerRaw: recipientRaw,
    ephemeralRaw: b64UrlDecode(env.epk, 'epk'),
    senderRaw: sender.publicKey,
    recipientRaw: recipientRaw,
    transcript: _authTranscript(env, sender.fingerprint),
  );
  return SealedEnvelope(
    v: env.v,
    to: env.to,
    id: env.id,
    epk: env.epk,
    nonce: env.nonce,
    ct: env.ct,
    auth: b64UrlEncode(mac),
  );
}

/// v2 open. Rejects v1 (no downgrade) and, when
/// [expectedSenderPublicKeyB64] is given, any other sender. Plaintext
/// is never returned before the sender MAC verifies.
AuthenticatedMessage openAuthenticatedMessage(
  DeviceIdentity recipient,
  SealedEnvelope envelope, {
  String? expectedSenderPublicKeyB64,
}) {
  if (envelope.v != authenticatedEnvelopeVersion) {
    throw EnvelopeException(
      'UNSUPPORTED_VERSION',
      'authenticated envelope v2 required',
    );
  }
  if (envelope.auth == null) {
    throw EnvelopeException(
      'SENDER_AUTH_FAILED',
      'missing sender authentication',
    );
  }
  final givenMac = b64UrlDecode(envelope.auth!, 'auth');
  if (givenMac.length != 32) {
    throw EnvelopeException(
      'SENDER_AUTH_FAILED',
      'sender authentication malformed',
    );
  }
  final wrapperText = _openCore(
    recipient,
    envelope,
    authenticatedEnvelopeVersion,
  );
  Object? wrapper;
  try {
    wrapper = jsonDecode(wrapperText);
  } on FormatException {
    throw EnvelopeException('SENDER_AUTH_FAILED', 'sender wrapper malformed');
  }
  if (wrapper is! Map<String, dynamic> ||
      wrapper['from'] is! String ||
      wrapper['text'] is! String) {
    throw EnvelopeException('SENDER_AUTH_FAILED', 'sender wrapper malformed');
  }
  final from = wrapper['from'] as String;
  final senderRaw = b64UrlDecode(from, 'from');
  if (senderRaw.length != 32 || b64UrlEncode(senderRaw) != from) {
    throw EnvelopeException('SENDER_AUTH_FAILED', 'sender key malformed');
  }
  if (expectedSenderPublicKeyB64 != null &&
      from != expectedSenderPublicKeyB64) {
    throw EnvelopeException(
      'SENDER_AUTH_FAILED',
      'sender is not the expected peer',
    );
  }
  final senderFingerprint = fingerprintOf(senderRaw);
  final mac = _senderAuthMac(
    myPrivateKey: recipient.privateKey,
    peerRaw: senderRaw,
    ephemeralRaw: b64UrlDecode(envelope.epk, 'epk'),
    senderRaw: senderRaw,
    recipientRaw: recipient.publicKey,
    transcript: _authTranscript(envelope, senderFingerprint),
  );
  if (!_constantTimeEqual(mac, givenMac)) {
    throw EnvelopeException(
      'SENDER_AUTH_FAILED',
      'sender authentication failed',
    );
  }
  return AuthenticatedMessage(
    text: wrapper['text'] as String,
    senderPublicKeyB64: from,
    senderFingerprint: senderFingerprint,
  );
}
