# ADR-0006: End-to-end encrypted private rooms, sealed envelope

- Status: accepted (governing)
- Decision date: 2026-12-23
- Record written: 2027-01-01 (sixth record under the
  `architecture_decision_records` rule in CONTRIBUTING.md; written
  retrospectively for an already-made decision, so the context below
  is reconstructed from project records — `docs/APP-VISION.md`,
  `README.md`, `tree/e2ee/README.md`, and
  `tree/e2ee/src/envelope.ts` — not from memory alone, and it does
  not claim a formal debate took place)
- Owner: Nero (DreamScape Studio)
- Scope: confidentiality and sender authentication of private-room
  message content in transit and at any relay: the sealed-envelope
  format and its open path (`tree/e2ee/src/envelope.ts`), the relay
  as a blind stored queue for opaque envelopes (ADR-0003), and the
  chat surface that seals/opens. Out of scope: encryption at rest
  on the user's own device, metadata (who talks to whom, timing,
  sizes), group key management beyond the current envelope, and
  mTLS participant certificates, which the vision lists beside
  this feature but which no code implements yet.
- Staleness trigger: re-check this record at the first real relay
  deployment, at any proposal to let a server or relay read message
  content, at group-room key management landing, at a forward-
  secrecy or replay-protection slice, or at any independent
  cryptographic review — whichever comes first.
- Supersedes: none. Superseded by: none.

## Context

The vision dated 2026-12-23 puts "End-to-end encrypted rooms /
mTLS participant certificates" inside the complete version, among
the 17 hard features that ship (ADR-0004), not among the deferred
21 (`docs/APP-VISION.md`). The relay decision (ADR-0003) already
assumes it: the optional relay on the user's own free account is a
blind stored queue for opaque envelopes, so the relay operator —
even when that is the user themselves on a third-party free tier —
never holds plaintext.

The code implements the envelope half of that shape.
`tree/e2ee/src/envelope.ts` is a dependency-free WebCrypto
reference implementation: ephemeral X25519 + HKDF-SHA256 +
AES-256-GCM. Envelope v2 adds deniable sender authentication —
HMAC keyed by static-static X25519 DH, sender key hidden inside
the ciphertext — and the v2 open path rejects v1, which is
unauthenticated, so there is no silent downgrade
(`tree/e2ee/README.md`; README: "chat on envelope v2 with deniable
sender authentication + durable replay journal/outbox").

The honest limits are recorded in the module itself and bind how
this decision may be described: no non-repudiable signature, no
forward secrecy against recipient-key compromise, no replay
protection in this layer, and no Dart/Rust port or real-device/
transport run yet. The module's own warning stands: do not claim
"verified sender" or app-level E2EE from this module alone. This
record governs the decision and its description; it does not
upgrade those limits.

## Alternatives considered

The alternatives below are the shapes assessed against those
constraints; the record does not claim each was formally debated.

1. **Server/relay-readable messages (TLS only)** — rejected: the
   relay runs on a third-party free tier (ADR-0003); transport
   encryption would leave plaintext with that operator, breaking
   the blind-queue shape the relay decision already assumes.
2. **Unauthenticated encryption only (envelope v1 as the final
   shape)** — rejected: anyone could seal a message claiming any
   sender; v1 remains in the tree as history and the v2 open path
   rejects it, so keeping it governing would reintroduce the
   downgrade the code already closes.
3. **Non-repudiable signatures on every message** — rejected for
   this layer: deniable authentication proves the sender to the
   recipient without creating transferable proof for third
   parties, which matches private rooms; a signature scheme is a
   separate owner decision if audit-grade attribution is ever
   needed, not a silent upgrade.
4. **Defer encryption until after launch** — rejected: E2EE rooms
   are inside the 256-feature complete version (ADR-0004), and
   retrofitting encryption under a shipped plaintext format would
   strand existing rooms and relay queues.
5. **E2EE private rooms via sealed envelope v2: content opaque to
   relay and server, deniable sender authentication, no v1
   downgrade, limits stated wherever the feature is described** —
   chosen.

## Decision

Private-room message content is end-to-end encrypted with the
sealed envelope (v2: deniable sender authentication, sender key
hidden in ciphertext, v1 rejected on open), so no relay or server
ever holds plaintext, and the recorded limits — no non-repudiable
signature, no forward secrecy against recipient-key compromise, no
replay protection in this layer — are stated wherever the feature
is described (owner: Nero, 2026-12-23).

## Consequences

Easier:

- The relay stays blind and therefore cheap and replaceable: it
  stores opaque envelopes on the user's own free account
  (ADR-0003) and a relay compromise leaks ciphertext, not rooms.
- Sender authentication exists without transferable proof, so a
  recipient can trust who sent a message while the sender keeps
  deniability toward outsiders.
- The no-downgrade rule is mechanical: the v2 open path rejects
  v1, so an attacker or a stale client cannot quietly strip
  authentication.

Harder:

- Key loss is data loss: with no server-held plaintext or keys,
  recovery, multi-device sync, and search must be designed around
  user-held keys, and support cannot "restore" a room.
- Group rooms need real key management (join/leave rotation)
  before the envelope alone can claim group E2EE; until then the
  claim is pairwise-envelope-shaped and must be described so.
- Every platform needs the envelope ported and interop-tested
  (Dart/Rust ports NOT TESTED today); a format bug is a
  confidentiality bug, so changes here carry review weight other
  features do not.

Watched (evidence that would reopen this record):

- First real relay deployment: does the deployed relay ever see
  plaintext, metadata beyond the recorded scope, or keys?
- Group key management landing: does leave-rotation actually
  exclude a removed member from new messages?
- Any independent cryptographic review finding, or a forward-
  secrecy/replay slice: the limits paragraph changes only by
  evidence, and this record is superseded or amended then.
- Any proposal for server-side search, moderation, or recovery
  that needs plaintext: that is a new owner decision superseding
  this record, never a quiet exception.

Whether this record discipline changes outcomes in practice is
NOT TESTED until the watch items above are revisited against it.
Real-device/transport behaviour, group-room key management, mTLS
participant certificates, and independent cryptographic review are
also NOT TESTED.
