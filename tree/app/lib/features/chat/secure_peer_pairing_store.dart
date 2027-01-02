// Peer pairing (public-key exchange) over the device KeyStore —
// the last piece README named for real peer chat: each device
// shows a pairing code carrying its public key, the user pastes
// the peer's code in Settings, and startup then seals to that
// exact key (envelope v2 sender must be exactly the paired peer)
// over the user's configured relay.
//
// A pairing code is `majlis-pair-v1:<publicKeyB64>:<fingerprint>`
// where fingerprint is the full SHA-256 hex of the raw key: a
// transcription/paste error that changes the key fails the
// fingerprint check instead of silently pairing with a stranger's
// or a corrupted key. The code contains only public material —
// sharing it is safe; it grants nothing by itself. Pairing is
// NOT identity verification: the user must compare the shown
// fingerprint with the peer through a channel they trust, or a
// substituted code pairs them with whoever supplied it. The
// screen says to compare; this layer cannot do it for them.
//
// Fail-closed rules, pinned by
// test/features/chat/peer_pairing_test.dart:
//  * Strict code shape: exact prefix, canonical base64url
//    32-byte key in canonical field form (bit 255 clear,
//    u < 2^255-19 — aliases of a key are refused, including an
//    alias of this device's own), fingerprint must match the
//    key, key must not
//    be a low-order X25519 point (key agreement would fail on
//    every send), and pairing with this device's own key is
//    refused — a self-pairing labelled "peer" would be a lie.
//  * A stored record that does not parse strictly throws on
//    load and is never treated as "not paired": startup stays
//    on the labelled self-chat and Settings surfaces the
//    failure, with Clear or saving a fresh code as the explicit
//    recovery.
//  * Save writes then reads back byte-exact; clear deletes then
//    verifies absence; operations on one instance serialize.
//  * Peer mode needs BOTH a pairing and a configured relay at
//    startup (main.dart): pairing alone never sends peer
//    envelopes into the in-memory loopback and calls it chat.
//  * Cross-process races and real-device secure storage are
//    NOT TESTED, same limit as the identity/journal stores.
//    Zero new dependencies.
import 'dart:convert';
import 'dart:typed_data';

import '../security/secure_key_store.dart';
import 'crypto_primitives.dart';
import 'sealed_envelope.dart';

/// Canonical X25519 public key check: the ladder masks bit 255
/// and reduces mod p = 2^255-19, so a key with bit 255 set, or
/// u >= p, is an alias of a different byte string — same
/// effective key, different fingerprint and queue. Accepting
/// one would let an alias of this device's own key bypass the
/// own-code refusal (self-chat labelled peer, mail enqueued on
/// a queue nobody polls) and black-hole a peer alias the same
/// way. Real ladder output is always canonical (mod p, bit 255
/// clear), so legitimate codes are unaffected.
bool _isCanonicalPublicKey(Uint8List raw) {
  if (raw.length != 32 || raw[31] & 0x80 != 0) return false;
  var u = BigInt.zero;
  for (var i = 31; i >= 0; i--) {
    u = (u << 8) | BigInt.from(raw[i]);
  }
  return u < (BigInt.one << 255) - BigInt.from(19);
}

/// The shareable pairing code for a device public key
/// (base64url raw). Public material only.
String pairingCodeFor(String publicKeyB64) {
  final raw = b64UrlDecode(publicKeyB64, 'publicKey');
  if (raw.length != 32 ||
      b64UrlEncode(raw) != publicKeyB64 ||
      !_isCanonicalPublicKey(raw)) {
    throw const FormatException('public key is not canonical 32-byte');
  }
  return '${PeerPairing.codePrefix}$publicKeyB64:${fingerprintOf(raw)}';
}

/// A validated pairing with one peer device.
class PeerPairing {
  PeerPairing._(this.publicKeyB64, this.fingerprint);

  static const String codePrefix = 'majlis-pair-v1:';

  /// Validates a pasted pairing [code]. [ownPublicKeyB64] is
  /// this device's key: pairing with it is refused. Throws
  /// [FormatException] with a generic message on any problem;
  /// the code itself is public, but errors still never echo it.
  factory PeerPairing.validated(
    String code, {
    required String ownPublicKeyB64,
  }) {
    final text = code.trim();
    if (!text.startsWith(codePrefix)) {
      throw const FormatException('not a Majlis pairing code');
    }
    final parts = text.substring(codePrefix.length).split(':');
    if (parts.length != 2) {
      throw const FormatException('pairing code is malformed');
    }
    final Uint8List raw;
    try {
      raw = b64UrlDecode(parts[0], 'peerPublicKey');
    } on EnvelopeException {
      throw const FormatException('pairing code key is malformed');
    }
    if (raw.length != 32 ||
        b64UrlEncode(raw) != parts[0] ||
        !_isCanonicalPublicKey(raw)) {
      throw const FormatException('pairing code key is malformed');
    }
    final fingerprint = fingerprintOf(raw);
    if (parts[1] != fingerprint) {
      throw const FormatException(
        'pairing code fingerprint does not match its key',
      );
    }
    if (parts[0] == ownPublicKeyB64) {
      throw const FormatException('that is this device\'s own pairing code');
    }
    // Low-order point check: agreement with a fixed scalar
    // reveals nothing and must not come back all-zero/null, or
    // every seal to this peer would fail at send time instead
    // of the pairing being refused here.
    final probe = x25519(
      Uint8List.fromList(List.generate(32, (i) => i + 1)),
      raw,
    );
    if (probe == null) {
      throw const FormatException('pairing code key is not usable');
    }
    return PeerPairing._(parts[0], fingerprint);
  }

  /// Peer public key, canonical base64url (32 raw bytes).
  final String publicKeyB64;

  /// SHA-256 of the raw peer key, lowercase hex — the value
  /// the user compares with the peer out of band.
  final String fingerprint;

  /// Relay queue this peer polls; symmetric with the queue
  /// name this device polls for itself.
  String get peerQueue => deviceQueueName(fingerprint);
}

class SecurePeerPairingStore {
  SecurePeerPairingStore(this._keyStore);

  /// Dotted key; key-store keys match `^[a-z][a-z0-9._-]{0,127}$`.
  static const String storageKey = 'peer.pairing.v1';

  static const int _recordVersion = 1;

  final KeyStore _keyStore;

  /// Tail of the serialized operation chain; a failed attempt
  /// propagates to its own caller only.
  Future<void> _tail = Future<void>.value();

  Future<T> _serialized<T>(Future<T> Function() op) {
    final run = _tail.then((_) => op());
    _tail = run.then((_) {}, onError: (_) {});
    return run;
  }

  /// The stored pairing, or null when none was ever saved.
  /// Throws on a corrupt record or store failure — never
  /// silently reports "not paired". [ownPublicKeyB64] refuses
  /// a stored self-pairing the same way fresh input is refused.
  Future<PeerPairing?> load({required String ownPublicKeyB64}) =>
      _serialized(() async {
        final stored = await _keyStore.read(storageKey);
        if (stored == null) return null;
        return _parse(stored, ownPublicKeyB64: ownPublicKeyB64);
      });

  Future<void> save(PeerPairing pairing) => _serialized(() async {
    final record = _serialize(pairing);
    await _keyStore.write(storageKey, record);
    final readBack = await _keyStore.read(storageKey);
    if (readBack != record) {
      throw StateError(
        'peer pairing write was not kept by the key store; '
        'refusing to claim the peer is paired',
      );
    }
  });

  Future<void> clear() => _serialized(() async {
    await _keyStore.delete(storageKey);
    if (await _keyStore.read(storageKey) != null) {
      throw StateError(
        'peer pairing delete was not kept by the key store; '
        'the stored pairing may still be present',
      );
    }
  });

  String _serialize(PeerPairing pairing) => jsonEncode({
    'v': _recordVersion,
    'publicKey': pairing.publicKeyB64,
    'fingerprint': pairing.fingerprint,
  });

  PeerPairing _parse(String stored, {required String ownPublicKeyB64}) {
    Object? decoded;
    try {
      decoded = jsonDecode(stored);
    } on FormatException {
      throw const FormatException(
        'stored peer pairing is not JSON; refusing to treat it as absent',
      );
    }
    if (decoded is! Map<String, dynamic> ||
        decoded.length != 3 ||
        decoded['v'] != _recordVersion ||
        decoded['publicKey'] is! String ||
        decoded['fingerprint'] is! String) {
      throw const FormatException(
        'stored peer pairing record is malformed; '
        'refusing to treat it as absent',
      );
    }
    // Re-validate through the same path as pasted input, and
    // require canonical form: a non-canonical record was not
    // written by this store.
    final pairing = PeerPairing.validated(
      '${PeerPairing.codePrefix}${decoded['publicKey']}:'
      '${decoded['fingerprint']}',
      ownPublicKeyB64: ownPublicKeyB64,
    );
    if (pairing.publicKeyB64 != decoded['publicKey'] ||
        pairing.fingerprint != decoded['fingerprint']) {
      throw const FormatException(
        'stored peer pairing record is not in canonical form; '
        'refusing to treat it as absent',
      );
    }
    return pairing;
  }
}
