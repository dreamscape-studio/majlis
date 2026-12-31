# E2EE sealed envelope v1 — first encrypted-message core slice

Date: 2026-12-27. Status: code integrated, tests passing (see below).
Builds on E2EE-TRANSPORT-IROH.md (transport) and KEY-STORAGE.md
(device key storage). Nero endorsed encrypted chats 2026-12-26.

## What shipped

`e2ee/src/envelope.ts` — a reference implementation of the Majlis
sealed-message envelope, using only platform WebCrypto. No new
dependency, so no new licence entry is needed (recorded in
THIRD-PARTY-LICENCES.md as stdlib-only).

Construction (v1):
- Recipient device keypair: X25519. Public key (32 raw bytes,
  base64url) is shareable for pairing; fingerprint is SHA-256 hex.
- Per message: fresh ephemeral X25519 keypair, shared secret with the
  recipient public key.
- HKDF-SHA256, salt = ephemeralPub || recipientPub,
  info = "majlis/e2ee/v1", deriving an AES-256-GCM key.
- AES-256-GCM, random 96-bit nonce, header
  `majlis/e2ee/v1:<recipient-fingerprint>:<message-id>` bound as AAD.
- Serialized envelope is JSON: `{v,to,id,epk,nonce,ct}` (base64url).
  Relay/transport (iroh, centrifugo, queue) only ever sees this.

## Honest limits — what v1 does NOT provide

- **No sender authentication.** Anyone knowing a recipient public key
  can seal to it. Sender signatures/identity binding are the next
  slice; UI must not claim "verified sender" from this layer.
- **No forward secrecy** against recipient private-key compromise
  (static recipient key). A ratcheting session protocol is a later
  slice; candidate evaluation must respect the permissive-licence
  rule (e.g. libsignal is AGPL — reference only, never embedded).
- **No replay protection** in this layer: ids are AAD-bound, callers
  must remember seen ids.
- Private-key storage/rotation belongs to the identity slice using
  KEY-STORAGE.md; this module generates keys but does not persist them.
- Dart (app) and Rust (core) ports must implement this exact format
  and pass cross-implementation vectors before any "E2EE" claim in
  the app. NOT TESTED yet: the Dart/Rust ports do not exist, there
  is no real-device run, and no iroh transport carries envelopes.
  (Flutter and Rust toolchains do exist in this workspace and the
  app suite passes 98/98; the gap is the ports, not the toolchains.)

## Evidence (2026-12-27, this environment)

- `node --test e2ee/tests/envelope.test.ts`: **8/8 pass** — Arabic
  roundtrip, serialize/parse, tampered ciphertext rejected, tampered
  AAD header rejected, wrong recipient rejected (incl. forged
  fingerprint), fresh ephemeral+nonce per seal, malformed input
  rejected, fingerprint format/stability.
- Standalone strict typecheck of `e2ee/src/envelope.ts`: PASS.
  Whole-tree `tsc --noEmit` was already failing before this slice
  (pre-existing TS5097 `.ts`-extension errors in relay/connectors);
  not introduced or fixed here.
- `tsconfig.json` include extended with `e2ee/src/**/*.ts`.

## Next slices (queued, in order)

1. ~~Sender authentication~~ DONE A46 2026-12-30 as envelope v2
   deniable MAC (below) instead of Ed25519: no new key type, no
   non-repudiation. Ed25519 remains an option if non-repudiable
   signatures are ever wanted (Nero decision).
2. Cross-implementation test vectors (fixed keys/nonce) + Dart port
   behind the app security feature; Rust port if core owns crypto.
3. Replay cache + message-id policy in the chat layer.
4. Ratcheting session evaluation (permissive licences only).
5. Carry envelopes over iroh ALPN `majlis/chat/0` once UDP-capable
   test environment exists.

## Envelope v2 — deniable sender authentication (A46, 2026-12-30)

Implemented in both `e2ee/src/envelope.ts` and the Dart port
`app/lib/features/chat/sealed_envelope.dart`; ChatController seals
v2 and opens only v2 from exactly the paired peer key.

- Plaintext wrapper `{from: senderPublicKeyB64, text}` sealed as in
  v1 but HKDF info/AAD versioned `majlis/e2ee/v2`; the relay never
  learns the sender key.
- `auth` field: HMAC-SHA256 over
  `majlis/e2ee/v2-auth\n<to>\n<id>\n<epk>\n<nonce>\n<ct>\n<senderFingerprint>`,
  key = HKDF-SHA256(ikm = X25519(senderStatic, recipientStatic),
  salt = ephemeralPub||senderPub||recipientPub,
  info = `majlis/e2ee/v2/sender-auth`). Salt order binds direction
  (reflection A->B does not verify as B->A).
- A third party knowing both public keys cannot forge as the sender.
  The recipient can compute the same MAC: deniable by design, no
  third-party-verifiable signature. Compromise of either static key
  breaks authentication for that pair (same static-key limit as v1
  confidentiality; ratcheting is still the later slice).
- v1 remains for interop and is UNAUTHENTICATED; the v2 open path
  rejects v1, stripped/tampered `auth`, transplanted tags, and any
  sender other than the expected paired peer.
- Evidence 2026-12-30: TS 12/12, Dart sender-auth 4/4 within app
  142/142, interop fixtures pinned both directions (TS-sealed opens
  in Dart, Dart-sealed opens in TS), strict tsc PASS. NOT TESTED:
  real devices, deployed relay, identity persistence/pairing UI.
