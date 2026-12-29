// Published test vectors pinning the pure-Dart primitives:
// FIPS 180-4 (SHA-256), RFC 5869 (HKDF), FIPS 197 (AES-256),
// NIST SP 800-38D (AES-256-GCM), RFC 7748 (X25519).
import 'dart:convert';
import 'dart:typed_data';

import 'package:flutter_test/flutter_test.dart';
import 'package:majlis_app/features/chat/crypto_primitives.dart';

Uint8List hex(String s) => Uint8List.fromList([
  for (var i = 0; i < s.length; i += 2)
    int.parse(s.substring(i, i + 2), radix: 16),
]);

String toHex(List<int> b) =>
    b.map((x) => x.toRadixString(16).padLeft(2, '0')).join();

void main() {
  test('SHA-256 FIPS 180-4 examples', () {
    expect(
      toHex(sha256(utf8.encode('abc'))),
      'ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad',
    );
    expect(
      toHex(sha256(const [])),
      'e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855',
    );
  });

  test('HKDF-SHA256 RFC 5869 test case 1', () {
    final okm = hkdfSha256(
      ikm: Uint8List.fromList(List.filled(22, 0x0b)),
      salt: hex('000102030405060708090a0b0c'),
      info: hex('f0f1f2f3f4f5f6f7f8f9'),
      length: 42,
    );
    expect(
      toHex(okm),
      '3cb25f25faacd57a90434f64d0362f2a2d2d0a90cf1a5a4c5db02d56ecc4c5'
      'bf34007208d5b887185865',
    );
  });

  test('AES-256 FIPS 197 example', () {
    final aes = Aes256(
      hex(
        '000102030405060708090a0b0c0d0e0f'
        '101112131415161718191a1b1c1d1e1f',
      ),
    );
    expect(
      toHex(aes.encryptBlock(hex('00112233445566778899aabbccddeeff'))),
      '8ea2b7ca516745bfeafc49904b496089',
    );
  });

  test('AES-256-GCM zero vector (SP 800-38D) seal + open + tamper', () {
    final sealed = aes256GcmSeal(
      key: Uint8List(32),
      nonce: Uint8List(12),
      plaintext: Uint8List(16),
      aad: const [],
    );
    expect(
      toHex(sealed),
      'cea7403d4d606b6e074ec5d3baf39d18d0d1c8a799996bf0265b98b5d48ab919',
    );
    expect(
      aes256GcmOpen(
        key: Uint8List(32),
        nonce: Uint8List(12),
        ciphertextAndTag: sealed,
        aad: const [],
      ),
      Uint8List(16),
    );
    final tampered = Uint8List.fromList(sealed)..[0] ^= 1;
    expect(
      aes256GcmOpen(
        key: Uint8List(32),
        nonce: Uint8List(12),
        ciphertextAndTag: tampered,
        aad: const [],
      ),
      isNull,
    );
    // AAD is authenticated too.
    expect(
      aes256GcmOpen(
        key: Uint8List(32),
        nonce: Uint8List(12),
        ciphertextAndTag: sealed,
        aad: utf8.encode('other'),
      ),
      isNull,
    );
  });

  test('X25519 RFC 7748 Alice/Bob', () {
    final alicePriv = hex(
      '77076d0a7318a57d3c16c17251b26645df4c2f87ebc0992ab177fba51db92c2a',
    );
    // Bob's published public key (RFC 7748 section 6.1).
    final bobPub = hex(
      'de9edb7d7b7dc1b4d35b61c2ece435373f8343c85b78674dadfc7e146f882b4f',
    );
    expect(
      toHex(x25519PublicKey(alicePriv)),
      '8520f0098930a754748b7ddcb43ef75a0dbf3a0d26381af4eba4a98eaa9b4e6a',
    );
    expect(
      toHex(x25519(alicePriv, bobPub)!),
      '4a5d9d5ba4ce2de1728e3bf480350f25e07e21c947d19e3376f09b3c1e161742',
    );
    // Commutativity on fresh keys.
    final aPriv = hex(
      'a546e36bf0527c9d3b16154b82465edd62144c0ac1fc5a18506a2244ba449ac4',
    );
    final bPriv = hex(
      '4b66e9d4d1b4673c5ad22691957d6af5c11b6421e0ea01d42ca4db92e44f2b0c',
    );
    expect(
      x25519(aPriv, x25519PublicKey(bPriv)),
      x25519(bPriv, x25519PublicKey(aPriv)),
    );
  });

  test('X25519 small-order peer key is rejected (all-zero secret)', () {
    expect(x25519(Uint8List(32)..[0] = 1, Uint8List(32)), isNull);
  });
}
