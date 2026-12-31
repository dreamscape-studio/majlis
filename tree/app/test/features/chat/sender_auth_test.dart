// Envelope v2 deniable sender authentication (A46): roundtrip,
// impersonation, downgrade, reflection, TS interop fixture.
import 'package:flutter_test/flutter_test.dart';
import 'package:majlis_app/features/chat/sealed_envelope.dart';

void main() {
  group('envelope v2 sender authentication', () {
    test('roundtrip; sender key and plaintext not on the wire', () {
      final alice = DeviceIdentity.generate();
      final bob = DeviceIdentity.generate();
      final env = sealAuthenticatedMessage(
        sender: alice,
        recipientPublicKeyB64: bob.publicKeyB64,
        messageId: 'a-1',
        plaintext: 'سلام موثّق',
      );
      expect(env.v, 2);
      expect(env.auth, isNotNull);
      final wire = env.serialize();
      expect(wire.contains(alice.publicKeyB64), isFalse);
      expect(wire.contains('سلام'), isFalse);
      final opened = openAuthenticatedMessage(
        bob,
        SealedEnvelope.parse(wire),
        expectedSenderPublicKeyB64: alice.publicKeyB64,
      );
      expect(opened.text, 'سلام موثّق');
      expect(opened.senderFingerprint, alice.fingerprint);
    });

    test('impersonator knowing both public keys cannot forge', () {
      final alice = DeviceIdentity.generate();
      final bob = DeviceIdentity.generate();
      final mallory = DeviceIdentity.generate();
      final forged = sealAuthenticatedMessage(
        sender: mallory,
        recipientPublicKeyB64: bob.publicKeyB64,
        messageId: 'a-2',
        plaintext: 'أنا أليس',
      );
      expect(
        () => openAuthenticatedMessage(
          bob,
          forged,
          expectedSenderPublicKeyB64: alice.publicKeyB64,
        ),
        throwsA(
          isA<EnvelopeException>().having(
            (e) => e.code,
            'code',
            'SENDER_AUTH_FAILED',
          ),
        ),
      );
      // Transplanted auth tag, tampered tag, stripped tag, v1 downgrade.
      final real = sealAuthenticatedMessage(
        sender: alice,
        recipientPublicKeyB64: bob.publicKeyB64,
        messageId: 'a-3',
        plaintext: 'حقيقي',
      );
      SealedEnvelope withAuth(String? auth) => SealedEnvelope(
        v: forged.v,
        to: forged.to,
        id: forged.id,
        epk: forged.epk,
        nonce: forged.nonce,
        ct: forged.ct,
        auth: auth,
      );
      expect(
        () => openAuthenticatedMessage(bob, withAuth(real.auth)),
        throwsA(isA<EnvelopeException>()),
      );
      expect(
        () => openAuthenticatedMessage(bob, withAuth(null)),
        throwsA(isA<EnvelopeException>()),
      );
      final v1 = sealMessage(
        recipientPublicKeyB64: bob.publicKeyB64,
        messageId: 'a-4',
        plaintext: 'downgrade',
      );
      expect(
        () => openAuthenticatedMessage(
          bob,
          v1,
          expectedSenderPublicKeyB64: alice.publicKeyB64,
        ),
        throwsA(isA<EnvelopeException>()),
      );
    });

    test('reflection and self-send', () {
      final alice = DeviceIdentity.generate();
      final bob = DeviceIdentity.generate();
      final env = sealAuthenticatedMessage(
        sender: alice,
        recipientPublicKeyB64: bob.publicKeyB64,
        messageId: 'a-5',
        plaintext: 'انعكاس',
      );
      expect(
        () => openAuthenticatedMessage(
          alice,
          env,
          expectedSenderPublicKeyB64: bob.publicKeyB64,
        ),
        throwsA(isA<EnvelopeException>()),
      );
      final self = sealAuthenticatedMessage(
        sender: alice,
        recipientPublicKeyB64: alice.publicKeyB64,
        messageId: 'a-6',
        plaintext: 'لنفسي',
      );
      expect(
        openAuthenticatedMessage(
          alice,
          self,
          expectedSenderPublicKeyB64: alice.publicKeyB64,
        ).text,
        'لنفسي',
      );
    });

    test('interop: v2 sealed by TypeScript reference opens here', () {
      // Fixture generated 2026-12-30 by tree/e2ee/src/envelope.ts
      // sealAuthenticatedMessage, id "interop-v2-1". Test-only keys.
      final bob = DeviceIdentity.fromPrivateKey(
        b64UrlDecode('kHAMxDmFaYBcs7DtNNTfwT3gb3hfB2cncsCk81SM9kQ', 'priv'),
      );
      expect(bob.publicKeyB64, 'ez5MLGu-FKs-FT1CkM_tzOM98udEUMGG4UEeGDpwIEE');
      final env = SealedEnvelope.parse(
        '{"v":2,"to":"39a17f1a798358b81b3cbc792db3007989364420ed86005a07a61e92eb1133bf",'
        '"id":"interop-v2-1","epk":"jBR9HzQHC2XLs41B4HSenopeBp8CV8g27UX_WKH98EA",'
        '"nonce":"QE-9IGcy1gWZM389",'
        '"ct":"tefbQE5wDCeDhoTTbidgD3-0eGyeu1o2sdku-Y607mUS7ta6ciTybM9PpbBwpuUKB7T6WAjaH0folwNua1VRTddyNUpwR5xfLk0H78x2iPvx6HJpgNeX3Tx5KBwxKwKJPKqZxiDG94C_FMvuvl1cz3JYskSi7wPE",'
        '"auth":"2ZMFakgUqPmaEyagmP70EaO9VpiBtxfLqo9a3o4RAlw"}',
      );
      final opened = openAuthenticatedMessage(
        bob,
        env,
        expectedSenderPublicKeyB64:
            'x5HSL7ar_-WZ6oOfLUBbFy6YqPszKGH0UO3lhVvd_Ws',
      );
      expect(opened.text, 'رسالة موثقة — interop v2 ✓');
      expect(
        opened.senderFingerprint,
        '1d483c010db6e5e5016f1ce42d9cc0fc98eb5020428fadad696ffbcf185f00e5',
      );
    });
  });
}
