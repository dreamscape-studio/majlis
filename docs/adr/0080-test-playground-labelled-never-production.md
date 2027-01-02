# ADR-0080: Test playground in the complete version — try an agent or workflow before publishing, labelled test, never production, governing design not yet demonstrated

- Status: accepted (governing)
- Decision date: 2026-12-23 (the app vision of that
  day puts all 239 buildable features of the 279-feature
  census inside the one complete version, 256 of 279;
  the test playground is one of the buildable 239. Its
  census neighbours are feature 277 immutable
  agent/workflow versions, governed by ADR-0079, and
  feature 279 publish agent as web app or embed,
  buildable and separate)
- Record written: 2027-01-01 (eightieth record
  under the `architecture_decision_records` rule in
  CONTRIBUTING.md; written retrospectively for an
  already-made decision, reconstructed from
  docs/APP-VISION.md and docs/FEATURE-CENSUS.md
  feature 278 Test playground / emulator — buildable
  for personal use, missing at the reference
  application, reference only and not adopted — not
  from memory alone, and it does not claim a formal
  debate took place. Before writing, every prior record
  body, ADR-0001 to ADR-0079, was searched in English
  and Arabic for this decision: "playground" appears
  only in ADR-0079 naming feature 278 separate and not
  decided there, "sandbox" and the Arabic equivalent
  appear nowhere governing a test surface. No earlier
  record governs the test playground in brief, so this
  is not an elaboration and no second governing copy
  is created; the neighbouring fragments it must
  respect are enumerated in Scope below)
- Owner: Nero (DreamScape Studio)
- Scope: the shape of the test playground in the
  complete version — the owner tries a draft agent or
  workflow against test inputs before publishing it,
  in a surface labelled test at every moment. Out of
  scope: publishing a version (ADR-0079); publishing
  an agent as a web app or embed (feature 279,
  separate); and evaluation suites over datasets
  (ADR-0048). Overlap declared, nine co-governing
  fragments enumerated for re-check on supersession:
  ADR-0079 immutable versions — the playground runs a
  draft or a named version and never changes a
  published version; ADR-0048 evaluation suites — a
  playground try is one look, never a measured verdict;
  ADR-0024 per-tool permission — test runs face the
  same Allow/Ask/Block gates, test never widens them;
  ADR-0010 decision inbox — an approval asked in test
  is a real approval, never fake-resolved; ADR-0023
  loop brakes — test runs stop under the same caps,
  visibly; ADR-0058 share only what is needed — test
  inputs carry the minimum, real room content is not
  copied in by default; ADR-0061 encrypted keys —
  secrets are never shown, logged, or left in test
  history; ADR-0005 Simple and Pro — the test label
  is plain in Simple exactly as in Pro; ADR-0028 one
  home — one test surface, no per-screen test copies
  drifting apart.
- Staleness trigger: re-check this record at the first
  playground run, the first test run that touches a
  real tool, the first product-text claim about the
  test playground, or the first proposal to run test
  traffic against real rooms — whichever comes first.
- Supersedes: none. Superseded by: none.

## Context

The census marks feature 278, Test playground /
emulator, buildable for personal use and missing at
the reference application; the reference examples are
playgrounds and emulators in other products, reference
only, not adopted, and no competitor playground design
or wording is taken from them (ADR-0018). An owner
tuning an agent should see what it does before the
team does, without publishing a half-finished version
to find out. The dishonest version is equally familiar
— a "test" that quietly sends real messages, spends
real budget without saying so, or a test label so small
the owner mistakes a trial for the real room.

The tree today does not demonstrate this, and the
limit is stated plainly. Measured 2027-01-01: 66 Dart
files in tree/app/lib, and no playground or sandbox
surface among them. This is governing design, not
demonstrated behaviour, and product text must not
claim a test playground until a real draft is shown
tried in test, labelled, with no production effect.

Limits declared, not discovered later. Every
playground surface and run is labelled test in Simple
exactly as in Pro (ADR-0005); a test run never sends
to a real room, friend, or external service as if it
were production, and any tool it touches is named
before it runs under the same per-tool gates
(ADR-0024). Approvals asked during a test are real
decisions in the decision inbox, never fake-resolved
because it is "only a test" (ADR-0010), and loop
brakes stop a test run visibly under the same caps
(ADR-0023). A test run names the draft or exact
version it ran (ADR-0079) and its result is one look,
never a measured verdict or a pass mark (ADR-0048).
Test inputs carry the minimum for the try; real room
content, owner email, and secrets are not copied in,
shown, or left in test history by default (ADR-0058,
ADR-0061). What a test run spent of the owner's own
platform plan is declared where known, labelled not
known where not — test is not free by magic.

Design still owed, none invented here: which tools
may run in test at all versus simulated, how test
history is kept and deleted, how a test result is
carried into publishing, and how a friend's agent is
tried beside the owner's own.

## Alternatives considered

The alternatives below are shapes assessed against
those constraints; the record does not claim each was
formally debated.

1. **No playground; publish and see** — rejected: the
   census puts the test playground in the complete
   version, and the team becomes the test.
2. **Test runs against real rooms, labelled small** —
   rejected: a label nobody sees does not undo a real
   message.
3. **Test bypasses permission gates** — rejected:
   then the test proves nothing about the gated run,
   and a test becomes a privileged door.
4. **Test result shown as a score or pass** —
   rejected: one look is not a measurement; that is
   ADR-0048's surface, with datasets.
5. **Labelled test surface, same gates, no production
   effect, result one look never a verdict** — chosen.

## Decision

Majlis ships a test playground in the complete
version — with the recorded limits, that every test
surface and run is labelled test in Simple exactly as
in Pro, that a test run never acts in production and
names any real tool before touching it under the same
per-tool gates, that approvals in test are real and
never fake-resolved, that a run names its draft or
exact version and its result is one look never a
verdict, that test inputs carry the minimum and
secrets are never shown or left in test history, that
this is governing design not yet demonstrated (66
Dart files, no playground surface), and that no
test-playground claim may appear in product text
until a real draft is shown tried in test, labelled,
with no production effect (owner: Nero, 2026-12-23).

## Consequences

Easier:

- Tuning happens before publishing; the team meets
  the version the owner already saw work.
- "It worked in test" names an exact draft, so a
  later failure is comparable instead of folklore.

Harder:

- Every tool needs a declared test behaviour — real,
  simulated, or refused — and that list must stay
  honest as tools grow.
- The test label must stay unmissable forever,
  against every pressure to make test look like the
  real room.

Watched (evidence that would reopen this record):

- First playground run: labelled test throughout, or
  mistakable for production?
- First test touching a real tool: named and gated
  beforehand, or quietly real?
- First approval asked in test: a real decision, or
  waved through as only a test?
- First proposal to test against real rooms:
  returned to the owner as a new decision, or smuggled
  in as a setting?

Playground, labelling, gating, and no-production-effect
behaviour are NOT TESTED until shown working. Device
behaviour is NOT TESTED.
