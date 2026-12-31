// Pure-Dart crypto primitives for the Majlis sealed envelope, written
// from the public specifications (FIPS 180-4 SHA-256, RFC 5869 HKDF,
// FIPS 197 AES, NIST SP 800-38D AES-GCM, RFC 7748 X25519) because the
// app has no crypto dependency and none may be added without a licence
// row (see README.md in this folder). No code copied from any library;
// correctness is pinned by published test vectors in
// test/features/chat/crypto_primitives_test.dart and by interop with
// the TypeScript reference in tree/e2ee.
//
// HONEST LIMIT: BigInt arithmetic here is NOT constant-time, so this is
// a functional/staging implementation, not a side-channel-hardened one.
// Before a public release, replace these primitives behind the same
// sealed_envelope.dart API with platform crypto (WebCrypto / native)
// or a vetted, licence-recorded package. Do not claim otherwise.
import 'dart:typed_data';

/// Big-endian 64-bit length write as two 32-bit halves.
/// ByteData.setUint64 throws "Uint64 accessor not supported by
/// dart2js" on web — measured run 52973568517: the app crashed
/// before first frame, blank web screenshot. Lengths here are bit
/// lengths of in-memory buffers, exact in a JS number (< 2^53).
void _setUint64BE(ByteData data, int offset, int value) {
  data.setUint32(offset, value ~/ 4294967296);
  data.setUint32(offset + 4, value % 4294967296);
}

// ---------------------------------------------------------------- SHA-256
const _k256 = <int>[
  0x428a2f98,
  0x71374491,
  0xb5c0fbcf,
  0xe9b5dba5,
  0x3956c25b,
  0x59f111f1,
  0x923f82a4,
  0xab1c5ed5,
  0xd807aa98,
  0x12835b01,
  0x243185be,
  0x550c7dc3,
  0x72be5d74,
  0x80deb1fe,
  0x9bdc06a7,
  0xc19bf174,
  0xe49b69c1,
  0xefbe4786,
  0x0fc19dc6,
  0x240ca1cc,
  0x2de92c6f,
  0x4a7484aa,
  0x5cb0a9dc,
  0x76f988da,
  0x983e5152,
  0xa831c66d,
  0xb00327c8,
  0xbf597fc7,
  0xc6e00bf3,
  0xd5a79147,
  0x06ca6351,
  0x14292967,
  0x27b70a85,
  0x2e1b2138,
  0x4d2c6dfc,
  0x53380d13,
  0x650a7354,
  0x766a0abb,
  0x81c2c92e,
  0x92722c85,
  0xa2bfe8a1,
  0xa81a664b,
  0xc24b8b70,
  0xc76c51a3,
  0xd192e819,
  0xd6990624,
  0xf40e3585,
  0x106aa070,
  0x19a4c116,
  0x1e376c08,
  0x2748774c,
  0x34b0bcb5,
  0x391c0cb3,
  0x4ed8aa4a,
  0x5b9cca4f,
  0x682e6ff3,
  0x748f82ee,
  0x78a5636f,
  0x84c87814,
  0x8cc70208,
  0x90befffa,
  0xa4506ceb,
  0xbef9a3f7,
  0xc67178f2,
];

int _rotr(int x, int n) => ((x >> n) | (x << (32 - n))) & 0xffffffff;

Uint8List sha256(List<int> data) {
  final h = <int>[
    0x6a09e667,
    0xbb67ae85,
    0x3c6ef372,
    0xa54ff53a,
    0x510e527f,
    0x9b05688c,
    0x1f83d9ab,
    0x5be0cd19,
  ];
  final bitLen = data.length * 8;
  final padded = BytesBuilder()
    ..add(data)
    ..addByte(0x80);
  while (padded.length % 64 != 56) {
    padded.addByte(0);
  }
  final lenBytes = ByteData(8);
  _setUint64BE(lenBytes, 0, bitLen);
  padded.add(lenBytes.buffer.asUint8List());
  final msg = padded.toBytes();
  final w = Uint32List(64);
  for (var block = 0; block < msg.length; block += 64) {
    for (var i = 0; i < 16; i++) {
      final o = block + i * 4;
      w[i] =
          (msg[o] << 24) | (msg[o + 1] << 16) | (msg[o + 2] << 8) | msg[o + 3];
    }
    for (var i = 16; i < 64; i++) {
      final s0 = _rotr(w[i - 15], 7) ^ _rotr(w[i - 15], 18) ^ (w[i - 15] >> 3);
      final s1 = _rotr(w[i - 2], 17) ^ _rotr(w[i - 2], 19) ^ (w[i - 2] >> 10);
      w[i] = (w[i - 16] + s0 + w[i - 7] + s1) & 0xffffffff;
    }
    var a = h[0], b = h[1], c = h[2], d = h[3];
    var e = h[4], f = h[5], g = h[6], hh = h[7];
    for (var i = 0; i < 64; i++) {
      final s1 = _rotr(e, 6) ^ _rotr(e, 11) ^ _rotr(e, 25);
      final ch = (e & f) ^ (~e & g);
      final t1 = (hh + s1 + ch + _k256[i] + w[i]) & 0xffffffff;
      final s0 = _rotr(a, 2) ^ _rotr(a, 13) ^ _rotr(a, 22);
      final maj = (a & b) ^ (a & c) ^ (b & c);
      final t2 = (s0 + maj) & 0xffffffff;
      hh = g;
      g = f;
      f = e;
      e = (d + t1) & 0xffffffff;
      d = c;
      c = b;
      b = a;
      a = (t1 + t2) & 0xffffffff;
    }
    h[0] = (h[0] + a) & 0xffffffff;
    h[1] = (h[1] + b) & 0xffffffff;
    h[2] = (h[2] + c) & 0xffffffff;
    h[3] = (h[3] + d) & 0xffffffff;
    h[4] = (h[4] + e) & 0xffffffff;
    h[5] = (h[5] + f) & 0xffffffff;
    h[6] = (h[6] + g) & 0xffffffff;
    h[7] = (h[7] + hh) & 0xffffffff;
  }
  final out = ByteData(32);
  for (var i = 0; i < 8; i++) {
    out.setUint32(i * 4, h[i]);
  }
  return out.buffer.asUint8List();
}

Uint8List hmacSha256(List<int> key, List<int> data) {
  var k = key.length > 64 ? sha256(key) : Uint8List.fromList(key);
  if (k.length < 64) {
    k = Uint8List(64)..setRange(0, k.length, k);
  }
  final inner = BytesBuilder()
    ..add([for (final b in k) b ^ 0x36])
    ..add(data);
  final outer = BytesBuilder()
    ..add([for (final b in k) b ^ 0x5c])
    ..add(sha256(inner.toBytes()));
  return sha256(outer.toBytes());
}

/// RFC 5869 HKDF-SHA256.
Uint8List hkdfSha256({
  required List<int> ikm,
  required List<int> salt,
  required List<int> info,
  required int length,
}) {
  final prk = hmacSha256(salt.isEmpty ? Uint8List(32) : salt, ikm);
  final out = BytesBuilder();
  var t = Uint8List(0);
  var counter = 1;
  while (out.length < length) {
    t = hmacSha256(prk, [...t, ...info, counter++]);
    out.add(t);
  }
  return Uint8List.fromList(out.toBytes().sublist(0, length));
}

// ------------------------------------------------------------------- AES
int _gfMul(int a, int b) {
  var r = 0;
  var x = a, y = b;
  while (y != 0) {
    if (y & 1 != 0) r ^= x;
    x = ((x << 1) ^ ((x & 0x80) != 0 ? 0x11b : 0)) & 0xff;
    y >>= 1;
  }
  return r;
}

int _gfPow(int a, int e) {
  var r = 1;
  var base = a;
  var exp = e;
  while (exp != 0) {
    if (exp & 1 != 0) r = _gfMul(r, base);
    base = _gfMul(base, base);
    exp >>= 1;
  }
  return r;
}

/// AES S-box generated from its definition (GF inverse + affine map),
/// so no 256-entry table can carry a transcription typo.
final Uint8List _sbox = () {
  final table = Uint8List(256);
  for (var i = 0; i < 256; i++) {
    final inv = i == 0 ? 0 : _gfPow(i, 254);
    var s = inv ^ 0x63;
    for (var shift = 1; shift <= 4; shift++) {
      s ^= ((inv << shift) | (inv >> (8 - shift))) & 0xff;
    }
    table[i] = s & 0xff;
  }
  return table;
}();

/// AES-256 single-block encryption (FIPS 197). GCM needs only the
/// forward cipher, so no inverse cipher is implemented.
class Aes256 {
  Aes256(List<int> key) : _roundKeys = _expand(key);

  final List<Uint8List> _roundKeys;

  static List<Uint8List> _expand(List<int> key) {
    if (key.length != 32) throw ArgumentError('AES-256 key must be 32 bytes');
    const nk = 8, nr = 14;
    final w = List<Uint8List>.generate(4 * (nr + 1), (_) => Uint8List(4));
    for (var i = 0; i < nk; i++) {
      w[i].setRange(0, 4, key.sublist(i * 4, i * 4 + 4));
    }
    var rcon = 1;
    for (var i = nk; i < w.length; i++) {
      var temp = Uint8List.fromList(w[i - 1]);
      if (i % nk == 0) {
        temp = Uint8List.fromList([
          _sbox[temp[1]] ^ rcon,
          _sbox[temp[2]],
          _sbox[temp[3]],
          _sbox[temp[0]],
        ]);
        rcon = _gfMul(rcon, 2);
      } else if (i % nk == 4) {
        temp = Uint8List.fromList([for (final b in temp) _sbox[b]]);
      }
      for (var j = 0; j < 4; j++) {
        w[i][j] = w[i - nk][j] ^ temp[j];
      }
    }
    return [
      for (var r = 0; r <= nr; r++)
        Uint8List(16)
          ..setRange(0, 4, w[r * 4])
          ..setRange(4, 8, w[r * 4 + 1])
          ..setRange(8, 12, w[r * 4 + 2])
          ..setRange(12, 16, w[r * 4 + 3]),
    ];
  }

  Uint8List encryptBlock(List<int> input) {
    if (input.length != 16) throw ArgumentError('block must be 16 bytes');
    // State is column-major: state[r + 4c] = input[r + 4c].
    final s = Uint8List.fromList(input);
    void addRoundKey(int round) {
      for (var i = 0; i < 16; i++) {
        s[i] ^= _roundKeys[round][i];
      }
    }

    void subBytes() {
      for (var i = 0; i < 16; i++) {
        s[i] = _sbox[s[i]];
      }
    }

    void shiftRows() {
      final t = Uint8List.fromList(s);
      for (var r = 0; r < 4; r++) {
        for (var c = 0; c < 4; c++) {
          s[r + 4 * c] = t[r + 4 * ((c + r) % 4)];
        }
      }
    }

    void mixColumns() {
      for (var c = 0; c < 4; c++) {
        final a0 = s[4 * c],
            a1 = s[4 * c + 1],
            a2 = s[4 * c + 2],
            a3 = s[4 * c + 3];
        s[4 * c] = _gfMul(a0, 2) ^ _gfMul(a1, 3) ^ a2 ^ a3;
        s[4 * c + 1] = a0 ^ _gfMul(a1, 2) ^ _gfMul(a2, 3) ^ a3;
        s[4 * c + 2] = a0 ^ a1 ^ _gfMul(a2, 2) ^ _gfMul(a3, 3);
        s[4 * c + 3] = _gfMul(a0, 3) ^ a1 ^ a2 ^ _gfMul(a3, 2);
      }
    }

    addRoundKey(0);
    for (var round = 1; round < 14; round++) {
      subBytes();
      shiftRows();
      mixColumns();
      addRoundKey(round);
    }
    subBytes();
    shiftRows();
    addRoundKey(14);
    return s;
  }
}

// --------------------------------------------------------------- AES-GCM
BigInt _gf128Mul(BigInt x, BigInt y) {
  // SP 800-38D Algorithm 1, reduction polynomial x^128+x^7+x^2+x+1.
  final r = BigInt.parse('e1000000000000000000000000000000', radix: 16);
  var z = BigInt.zero;
  var v = y;
  for (var i = 0; i < 128; i++) {
    if (((x >> (127 - i)) & BigInt.one) == BigInt.one) z ^= v;
    if ((v & BigInt.one) == BigInt.zero) {
      v >>= 1;
    } else {
      v = (v >> 1) ^ r;
    }
  }
  return z;
}

BigInt _bytesToBig(List<int> bytes) {
  var v = BigInt.zero;
  for (final b in bytes) {
    v = (v << 8) | BigInt.from(b);
  }
  return v;
}

Uint8List _bigTo16(BigInt v) {
  final out = Uint8List(16);
  var x = v;
  for (var i = 15; i >= 0; i--) {
    out[i] = (x & BigInt.from(0xff)).toInt();
    x >>= 8;
  }
  return out;
}

Uint8List _ghash(BigInt h, List<int> aad, List<int> ciphertext) {
  var y = BigInt.zero;
  void absorb(List<int> data) {
    for (var i = 0; i < data.length; i += 16) {
      final end = i + 16 <= data.length ? i + 16 : data.length;
      final block = Uint8List(16)..setRange(0, end - i, data.sublist(i, end));
      y = _gf128Mul(y ^ _bytesToBig(block), h);
    }
  }

  absorb(aad);
  absorb(ciphertext);
  final lens = ByteData(16);
  _setUint64BE(lens, 0, aad.length * 8);
  _setUint64BE(lens, 8, ciphertext.length * 8);
  y = _gf128Mul(y ^ _bytesToBig(lens.buffer.asUint8List()), h);
  return _bigTo16(y);
}

Uint8List _gcmCrypt(Aes256 aes, Uint8List j0, List<int> data) {
  final out = Uint8List(data.length);
  final counter = Uint8List.fromList(j0);
  for (var i = 0; i < data.length; i += 16) {
    // inc32: increment only the rightmost 32 bits.
    final ctr = ByteData.sublistView(counter).getUint32(12);
    ByteData.sublistView(counter).setUint32(12, (ctr + 1) & 0xffffffff);
    final keystream = aes.encryptBlock(counter);
    final end = i + 16 <= data.length ? i + 16 : data.length;
    for (var j = i; j < end; j++) {
      out[j] = data[j] ^ keystream[j - i];
    }
  }
  return out;
}

/// AES-256-GCM seal with a 96-bit nonce; returns ciphertext || 16-byte tag,
/// matching WebCrypto's AES-GCM output layout used by tree/e2ee.
Uint8List aes256GcmSeal({
  required List<int> key,
  required List<int> nonce,
  required List<int> plaintext,
  required List<int> aad,
}) {
  if (nonce.length != 12) throw ArgumentError('GCM nonce must be 12 bytes');
  final aes = Aes256(key);
  final h = _bytesToBig(aes.encryptBlock(Uint8List(16)));
  final j0 = Uint8List(16)
    ..setRange(0, 12, nonce)
    ..[15] = 1;
  final ciphertext = _gcmCrypt(aes, j0, plaintext);
  final s = _ghash(h, aad, ciphertext);
  final tagMask = aes.encryptBlock(j0);
  final tag = Uint8List(16);
  for (var i = 0; i < 16; i++) {
    tag[i] = s[i] ^ tagMask[i];
  }
  return Uint8List.fromList([...ciphertext, ...tag]);
}

/// Opens ciphertext || tag; returns null on any authentication failure.
/// Plaintext is never returned for an unauthenticated input.
Uint8List? aes256GcmOpen({
  required List<int> key,
  required List<int> nonce,
  required List<int> ciphertextAndTag,
  required List<int> aad,
}) {
  if (nonce.length != 12 || ciphertextAndTag.length < 16) return null;
  final aes = Aes256(key);
  final h = _bytesToBig(aes.encryptBlock(Uint8List(16)));
  final j0 = Uint8List(16)
    ..setRange(0, 12, nonce)
    ..[15] = 1;
  final ciphertext = ciphertextAndTag.sublist(0, ciphertextAndTag.length - 16);
  final givenTag = ciphertextAndTag.sublist(ciphertextAndTag.length - 16);
  final s = _ghash(h, aad, ciphertext);
  final tagMask = aes.encryptBlock(j0);
  var diff = 0;
  for (var i = 0; i < 16; i++) {
    diff |= givenTag[i] ^ s[i] ^ tagMask[i];
  }
  if (diff != 0) return null;
  return _gcmCrypt(aes, j0, ciphertext);
}

// ---------------------------------------------------------------- X25519
final BigInt _p = (BigInt.one << 255) - BigInt.from(19);
final BigInt _a24 = BigInt.from(121665); // (486662 - 2) / 4

BigInt _decodeLittleEndian(List<int> bytes, {bool maskTopBit = false}) {
  var v = BigInt.zero;
  for (var i = bytes.length - 1; i >= 0; i--) {
    v = (v << 8) | BigInt.from(bytes[i]);
  }
  if (maskTopBit) v &= (BigInt.one << 255) - BigInt.one;
  return v;
}

Uint8List _encodeLittleEndian32(BigInt v) {
  final out = Uint8List(32);
  var x = v;
  for (var i = 0; i < 32; i++) {
    out[i] = (x & BigInt.from(0xff)).toInt();
    x >>= 8;
  }
  return out;
}

/// RFC 7748 X25519. Returns the 32-byte shared secret, or null when the
/// result is the all-zero value (small-order peer key) — callers must
/// treat null as authentication failure, never use the secret.
Uint8List? x25519(List<int> privateKey, List<int> peerPublicKey) {
  if (privateKey.length != 32 || peerPublicKey.length != 32) return null;
  final k = Uint8List.fromList(privateKey);
  k[0] &= 248;
  k[31] &= 127;
  k[31] |= 64;
  final scalar = _decodeLittleEndian(k);
  final x1 = _decodeLittleEndian(peerPublicKey, maskTopBit: true) % _p;
  var x2 = BigInt.one, z2 = BigInt.zero, x3 = x1, z3 = BigInt.one;
  var swap = 0;
  BigInt mod(BigInt v) => v % _p;
  for (var t = 254; t >= 0; t--) {
    final bit = ((scalar >> t) & BigInt.one).toInt();
    swap ^= bit;
    if (swap == 1) {
      final tx = x2;
      x2 = x3;
      x3 = tx;
      final tz = z2;
      z2 = z3;
      z3 = tz;
    }
    swap = bit;
    final a = mod(x2 + z2), aa = mod(a * a);
    final b = mod(x2 - z2), bb = mod(b * b);
    final e = mod(aa - bb);
    final c = mod(x3 + z3), d = mod(x3 - z3);
    final da = mod(d * a), cb = mod(c * b);
    x3 = mod((da + cb) * (da + cb));
    z3 = mod(x1 * mod((da - cb) * (da - cb)));
    x2 = mod(aa * bb);
    z2 = mod(e * mod(aa + mod(_a24 * e)));
  }
  if (swap == 1) {
    final tx = x2;
    x2 = x3;
    x3 = tx;
    final tz = z2;
    z2 = z3;
    z3 = tz;
  }
  final result = mod(x2 * z2.modPow(_p - BigInt.two, _p));
  if (result == BigInt.zero) return null;
  return _encodeLittleEndian32(result);
}

/// X25519 public key for a 32-byte private key (base point u = 9).
Uint8List x25519PublicKey(List<int> privateKey) {
  final base = Uint8List(32)..[0] = 9;
  final pub = x25519(privateKey, base);
  if (pub == null) throw StateError('invalid private key');
  return pub;
}
