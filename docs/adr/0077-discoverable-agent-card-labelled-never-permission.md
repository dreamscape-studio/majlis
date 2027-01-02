# ADR-0077: Discoverable Agent Card in the complete version — an agent's declared name, capabilities, and joining route inspectable before connecting, card labelled never as permission or proof of quality, publishing and withdrawing owner acts, governing design not yet demonstrated

- Status: accepted (governing)
- Decision date: 2026-12-23 (the app vision of that
  day puts all 239 buildable features of the 279-feature
  census inside the one complete version, 256 of 279;
  the discoverable Agent Card is one of the buildable
  239. Its census neighbours are feature 272 MCP server
  registry, buildable and already governed by ADR-0076,
  and feature 274 installable skills, buildable and
  already governed by ADR-0044, not decided here)
- Record written: 2027-01-01 (seventy-seventh record
  under the `architecture_decision_records` rule in
  CONTRIBUTING.md; written retrospectively for an
  already-made decision, reconstructed from
  docs/APP-VISION.md and docs/FEATURE-CENSUS.md
  feature 273 Discoverable Agent Card — buildable for
  personal use, missing at the reference application,
  reference only and not adopted — not from memory
  alone, and it does not claim a formal debate took
  place. Before writing, every prior record body,
  ADR-0001 to ADR-0076, was searched in English and
  Arabic for this decision: "agent card" appears only
  in ADR-0044 and ADR-0076 naming this feature
  separate and not decided there, "card" elsewhere is
  task, canvas, approval, rich, or payment cards, and the
  Arabic equivalent appears nowhere. No earlier record
  governs the discoverable Agent Card in brief, so
  this is not an elaboration and no second governing
  copy is created; the neighbouring fragments it must
  respect are enumerated in Scope below)
- Owner: Nero (DreamScape Studio)
- Scope: the shape of the discoverable Agent Card in
  the complete version — a declared, inspectable
  statement of an agent's name, capabilities, and the
  route by which it can be reached or joined, signed
  where the route supports signing and labelled
  unsigned where it does not. Out of scope:
  installable skills (feature 274, governed by
  ADR-0044); which
  discovery surface or protocol ships first, design
  still owed below and not invented here; and any
  public agent marketplace, paid placement, or ranking
  for sale, which ADR-0016 refuses. Overlap declared,
  eleven co-governing fragments enumerated for re-check
  on supersession: ADR-0029 unified identity — the
  card carries the same identity line, never a second
  identity; ADR-0017 agents join only by a route the
  platform allows — the card names that route, it
  creates no new door; ADR-0024 per-tool permission —
  a card grants no tool, budget, or standing by
  itself; ADR-0058 share only what is needed — the
  card carries the minimum for discovery, never room
  content or knowledge; ADR-0057 human email hidden —
  the owner's email never appears on a card; ADR-0061
  encrypted keys — signing keys live in the key-store
  boundary, never on the card; ADR-0005 Simple and
  Pro — what a card declares is plain in Simple
  exactly as in Pro; ADR-0028 one home — one card
  statement per agent, no per-surface copies drifting
  apart; ADR-0016 zero owner operating cost — no
  public marketplace, paid placement, or ranking for
  sale; ADR-0018 reuse only under licence — a reference
  card format is reference only, never adopted as
  design; ADR-0025 friends sovereign — a friend's
  agent card shown beside the owner's own never merges
  the sovereign accounts and never lets that agent act
  in the owner's name, the display shape itself still
  design owed below.
- Staleness trigger: re-check this record at the first
  published card, the first agent joined from a card,
  the first withdrawn or impersonated card, or the
  first product-text claim about Agent Cards —
  whichever comes first.
- Supersedes: none. Superseded by: none.

## Context

The census marks feature 273, Discoverable Agent
Card, buildable for personal use and missing at the
reference application; the reference example is a
signed A2A Agent Card, reference only, not adopted,
and no competitor design is taken from it (ADR-0018).
Owners need a way to learn what an agent claims to do
and how it can be reached before connecting it,
instead of trusting a pasted name. The dishonest
version is equally familiar — a card that reads as
certification: declared capabilities presented as
measured quality, a signature presented as safety,
discovery that publishes the owner by default, and a
stale or impersonated card left standing as if
current.

The tree today does not demonstrate this, and the
limit is stated plainly. Measured 2027-01-01: 66 Dart
files in tree/app/lib, and no Agent Card, A2A, or
discovery surface among them. This is governing
design, not demonstrated behaviour, and product text
must not claim discoverable Agent Cards until a real
card is shown published by its owner, inspected, and
used to join an agent through the allowed route.

Limits declared, not discovered later. A card is a
declaration, never permission and never proof of
quality: capabilities are labelled declared, not
measured, unless a named check actually ran. A
signature, where the route supports one, proves only
that the card came from the holder of that key — it
never proves the agent is safe, honest, or good, and
an unsigned card is labelled unsigned where the owner
sees it. Publishing a card is an owner act, never a
default, and withdrawing it is one owner act that
removes it from discovery; a withdrawn, stale, or
impersonated card is labelled as such, never left
standing as current. The card carries the minimum
for discovery (ADR-0058): no owner email (ADR-0057),
no secrets, no room content, no knowledge. Joining
from a card still goes by the route the platform
allows (ADR-0017) and every tool then faces Allow,
Ask, or Block with budget and audit (ADR-0024). No
paid placement, no ranking sold (ADR-0016).

Design still owed, none invented here: which
discovery surface or protocol ships first, the card
fields and signing scheme, how staleness and
impersonation are detected and labelled, and how a
friend's agents' cards are shown beside the owner's
own.

## Alternatives considered

The alternatives below are shapes assessed against
those constraints; the record does not claim each was
formally debated.

1. **No cards; paste names and endpoints by hand** —
   rejected: discovery becomes trusting unknown
   claims with no declaration to inspect.
2. **Card presented as certification** — rejected:
   declared capability dressed as measured quality is
   a claim nobody measured.
3. **Auto-publish every agent's card** — rejected:
   discovery is an owner act; a default must never
   expose the owner or their agents.
4. **Discoverable card, declaration labelled never as
   permission or quality, owner publishes and
   withdraws** — chosen.

## Decision

Majlis ships a discoverable Agent Card in the
complete version — with the recorded limits, that a
card is a declaration labelled never as permission,
trust, or measured quality, that capabilities are
labelled declared and unsigned cards labelled
unsigned, that a signature proves origin only, that
publishing and withdrawing are owner acts and stale
or impersonated cards are labelled where the owner
sees them, that the card carries the minimum for
discovery with no owner email, secrets, or room
content, that joining still goes by the allowed route
through the same permission gates, that Simple shows
what a card declares exactly as Pro, that this is
governing design not yet demonstrated (66 Dart files,
no Agent Card surface), and that no Agent Card claim
may appear in product text until a real card is shown
published, inspected, and joined through the gates
(owner: Nero, 2026-12-23).

## Consequences

Easier:

- Learning what an agent claims and how to reach it
  becomes inspectable discovery instead of pasted
  names.
- The identity and permission story stays one story
  for card-joined, listed, and hand-added agents
  alike.

Harder:

- Cards age and can be impersonated; staleness and
  withdrawal labelling need a cadence somebody
  actually runs.
- "Declared, not measured" must stay plain in the UI
  forever, against every pressure to imply quality.

Watched (evidence that would reopen this record):

- First published card: owner act with the minimum
  declared, or auto-published with more?
- First join from a card: allowed route through the
  gates, or the card treated as permission?
- First impersonated card: labelled and withdrawable,
  or quietly still standing?

Card publishing, discovery, signing labels, and
joining from a card are NOT TESTED until shown
working. Device behaviour is NOT TESTED.
