# ADR-0029: One unified owner identity inside Majlis — outside it, an explicit identity line in the first message to every agent

- Status: accepted (governing)
- Decision date: 2026-12-23 (the app vision of that day
  lists a unified owner identity across platforms among
  the product's defining features, states one identity
  for the account owner however the display name differs
  on each agent's platform, and declares the limit in the
  same document: forcing a unified identity inside a
  closed platform that shows a different name is one of
  the two features declared impossible from our side and
  compensated — the identity is unified inside our app,
  and the compensation is an explicit identity line in
  the first message to every agent with written
  delegation limits from that first message. The project
  plan of the same day repeats it: a unified owner
  identity inside the app and an explicit identity line
  in the first message to every agent, and closed
  platforms carry two declared impossibles, instant wake
  and unified identity inside them, compensated, with no
  promise beyond that)
- Record written: 2027-01-01 (twenty-ninth record under
  the `architecture_decision_records` rule in
  CONTRIBUTING.md; written retrospectively for an
  already-made decision, so the context below is
  reconstructed from project records —
  docs/APP-VISION.md, docs/PROJECT-PLAN.md, and
  docs/FEATURE-CENSUS.md — not from memory alone, and it
  does not claim a formal debate took place)
- Owner: Nero (DreamScape Studio)
- Scope: who the account owner is, as one identity,
  everywhere Majlis governs — inside the app the owner
  is one identity however the display name differs on
  each agent's platform, so decisions, approvals, and
  delegation limits attach to that one identity and not
  to a per-platform name; and at the boundary, where an
  agent lives on a platform Majlis does not govern, the
  first message to that agent carries an explicit
  identity line naming the owner and the written
  delegation limits, so the agent knows whose team it
  joined and whose decisions bind it. Out of scope: the
  local account itself and self-connection of agents
  (ADR-0008), written delegation, leader coordination,
  and owner-only decisions (ADR-0014), the route by
  which an agent may join (ADR-0017), friends and
  sovereign accounts at a meeting point (ADR-0025), and
  cryptographic identity — device keys, sealed
  envelopes, and participant certificates (ADR-0006).
  Overlap declared: ADR-0008 already makes the account
  local and self-made, which is where the one identity
  lives; ADR-0014 already writes delegation limits from
  the first message and reserves decisions to the owner,
  which is what the identity line carries; ADR-0017
  already governs joining only by a route the platform
  allows, which is why identity outside is declared in
  a message and never forced on the platform; and
  ADR-0025 already keeps each friend's account sovereign
  with agents never acting in another account's name,
  which is this rule at the meeting point. Those four
  are co-governing fragments, enumerated here so that
  superseding any of them re-checks this record too, and
  superseding this record re-checks all four. This
  record is the governing home for unified owner
  identity itself — one identity inside, declared
  identity outside, and the impossible limit stated
  wherever the feature is described — and nothing in
  the fragments contradicts it.
- Staleness trigger: re-check this record at the first
  agent that treats a per-platform display name as a
  different owner, at the first approval or decision
  recorded against a platform name instead of the one
  owner identity, at the first agent joined without an
  explicit identity line in its first message, at the
  first closed platform that offers a supported way to
  present the unified identity, or at the first claim
  in product text that the identity is unified inside a
  closed platform — whichever comes first.
- Supersedes: none. Superseded by: none.

## Context

The vision defines the product by it. Its product
definition lists a unified owner identity across
platforms beside the numbered task card, the
busy-on-task status, and evidence delivery. Its
identity-and-delegation section states the rule plainly:
one identity for the account owner however the display
name differs on each agent's platform, delegation
limits written from the first message to every new
agent, decisions and approvals and accounts and
publishing and spending for the owner alone, and the
owner enters each agent's chat once only, for
connection, then never returns. The feature census
carries unified owner identity across platforms as a
named feature.

The same vision declares the limit, and the declaration
is part of the decision, not an apology after it. Of
the 279 census features, two are declared impossible
from our side and compensated. One is instant wake
inside a closed platform. The other is this one:
forcing a unified identity inside a closed platform
that shows a different name. The identity is unified
inside our app; the compensation is an explicit
identity line in the first message to every agent, with
written delegation limits from that first message. The
project plan repeats both halves and adds the honesty
rule: inside closed platforms, instant wake and unified
identity are impossible from our side, declared and
compensated, and no promise beyond that.

The reason is the team shape. An owner with agents on
several platforms is one person, but each platform
shows its own name, and an agent that cannot tell the
names are one owner will treat instructions, approvals,
and limits as coming from different people — the exact
conflict the written delegation exists to prevent.
Inside Majlis the fix is ours to make: one identity,
and every decision attaches to it. Outside Majlis the
display name is the platform's, not ours, and forcing
it would mean routes the platform does not allow
(ADR-0017). So the boundary carries a declaration
instead of a force: the first message says who the
owner is and what the limits are, once, in writing,
before any task.

The limits are declared, not discovered later. Unified
inside does not mean unified everywhere: a closed
platform may keep showing its own name forever, and
product text must never claim otherwise. The identity
line is a declaration an agent reads, not a proof it
can verify — cryptographic identity is ADR-0006's
ground, and this record claims no authentication. And
as of this record the shipped tree embodies the rule
only in part: searching `tree/app/lib` finds a device
identity key in the secure key store, which is key
material, not the owner identity, and no owner-identity
record, first-message identity line, or check that an
agent was joined with one — so the rule below is
governing design with a declared compensation, not
demonstrated behaviour.

## Alternatives considered

The alternatives below are the shapes assessed against
those constraints; the record does not claim each was
formally debated.

1. **Let each platform name stand as its own owner** —
   rejected: approvals, limits, and decisions fragment
   across names, an agent can play one name against
   another, and the conflict-free delegation the vision
   defines is lost at the first platform boundary.
2. **Force the unified identity inside closed
   platforms** — rejected: the display name inside a
   closed platform is the platform's to govern, forcing
   it needs routes the platform does not allow
   (ADR-0017), and the vision declares it impossible
   from our side rather than promising it.
3. **Unify inside, and say nothing outside** —
   rejected: an agent joined without an identity line
   does not know whose team it joined or whose decisions
   bind it, and the owner would have to return to each
   agent's chat to explain — the return the vision
   forbids after the one connection visit.
4. **A central identity service every platform checks**
   — rejected: a hosted service contradicts the
   local-first core and zero owner operating cost
   (ADR-0019 and ADR-0016), and closed platforms would
   not consult it anyway, so it pays the cost without
   crossing the boundary that matters.
5. **One unified owner identity inside Majlis, an
   explicit identity line with written delegation
   limits in the first message to every agent outside
   it, and the closed-platform limit declared wherever
   the feature is described** — chosen.

## Decision

The account owner is one unified identity inside
Majlis however the display name differs on each
agent's platform, every decision, approval, and
delegation limit attaches to that one identity, and
the first message to every agent carries an explicit
identity line naming the owner with the written
delegation limits — with the recorded limits, that
forcing the unified identity inside a closed platform
that shows a different name is declared impossible
from our side and compensated by that identity line,
never claimed in product text, that the identity line
is a declaration an agent reads and not a cryptographic
proof, which remains ADR-0006's ground, that the local
account, written delegation and owner-only decisions,
the allowed joining route, and sovereign accounts at
the meeting point remain governed by ADR-0008,
ADR-0014, ADR-0017, and ADR-0025 as co-governing
fragments re-checked whenever any of them or this
record is superseded, and that the shipped tree today
carries a device identity key but no owner-identity
record or first-message identity line, so this
behaviour is governing design and not demonstrated
behaviour, stated wherever identity completeness is
described
(owner: Nero, 2026-12-23).

## Consequences

Easier:

- An agent knows from its first message whose team it
  joined and whose decisions bind it, whatever name
  its platform shows the owner.
- Approvals and limits attach to one identity, so a
  decision made once governs on every platform without
  being re-argued per name.
- The owner enters each agent's chat once, for
  connection, and the identity line does the explaining
  that return visits would otherwise do.

Harder:

- The first message to every agent becomes a governed
  artefact: it must carry the identity line and the
  limits, and joining without it is a defect, not a
  shortcut.
- Product text must keep the limit attached to the
  feature — unified inside, declared outside — wherever
  the feature is named, including store and help text.
- A declaration can be ignored or misread by an agent
  in a way a forced identity could not, so review must
  catch an agent treating a platform name as a second
  owner.

Watched (evidence that would reopen this record):

- First agent treating a platform name as a different
  owner: corrected by the identity line, or did the
  declaration fail?
- First approval recorded against a platform name:
  re-attached to the one identity, or left fragmented?
- First agent joined without an identity line: joined
  again properly, or the gap accepted silently?
- First closed platform offering a supported unified
  identity: adopted through ADR-0017's route, or this
  record superseded?
- First product text claiming unified identity inside
  a closed platform: corrected to the declared limit,
  or shipped as an overclaim?

Whether one identity inside plus a declared identity
line outside keeps a multi-platform team conflict-free
in practice, and whether agents honour the declaration
without returning the owner to their chats, is
NOT TESTED until an owner-identity record and a
first-message identity line exist in the tree and a
real agent is joined through them. Device behaviour is
NOT TESTED.

## Correction note (2027-01-01)

The original text above is retained unchanged; this
note corrects its factual tree claim only, and the
decision itself is unchanged. The phrases above saying
the tree finds "a device identity key in the secure
key store" and "carries a device identity key"
overclaim what the tree demonstrates. Measured
2027-01-01 across the 66 Dart files in `tree/app/lib`:
a `DeviceIdentity` type with key generation exists in
`features/chat/sealed_envelope.dart`, and the loopback
controller generates an ephemeral identity when none
is supplied, but no code writes or reads a device
identity private key to or from the secure key store —
the store's comments name such a key only as an
example secret, and the only demonstrated store
payload is the activity document under `activity.v1`
(see ADR-0061). The correct reading is: device
identity key material can be generated in memory;
persistence in the secure key store is NOT
demonstrated. This strengthens, and does not weaken,
the record's conclusion that unified owner identity
is governing design, not demonstrated behaviour.
