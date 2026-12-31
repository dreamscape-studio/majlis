# Majlis E2EE envelope core

Reference implementation of the sealed-message envelope v1
(ephemeral X25519 + HKDF-SHA256 + AES-256-GCM, platform WebCrypto,
no dependencies). Format, honest limits, and next slices:
`../docs/E2EE-ENVELOPE.md`.

Run tests: `node --test e2ee/tests/envelope.test.ts` from tree root
(12/12 as of 2026-12-30, incl. v2 sender-auth + Dart interop fixture).

Envelope v2 adds deniable sender authentication (HMAC keyed by
static-static X25519 DH; sender key inside the ciphertext; v1 is
unauthenticated and rejected by the v2 open path). Honest limits:
no non-repudiable signature, no forward secrecy against
recipient-key compromise, no replay protection in this layer, and no
Dart/Rust port or real-device/transport run yet — NOT TESTED. Do not
claim "verified sender" or app-level E2EE from this module alone.
