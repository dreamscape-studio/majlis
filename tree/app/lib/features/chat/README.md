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
- `chat_screen.dart` — UI; all 9 `chat*` strings come from
  `AppLocalizations` (the 14 ARB catalogues), so every launch locale
  renders its own translation. The old ar/en `chat_strings.dart`
  fallback classes are deleted.

## What ships in the app today

A **labelled local self-loopback**: the device seals to its own key,
enqueues on its own queue in the loopback relay, polls it back and
opens it. No outgoing bubble is faked — a message appears only after
the full seal → relay → open path. The notice banner says so in the
UI. Peer pairing now exists (Settings → Peer pairing,
`peer_pairing_screen.dart` + `secure_peer_pairing_store.dart`):
each device shows a pairing code (`majlis-pair-v1:<publicKey>:
<fingerprint>`, public material only, fingerprint catches paste
errors), the peer's code persists only in the secure key store,
own-code and low-order keys are refused, and a corrupt stored
pairing surfaces in Settings instead of silently unpairing.
Peer chat runs only when BOTH a pairing and a relay config are
stored at startup: seal to the paired key, enqueue on
`device-<peer fingerprint prefix>`, poll the own derived queue,
sender must be exactly the paired peer. Pairing without a relay
stays on the labelled self-chat — peer envelopes are never sealed
into the in-memory loopback and called delivered. Pairing is not
identity verification: whoever supplied the pasted code is who
messages seal to, so the screen tells the user to compare
fingerprints with the peer through a channel they trust. Both
devices must configure the same relay (endpoint and tokens):
different relays black-hole peer mail while the peer notice
shows, and nothing in this layer can detect that.
Relay configuration UI now exists (Settings → Relay settings,
`relay_config_screen.dart` + `secure_relay_config_store.dart`):
endpoint + separately scoped enqueue/poll/ack tokens persist only
in the secure key store, validated by the transport's own
https-only rules, and startup selects `HttpRelayTransport` over
the loopback when a valid config is stored (chat notice then
says relay, not loopback; still self-addressed until a peer is
also paired, when the notice says peer chat).
Saving/clearing applies at next app start and the screen says
so. Clearing the relay config or the pairing asks for
confirmation first (Cancel is the safe default); cancelling
leaves the stored record untouched. A corrupt stored config never silently loops back unnoticed
and never bricks startup: the app enters on the labelled
loopback and Settings surfaces the failure, with Clear or
saving a fresh config as the explicit recovery. The device
identity persists in the secure key store
(`secure_device_identity_store.dart`, wired in `main.dart`):
load-or-create once, strict record parsing, corrupt records and
store failures fail closed with a localized retry surface — never
an ephemeral fallback identity. The chat journals persist there
too (`secure_chat_journals.dart`, wired in `main.dart`): the
durable outbox (pending/dead-lettered sealed envelopes) and the
seen-id replay journal load before the router exists, every
journal append is awaited before the state it records moves, and
a corrupt or unreadable journal fails startup closed with its
own localized retry surface — never an in-memory substitute that
would fake-lose pending messages or re-show replays. The HTTP
transport itself is implemented and verified locally (below); it is
not yet the shipped default.

## Honest limits — do not overclaim

- **Sender authentication is deniable, not a signature (v2, A46).**
  Chat seals/opens only envelope v2: sender key inside the
  ciphertext, HMAC keyed by static-static X25519 DH, sender must be
  exactly the paired peer. Impersonators and v1 downgrades are
  rejected. The recipient can compute the same MAC (deniability), so
  no third-party-verifiable proof exists — never claim one.
- **Replay** is guarded by the durable SeenIdJournal over the
  device secure store in the shipped wiring (in-memory only in
  tests/previews); cross-device replay is not prevented by this
  layer. Journal documents are whole-document rewrites capped at
  1 MiB each — approaching the cap is the trigger to move to a
  file store. The outbox journal compacts at 512 KiB to the
  minimal equivalent journal (pending/dead entries with attempt
  counts, one small ack tombstone per done key, payloads
  dropped), so acked history no longer accumulates at payload
  size; tombstones still accumulate at tens of bytes per
  message, which is what the file-store trigger remains for.
- **Oversized messages are refused before queueing.**
  `ChatController.send` rejects text whose sealed envelope would
  exceed the 256 KiB relay payload cap (`relayMaxPayloadBytes`,
  shared with both transports) with `MessageTooLargeException` —
  nothing is journaled and no dead letter is manufactured for the
  relay to refuse permanently on every retry. The screen shows a
  localized shorten-it notice (226 keys × 14) and keeps the draft.
  Already-queued oversized envelopes from before this guard still
  dead-letter and need Discard; the guard does not rewrite them.
- **No forward secrecy** against recipient-key compromise (static
  recipient key, same as the TS reference).
- **Pure-Dart BigInt crypto is not constant-time.** Functional and
  vector-verified, not side-channel-hardened. Before public release,
  swap the primitives behind the same `sealed_envelope.dart` API for
  platform crypto or a vetted, licence-recorded package.
- **NOT TESTED:** a real deployed relay over the internet (user's
  own free relay account), provider durability, multi-device
  delivery, real-device (Android/iOS) run, identity/journal/relay-config/
  peer-pairing persistence on a real device's secure storage
  (fake-backend tests only), pairing-code exchange between two
  real devices, cross-process journal races, web HTTP sender
  (a stored config on web surfaces as a Settings error on the
  labelled loopback, never a silent relay claim). Verified 2026-12-28 locally:
  two-party seal → `HttpRelayTransport` → real tree/relay TypeScript
  handler over loopback HTTP → poll/open/ack, Arabic plaintext,
  wrong-scope token rejected UNAUTHORIZED by the handler. That
  proves the app↔relay contract, not any deployment.
