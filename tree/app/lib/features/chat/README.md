# Chat wiring (UI ↔ relay ↔ E2EE)

First real chat screen, wired end to end through an app-side adapter.
Route `/chat`, linked from the team home. Arabic RTL, navy-gold,
Simple surface; Pro mode adds per-bubble envelope diagnostics
(relay sequence, sealed-envelope byte size, message id) and the
failed-to-open count.

## Path a message takes

```
compose → ChatController.send
        → sealAuthenticatedMessage (sealed_envelope.dart, envelope v2)
        → RelayTransport.enqueue(peerQueue, envelope JSON, idempotencyKey=id)
peer    → ChatController.poll → RelayTransport.poll(myQueue)
        → openMessage → bubble → ack
```

- `sealed_envelope.dart` — Dart port of `tree/e2ee/src/envelope.ts`,
  same wire format and derivation (ephemeral X25519 → HKDF-SHA256,
  salt = ephemeralPub‖recipientPub, info `majlis/e2ee/v1` →
  AES-256-GCM, header as AAD). Interop both directions with the TS
  reference is tested (pinned TS-sealed fixture in
  `test/features/chat/chat_wiring_test.dart`; Dart-sealed → TS-opened
  verified 2026-12-28).
- `crypto_primitives.dart` — SHA-256 / HMAC / HKDF / AES-256 /
  AES-GCM / X25519 written from the public specs (FIPS 180-4,
  RFC 5869, FIPS 197, SP 800-38D, RFC 7748) because the app has no
  crypto dependency and none may be added without a licence row.
  Published test vectors pin every primitive.
- `relay_transport.dart` — the relay contract mirroring `tree/relay`
  semantics (enqueue/poll/ack, per-queue seq, idempotency dedup,
  visibility timeout + redelivery, 256 KiB payload cap).
  `LoopbackRelayTransport` is the in-memory implementation.
- `http_relay_transport.dart` — `HttpRelayTransport` against the
  tree/relay contract v1 (`POST /v1/queues/{queue}/messages|poll|ack`,
  separately scoped Bearer token per operation, https-only except
  loopback, contract-version + strict response checks, relay error
  code/status/retryable mapping, network failures wrapped without
  leaking headers). Pure Dart with an injected sender;
  `relay_http_sender.dart` provides the dart:io sender where
  available and fails loudly on web (fetch sender NOT TESTED /
  pending). No endpoint or token is hardcoded.
- `chat_controller.dart` — seal/relay/open adapter, session replay
  guard (seen envelope ids dropped), tampered/malformed envelopes
  counted (`failedToOpen`) and acked so poison cannot block the queue.
- `chat_screen.dart` / `chat_strings.dart` — UI + ar/en strings.
  `chat*` keys added to all 14 ARB catalogues (parity kept); until
  the I-03 catalog is wired, non-ar locales fall back to the English
  strings class — noted in code, not hidden.

## What ships in the app today

A **labelled local self-loopback**: the device seals to its own key,
enqueues on its own queue in the loopback relay, polls it back and
opens it. No outgoing bubble is faked — a message appears only after
the full seal → relay → open path. The notice banner says so in the
UI. Two-party chat over one shared relay is proven in tests; what is
missing for real peer chat is pairing (exchanging public keys),
persisting the device identity in the secure key store, and relay
configuration UI (endpoint + scoped tokens into the secure key
store) selecting `HttpRelayTransport` over the loopback. The HTTP
transport itself is implemented and verified locally (below); it is
not yet the shipped default.

## Honest limits — do not overclaim

- **Sender authentication is deniable, not a signature (v2, A46).**
  Chat seals/opens only envelope v2: sender key inside the
  ciphertext, HMAC keyed by static-static X25519 DH, sender must be
  exactly the paired peer. Impersonators and v1 downgrades are
  rejected. The recipient can compute the same MAC (deniability), so
  no third-party-verifiable proof exists — never claim one.
- **Replay** is guarded by the durable SeenIdJournal when a
  file-backed store is injected (in-memory by default in loopback);
  cross-device replay is not prevented by this layer.
- **No forward secrecy** against recipient-key compromise (static
  recipient key, same as the TS reference).
- **Pure-Dart BigInt crypto is not constant-time.** Functional and
  vector-verified, not side-channel-hardened. Before public release,
  swap the primitives behind the same `sealed_envelope.dart` API for
  platform crypto or a vetted, licence-recorded package.
- **NOT TESTED:** a real deployed relay over the internet (user's
  own free relay account), provider durability, multi-device
  delivery, real-device (Android/iOS) run, identity persistence via
  secure storage, web HTTP sender. Verified 2026-12-28 locally:
  two-party seal → `HttpRelayTransport` → real tree/relay TypeScript
  handler over loopback HTTP → poll/open/ack, Arabic plaintext,
  wrong-scope token rejected UNAUTHORIZED by the handler. That
  proves the app↔relay contract, not any deployment.
