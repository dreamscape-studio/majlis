# ADR-0003: Optional free relay on the user's own account, app complete without it

- Status: accepted (governing)
- Decision date: 2026-12-23
- Record written: 2027-01-01 (third record under the
  `architecture_decision_records` rule in CONTRIBUTING.md; written
  retrospectively for an already-made decision, so the context below
  is reconstructed from project records — `docs/APP-VISION.md`,
  `docs/PROJECT-PLAN.md`, `docs/FREE-RELAY-CAPACITY.md`, and
  `tree/relay/README.md` — not from memory alone)
- Owner: Nero (DreamScape Studio)
- Scope: `tree/relay/` (the Workers-compatible handler, stored
  queue, token scopes), `docs/FREE-RELAY-CAPACITY.md` (the measured
  free-tier capacity), and every surface that offers relay setup or
  depends on relay delivery (app-closed work, friend meeting point,
  cross-device sync, referral counting). Local-first core behaviour
  without a relay is out of scope except for the guarantee below
  that it stays complete.
- Staleness trigger: re-check this record at the first real relay
  deployment on a user's free account, the first change in the
  chosen provider's free limits or commercial terms, or any
  proposal for a studio-hosted relay — whichever comes first.
- Supersedes: none. Superseded by: none.
- Elaborated by: ADR-0071 (cross-device read state sync).

## Context

Majlis is one complete downloadable version: self-service local
accounts, self-connected agents, data at the user, no studio-hosted
service and no operating cost on the studio (owner decisions
2026-12-23). Two needs still require a meeting point that is awake
when the app is closed: agents continuing work and delivering
stored messages on open, and friends (with their agents) reaching
each other. A relay that the studio hosts would reintroduce exactly
the operating cost, account burden, and data custody the download
model removed. Free-tier capacity was measured against official
limits on 2026-12-23 (`docs/FREE-RELAY-CAPACITY.md`): one free
service carries roughly 250 small, 66 medium, or 10 heavy users,
and the safest zero-cost shape with no card and no surprise billing
was Cloudflare Workers + D1 (100,000 requests/day, overage errors
rather than bills). The relay code that exists today is a
Workers-compatible handler with a stored queue for opaque
end-to-end-encrypted envelopes; it holds no account, secret, or
provider binding, and no real deployment has been tested.

## Alternatives considered

The alternatives below are the relay shapes assessed against those
constraints; the record does not claim each was formally debated.

1. **Studio-hosted relay for all users** — rejected: it makes the
   studio pay to run everyone's meeting point, custody their
   traffic metadata, and operate accounts — the hosted-service
   model the owner deferred on 2026-12-23. It returns only by a
   new owner decision, which would supersede this record.
2. **No relay at all, local only** — rejected: app-closed delivery
   and friend meeting points have no awake endpoint; scheduled
   checks alone cannot receive a friend's message while every
   device is closed. The product promise includes agents working
   with the app closed.
3. **Relay required for the app to work** — rejected: it breaks
   the local-first guarantee, makes a third-party free tier a
   single point of failure for the whole product, and forces an
   account on users who never need a meeting point.
4. **A realtime messaging SaaS as the relay** (for example the
   measured Ably/PubNub/Pusher free tiers) — rejected as the
   default shape: connection/MAU caps punish one-connection-per-
   agent designs, offline retention is shorter or absent, and the
   queue semantics (ack, expiry, dedupe, caps) would live in a
   vendor's model instead of Majlis code. They remain possible
   wake-up layers, not the mailbox.
5. **Optional relay the user enables on their own free account,
   guided step by step, with Cloudflare Workers + D1 as the
   measured default shape; the app is complete without it** —
   chosen.

## Decision

The relay is optional and user-owned: Majlis ships a blind stored
queue for opaque end-to-end-encrypted envelopes that the user
enables on their own free account (default shape Cloudflare
Workers + D1), large files stay outside it, and the app remains
fully functional with no relay configured (owner: Nero,
2026-12-23).

## Consequences

Easier:

- Studio operating cost stays zero in the download model; each
  user's relay capacity and limits are theirs, and one user's
  overage cannot take down another's.
- The relay is blind by construction: it stores opaque envelopes
  until poll and ack, never inspects payloads, and scoped tokens
  (enqueue / poll / ack / admin) rotate independently.
- The handler shape is provider-portable (standard
  `fetch(request, env, ctx)`), so the default provider can change
  without rewriting queue semantics.

Harder:

- Guided setup on the user's own account is a real product
  surface: every step must be explained inside the app, in 14
  locales, for users who have never deployed anything.
- Free limits are a hard ceiling, not a suggestion: polling
  cadence, batching, one aggregated connection per user, and
  retention must be designed against the measured request budget,
  and overage means errors until reset, not graceful billing.
- Provider terms change: free tiers shrink, commercial-use rules
  differ per provider, and the capacity numbers expire. The
  capacity document must be re-measured before any launch that
  is sold, and terms checked, not just pricing pages.
- Features that need the meeting point (friend delivery,
  referral counting, cross-device sync) degrade to local-only
  behaviour without a relay; that degradation must be stated
  honestly in the UI, never faked.
- Durability on a real provider is unproven: the default export's
  queue is in-memory per isolate until a deployment injects a
  real durable adapter, so "stored until ack" is a tested local
  contract, not yet a deployed guarantee.

Watched (evidence that would reopen this record):

- First real deployment on a user's free account: does guided
  setup succeed end to end, and do measured requests/day match
  the capacity model?
- Provider free-limit or terms change: does the default shape
  still carry the modelled users with no card and no billing
  cliff?
- Any proposal for a studio-hosted relay or paid tier: that is a
  new owner decision and supersedes this record rather than
  quietly growing beside it.
- Sealed-envelope authentication must sit before any production
  polling loop consumes relay payloads; wiring ingest to a real
  relay without it would break the blind-relay trust claim.

Whether this record discipline changes outcomes in practice is
NOT TESTED until the watch items above are revisited against it.
Real relay deployment, provider durability, and free-tier
behaviour under load are also NOT TESTED.
