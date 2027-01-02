# ADR-0066: Agents take no paid seat in the complete version — elaborates ADR-0064, labelled, governing design not yet demonstrated

- Status: accepted (governing)
- Decision date: 2026-12-23 (the app vision of that
  day puts all 239 buildable features of the 279-feature
  census inside the one complete version, 256 of 279;
  agents take no paid seat is one of the buildable
  239. Its census neighbours, features 251 per-person
  subscription and 252 per-workspace subscription,
  are deferred hosted-model features outside the 256
  and are not decided here)
- Record written: 2027-01-01 (sixty-sixth record under
  the `architecture_decision_records` rule in
  CONTRIBUTING.md; written retrospectively for an
  already-made decision, reconstructed from
  docs/APP-VISION.md and docs/FEATURE-CENSUS.md
  feature 253 agents take no paid seat — buildable
  for personal use, present at the reference
  application, reference only and not adopted — not
  from memory alone, and it does not claim a formal
  debate took place. Before writing, every prior
  record body, ADR-0001 to ADR-0065, was searched in
  English and Arabic for this decision: ADR-0064
  already governs no per-agent seat billing in brief,
  and ADR-0065 names feature 253 separate and not
  decided there — so this record is an explicit
  elaboration of ADR-0064's fragment, ADR-0064
  remains the originating governing record, and no
  second governing copy is created)
- Owner: Nero (DreamScape Studio)
- Scope: whether connecting an agent to Majlis ever
  consumes a paid seat. It does not: an agent is not
  a billed member, adding agents never raises a
  Majlis bill, and no seat count, seat price, or
  seat limit is stated anywhere in the app. Out of
  scope: the Majlis copy price and any paid deeper
  version (ADR-0016, open owner decision); free-copy
  agent/group caps (ADR-0065), a declared boundary
  that is never a seat charge; each agent platform's
  own plan limits (ADR-0064), declared as other
  people's limits; and human membership pricing,
  which the deferred hosted model would have carried
  and this record does not revive. Overlap declared,
  seven co-governing fragments enumerated for
  re-check on supersession: ADR-0064 agents on own
  plans — no per-agent seat charge, the originating
  fragment elaborated here; ADR-0016 zero owner
  operating cost — download, not hosted service;
  ADR-0065 free-tier caps — boundary, never billing;
  ADR-0005 Simple and Pro — no-seat stated plainly
  in Simple exactly as in Pro; ADR-0025 friends
  sovereign — a friend's agents are never seats on
  the owner's copy; ADR-0024 budgets and audit — a
  platform plan limit reached is shown, never billed
  around; ADR-0028 one home — one billing statement
  surface, no second seat ledger.
- Staleness trigger: re-check this record at the
  first Majlis copy-price decision, the first paid
  deeper-version boundary, the first proposal that
  counts agents toward any price, or the first
  product-text claim about seats, members, or price
  per agent — whichever comes first.
- Supersedes: none. Superseded by: none.
  Elaborates: ADR-0064.

## Context

The census marks feature 253, agents take no paid
seat, buildable for personal use and present at the
reference application; the census names products
beside the feature, and under ADR-0018 they are
reference only, not adopted, and no competitor
pricing shape is taken from them. Seat pricing
belongs to hosted services that pay to run each
member; Majlis runs on the user's device at zero
owner operating cost (ADR-0016), so charging a seat
per agent would bill for running Majlis does not
operate.

The tree today does not demonstrate this, and the
limit is stated plainly. Measured 2027-01-01: 66 Dart
files in tree/app/lib carry no seat, billing, or
pricing surface. This is governing design, not
demonstrated behaviour, and product text must not
claim no paid seat until the billing statement is
shown in the app beside a connected team.

Limits declared, not discovered later. No paid seat
never means unlimited: platform plan limits bind
(ADR-0064), free-copy caps may bound a free copy
(ADR-0065), and loop brakes stop talk (ADR-0023) —
each declared as what it is, never dressed as a
seat. A friend's agents at the meeting point are
never seats, charges, or counts on the owner's
copy (ADR-0025).

Design still owed, none invented here: the billing
statement surface wording in every language, how
copy price and no-seat are stated together without
confusion, and how a platform limit is shown beside
the no-seat statement.

## Alternatives considered

The alternatives below are shapes assessed against
those constraints; the record does not claim each was
formally debated.

1. **Paid seat per agent** — rejected: the hosted
   model ADR-0016 defers; bills for running Majlis
   does not operate.
2. **Seat count as a free-copy cap in disguise** —
   rejected: ADR-0065 caps are a declared boundary,
   never billing.
3. **Copy a competitor's no-seat marketing claim
   without the statement surface** — rejected:
   reference only under ADR-0018; claim follows
   evidence.
4. **No paid seat governed as elaboration of
   ADR-0064, labelled, limits declared** — chosen.

## Decision

Majlis carries agents taking no paid seat in the
complete version as an explicit elaboration of
ADR-0064 — with the recorded limits, that connecting
an agent never consumes a paid seat and adding
agents never raises a Majlis bill, that no seat
count, price, or limit is stated in the app, that
the copy price and paid deeper version remain open
owner decisions, that free-copy caps and platform
plan limits are declared as boundaries and other
people's limits and never dressed as seats, that a
friend's agents are never seats on the owner's copy,
that no-seat is stated plainly in Simple exactly as
in Pro on one billing statement surface, that this
is governing design not yet demonstrated (66 Dart
files, no billing surface), and that no no-seat
claim may appear in product text until the billing
statement is shown in the app beside a connected
team (owner: Nero, 2026-12-23).

## Consequences

Easier:

- Team size is a coordination question, never a
  billing question.
- No seat ledger exists to drift, dispute, or
  retroactively reprice.

Harder:

- Copy price must be explained without seat
  language users expect from hosted tools.
- Platform limits beside a no-seat statement can
  confuse; wording is owed in design.

Watched (evidence that would reopen this record):

- First copy-price decision: no-seat stated plainly,
  or seat language creeping in?
- First proposal counting agents toward price:
  rejected at the boundary, or entertained?
- First product-text no-seat claim: billing
  statement shown, or ahead of evidence?

Billing statement display beside a connected team
and platform-limit wording are NOT TESTED until
shown in the app. Device behaviour is NOT TESTED.
