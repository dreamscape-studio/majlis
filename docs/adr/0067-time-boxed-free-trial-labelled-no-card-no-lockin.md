# ADR-0067: Time-boxed free trial in the complete version — duration an open owner decision, labelled, no card, no lock-in, governing design not yet demonstrated

- Status: accepted (governing)
- Decision date: 2026-12-23 (the app vision of that
  day puts all 239 buildable features of the 279-feature
  census inside the one complete version, 256 of 279;
  a time-boxed free trial is one of the buildable 239.
  Its census neighbours, features 254 prepaid usage
  credits and 255 per agent-hour billing, are hard
  hosted-model features deferred outside the 256 and
  are not decided here)
- Record written: 2027-01-01 (sixty-seventh record
  under the `architecture_decision_records` rule in
  CONTRIBUTING.md; written retrospectively for an
  already-made decision, reconstructed from
  docs/APP-VISION.md and docs/FEATURE-CENSUS.md
  feature 256 time-boxed free trial — buildable for
  personal use, missing at the reference application,
  reference only and not adopted — not from memory
  alone, and it does not claim a formal debate took
  place. Before writing, every prior record body,
  ADR-0001 to ADR-0066, was searched in English and
  Arabic for this decision: "trial" appears only in
  ADR-0018 for trialled components refused under zero
  spend, never for a user trial, and Arabic equivalents
  have zero hits — so no earlier record governs it in
  brief, this is not an elaboration, and no second
  governing copy is created)
- Owner: Nero (DreamScape Studio)
- Scope: whether a user may try Majlis, or a paid
  deeper version if one is ever decided, for a bounded
  time before paying. It may, under the limits below.
  Out of scope: the Majlis copy price, whether a paid
  deeper version exists, and the trial duration — all
  open owner decisions, none invented or copied from
  a competitor here; free-copy agent/group caps
  (ADR-0065), a separate boundary; and each agent
  platform's own plan (ADR-0064), never Majlis's to
  trial. Overlap declared, seven co-governing
  fragments enumerated for re-check on supersession:
  ADR-0016 zero owner operating cost — download, not
  hosted service, price open; ADR-0065 free-tier caps
  — boundary labelled, never retroactive; ADR-0066
  agents take no paid seat — a trial never becomes a
  seat count; ADR-0005 Simple and Pro — trial state
  and remaining time stated plainly in Simple exactly
  as in Pro, safety and approvals never trial-gated;
  ADR-0019 local-first — expiry never deletes, locks,
  or holds the user's own data; ADR-0024 budgets and
  audit — trial start and expiry are audited acts;
  ADR-0028 one home — one trial statement surface.
- Staleness trigger: re-check this record at the
  first Majlis copy-price decision, the first paid
  deeper-version boundary, the first trial duration
  proposed, or the first product-text claim about a
  trial — whichever comes first.
- Supersedes: none. Superseded by: none.

## Context

The census marks feature 256, time-boxed free trial,
buildable for personal use and missing at the
reference application; the census names products and
their trial lengths beside the feature, and under
ADR-0018 they are reference only, not adopted, and
no competitor duration is taken from them. A trial
only means anything beside a price, and the copy
price is still open (ADR-0016), so this record
governs the shape of a trial without deciding that
Majlis is paid, free, or trialled for any set days.

The tree today does not demonstrate this, and the
limit is stated plainly. Measured 2027-01-01: 66 Dart
files in tree/app/lib carry no trial, billing, or
pricing surface. This is governing design, not
demonstrated behaviour, and product text must not
claim a free trial until its statement is shown in
the app with a real start and expiry.

Limits declared, not discovered later. A trial
never asks for a card and never converts to a charge
by itself; expiry is labelled before it arrives,
never a surprise; expiry never deletes, locks,
exports away, or holds hostage the user's rooms,
knowledge, agents, or history (ADR-0019) — at most
a paid deeper surface closes, and what closes is
named before the trial starts; a trial never counts
agents as seats (ADR-0066) and never widens a free
cap silently (ADR-0065).

Design still owed, none invented here: the duration,
what exactly a trial opens, how remaining time is
shown in every language, and how expiry is announced
without nagging.

## Alternatives considered

The alternatives below are shapes assessed against
those constraints; the record does not claim each was
formally debated.

1. **Card-first trial that auto-converts** — rejected:
   a charge the user did not freshly choose, against
   the no-surprise limits above.
2. **Copy a competitor's trial length** — rejected:
   reference only under ADR-0018; duration is an open
   owner decision.
3. **Expiry locks the user's own data until payment**
   — rejected: local-first data is the user's
   (ADR-0019), never a hostage.
4. **Time-boxed trial governed, duration open,
   labelled, no card, no lock-in** — chosen.

## Decision

Majlis carries a time-boxed free trial in the
complete version — with the recorded limits, that the
copy price, any paid deeper version, and the trial
duration remain open owner decisions with none
invented or copied here, that a trial never asks for
a card and never converts to a charge by itself, that
trial state and remaining time are stated plainly in
Simple exactly as in Pro on one trial statement
surface, that expiry is labelled before it arrives
and never deletes, locks, or holds the user's own
data, that a trial never counts agents as seats or
widens a free cap silently, that trial start and
expiry are audited acts, that this is governing
design not yet demonstrated (66 Dart files, no trial
surface), and that no trial claim may appear in
product text until its statement is shown in the app
with a real start and expiry (owner: Nero,
2026-12-23).

## Consequences

Easier:

- A user can judge Majlis on their own team before
  any payment decision.
- No card on file means no accidental charge to
  dispute or refund.

Harder:

- Trial, free caps, copy price, and no-seat must be
  explained together without confusion.
- Expiry wording must close at most a paid surface
  while visibly keeping the user's data theirs.

Watched (evidence that would reopen this record):

- First copy-price decision: trial shape stated
  plainly, or price language creeping past it?
- First duration proposed: owner's number, or a
  competitor's copied?
- First product-text trial claim: statement shown
  with real expiry, or ahead of evidence?

Trial start, remaining-time display, and expiry
behaviour are NOT TESTED until shown in the app.
Device behaviour is NOT TESTED.
