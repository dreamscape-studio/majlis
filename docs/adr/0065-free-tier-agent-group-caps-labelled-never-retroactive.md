# ADR-0065: Free-tier agent and group caps in the complete version — numbers an open owner decision, labelled, never retroactive, governing design not yet demonstrated

- Status: accepted (governing)
- Decision date: 2026-12-23 (the app vision of that
  day puts all 239 buildable features of the 279-feature
  census inside the one complete version, 256 of 279;
  free-tier agent/group caps is one of the buildable
  239. Its census neighbours, feature 249 agents on
  own plans (ADR-0064) and feature 253 agents take no
  paid seat, are separate and are not decided here)
- Record written: 2027-01-01 (sixty-fifth record under
  the `architecture_decision_records` rule in
  CONTRIBUTING.md; written retrospectively for an
  already-made decision, reconstructed from
  docs/APP-VISION.md and docs/FEATURE-CENSUS.md
  feature 250 free-tier agent/group caps — buildable
  for personal use, partial at the reference
  application, reference only and not adopted — not
  from memory alone, and it does not claim a formal
  debate took place. Before writing, every prior
  record body, ADR-0001 to ADR-0064, was searched in
  English and Arabic for this decision: "free tier"
  appears as relay-provider capacity in ADR-0003,
  ADR-0006, and ADR-0016, "caps" as agent-loop and
  reply caps in ADR-0023 and its neighbours, and
  feature 250 itself only in ADR-0064 naming it
  separate and not decided there — no earlier record
  governs free-tier agent/group caps in brief, so
  this is not an elaboration and creates no second
  governing copy)
- Owner: Nero (DreamScape Studio)
- Scope: whether and how a free copy of Majlis may
  cap how many agents and groups it carries. The
  vision sets the frame and invents no number: agent
  count is determined by the user, not the platform,
  the practical limit being coordination and review;
  income comes from selling the copy or a paid deeper
  version; and the copy price itself remains an open
  owner decision (ADR-0016, ADR-0064). So this record
  governs the shape, not the numbers: if a free copy
  exists, its agent and group caps are an explicit
  owner decision, stated plainly before the user
  connects an agent or creates a group, counted
  honestly, and never shrunk retroactively under a
  team already connected. Out of scope: the cap
  numbers themselves and whether a free copy exists
  at all — both open owner decisions, no number
  invented here and no competitor number copied;
  platform plan limits (ADR-0064) and relay free-tier
  capacity (ADR-0003), which are other people's limits
  declared as such, never Majlis caps; agent-loop and
  reply caps (ADR-0023), which stop talk, not team
  size; and feature 253 paid seats, not decided here.
  Overlap declared, eight co-governing fragments
  enumerated for re-check on supersession: ADR-0016
  zero owner operating cost — income from the copy or
  a paid deeper version, price open; ADR-0064 agents
  on own plans — no per-agent billing, copy price
  separate; ADR-0005 Simple and Pro — caps read
  plainly in Simple exactly as in Pro, and Simple
  never hides safety, approval, or failure behind a
  cap; ADR-0023 loop brakes — talk caps distinct from
  team-size caps; ADR-0024 budgets and audit — a cap
  reached is shown and audited, never a silent
  refusal; ADR-0017 allowed routes — platform limits
  declared, never dressed as Majlis caps; ADR-0025
  friends sovereign — a friend's agents count on the
  friend's copy, never against the owner's cap;
  ADR-0028 one home — one caps surface stating the
  limit, the count, and what happens at the limit.
- Staleness trigger: re-check this record at the first
  copy-price or free-copy decision, the first cap
  number proposed, the first paid deeper-version
  boundary drawn, the first product-text claim about
  "free", agents, or groups, or the first user whose
  connected team would exceed a proposed cap —
  whichever comes first.
- Supersedes: none. Superseded by: none.

## Context

The census marks feature 250, free-tier agent/group
caps, buildable for personal use and partial at the
reference application; the census names products and
their cap numbers beside the feature, and under
ADR-0018 they are reference only, not adopted, and no
competitor cap number is taken from them. A cap copied
from a hosted competitor would answer a question
Majlis has not asked: a hosted service caps free teams
because it pays to run them, while Majlis runs on the
user's device at zero owner operating cost
(ADR-0016), so a Majlis cap, if one exists, is a
copy-boundary decision, not a cost-recovery necessity,
and must be owned as such.

The vision's own words bound the shape. Agent count
is determined by the user, not the platform, with
coordination and review as the practical limit — so
any free-copy cap is a declared product boundary, never
presented as a technical limit Majlis cannot pass.
Income from the copy or a paid deeper version leaves
room for a free copy with caps, a free copy without
caps, or no free copy; which one, and what numbers,
are the owner's open decisions, and this record
promises none of them.

The tree today does not demonstrate this, and the
limit is stated plainly. Measured 2027-01-01: 66 Dart
files in tree/app/lib carry no free-tier, cap, or
agent/group counting surface. This is governing
design, not demonstrated behaviour, and product text
must not claim a free tier or any cap until the caps
surface is shown in the app counting a real team
against a decided limit.

Limits declared, not discovered later. A cap never
removes, disconnects, or silences an agent or group
already connected when it is reached or lowered;
what happens at the limit — refuse new connections
with the reason shown, or another owner-decided
behaviour — is declared before the user builds a team
on the free copy, never discovered at the moment of
refusal. Safety, approval, failure, help, and
accessibility are never capped (ADR-0005): a free
copy at its agent cap still shows every approval and
failure plainly. Counting is honest: who counts —
connected agents, invited agents, archived groups,
a friend's agents at the meeting point — is defined
on the caps surface, and a count the app cannot
verify is labelled not verified, never rounded in
Majlis's favour.

Design still owed, none invented here: whether a free
copy exists, the cap numbers if it does, the counting
definitions, at-limit behaviour, upgrade path wording
in every language, and how caps are stated beside
platform plan limits without confusing the two.

## Alternatives considered

The alternatives below are shapes assessed against
those constraints; the record does not claim each was
formally debated.

1. **Copy a competitor's cap numbers** — rejected:
   reference only under ADR-0018, and a hosted
   service's cost-recovery cap is not Majlis's
   boundary.
2. **Invent cap numbers in this record** — rejected:
   copy price and free-copy shape are open owner
   decisions; a record must not settle them by
   writing numbers down.
3. **Cap silently, refuse at the limit without prior
   statement** — rejected: the user builds a team
   trusting the boundary they were shown.
4. **Shrink caps retroactively under connected
   teams** — rejected: a team already connected is
   never disconnected by a boundary change.
5. **Cap shape governed, numbers an open owner
   decision, labelled before connection, never
   retroactive** — chosen.

## Decision

Majlis carries free-tier agent and group caps in the
complete version as a governed shape with labelled
limits — with the recorded limits, that whether a
free copy exists and what its agent and group cap
numbers are remain open owner decisions and no number
is invented or copied from a competitor here, that
any cap is stated plainly in Simple exactly as in Pro
before the user connects an agent or creates a group,
with the count and counting definitions shown on one
caps surface, that reaching or lowering a cap never
removes, disconnects, or silences an already-connected
agent or group and at-limit behaviour is declared in
advance, never discovered at refusal, that safety,
approval, failure, help, and accessibility are never
capped, that platform plan limits and relay capacity
are declared as other people's limits and never
dressed as Majlis caps, that a friend's agents count
on the friend's copy and never against the owner's
cap, that this is governing design not yet
demonstrated (66 Dart files, no caps surface), and
that no free-tier or cap claim may appear in product
text until the caps surface is shown in the app
counting a real team against a decided limit
(owner: Nero, 2026-12-23).

## Consequences

Easier:

- The free-copy boundary, when decided, is one plain
  statement the user sees before building a team.
- No hosted cost-recovery logic leaks into a download
  that costs the owner nothing to run.
- Connected teams are safe from boundary changes;
  trust in the free copy survives its own pricing.

Harder:

- Until the owner decides, every "free" question
  stays open and must be answered as open.
- Counting definitions have edge cases — invited,
  archived, meeting-point agents — owed in design.
- Users may read a competitor's caps into Majlis;
  the boundary must be stated without confusion.

Watched (evidence that would reopen this record):

- First free-copy decision: caps stated before
  connection, or discovered at refusal?
- First cap number proposed: owner-decided for
  Majlis's boundary, or copied from a competitor?
- First team at the limit: declared behaviour, or
  silent refusal?
- First "free" claim in product text: caps surface
  and real-team count behind it, or ahead?

Caps surface display, honest counting, at-limit
behaviour, and a real team counted against a decided
limit are NOT TESTED until shown in the app. Device
behaviour is NOT TESTED.
