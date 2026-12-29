# Majlis E2EE envelope core

Reference implementation of the sealed-message envelope v1
(ephemeral X25519 + HKDF-SHA256 + AES-256-GCM, platform WebCrypto,
no dependencies). Format, honest limits, and next slices:
`../docs/E2EE-ENVELOPE.md`.

Run tests: `node --test e2ee/tests/envelope.test.ts` from tree root
(8/8 as of 2026-12-27).

Honest limits: no sender authentication, no forward secrecy against
recipient-key compromise, no replay protection in this layer, and no
Dart/Rust port or real-device/transport run yet — NOT TESTED. Do not
claim "verified sender" or app-level E2EE from this module alone.
