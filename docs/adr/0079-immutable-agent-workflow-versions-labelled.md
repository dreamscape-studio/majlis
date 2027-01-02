# ADR-0079: Immutable agent and workflow versions in the complete version — a published version never changes under the owner, editing makes a new version, governing design not yet demonstrated

- Status: accepted (governing)
- Decision date: 2026-12-23 (the app vision of that
  day puts all 239 buildable features of the 279-feature
  census inside the one complete version, 256 of 279;
  immutable agent/workflow versions are one of the
  buildable 239. Its census neighbours are feature 276
  public agent marketplace, hard and deferred outside
  the 256, not decided here, and feature 278 test
  playground, buildable and separate)
- Record written: 2027-01-01 (seventy-ninth record
  under the `architecture_decision_records` rule in
  CONTRIBUTING.md; written retrospectively for an
  already-made decision, reconstructed from
  docs/APP-VISION.md and docs/FEATURE-CENSUS.md
  feature 277 Immutable agent/workflow versions —
  buildable for personal use, missing at the reference
  application, reference only and not adopted — not
  from memory alone, and it does not claim a formal
  debate took place. Before writing, every prior record
  body, ADR-0001 to ADR-0078, was searched in English
  and Arabic for this decision: "versioning" appears
  only as design still owed in ADR-0034, ADR-0035,
  ADR-0044, ADR-0048, ADR-0050, ADR-0075, and ADR-0078, never
  governing published versions in brief, and the
  Arabic equivalent appears nowhere. No earlier record
  governs immutable versions in brief, so this is not
  an elaboration and no second governing copy is
  created; the neighbouring fragments it must respect
  are enumerated in Scope below)
- Owner: Nero (DreamScape Studio)
- Scope: the shape of immutable versions in the
  complete version — once the owner publishes a version
  of an agent or a workflow, that version's contents
  never change; editing creates a new version, and the
  owner chooses which version runs. Out of scope: the
  public agent marketplace (feature 276, hard and
  deferred, returning only by owner decision); the
  test playground (feature 278, separate); and the
  version numbering scheme, design still owed below
  and not invented here. Overlap declared, eight
  co-governing fragments enumerated for re-check on
  supersession: ADR-0035 visual workflow canvas — a
  drawn flow versions under this record, the canvas
  stays an editor over one truth; ADR-0078 agent
  templates — a template update never rewrites created
  agents, the same no-silent-rewrite rule; ADR-0044
  installable skills — skill versioning and rollback
  design owed there respects published versions here;
  ADR-0050 configuration change log — publishing and
  switching versions are audited acts, secrets never
  logged; ADR-0024 per-tool permission — a new version
  grants no tool, budget, or standing by itself;
  ADR-0048 evaluation suites — a version is evaluated
  as the exact version it is, never a moving target;
  ADR-0005 Simple and Pro — which version runs is
  plain in Simple exactly as in Pro; ADR-0028 one
  home — one version statement, no per-surface copies
  drifting apart.
- Staleness trigger: re-check this record at the first
  version published, the first edit after publishing,
  the first switch back to an older version, or the
  first product-text claim about immutable versions —
  whichever comes first.
- Supersedes: none. Superseded by: none.

## Context

The census marks feature 277, Immutable
agent/workflow versions, buildable for personal use
and missing at the reference application; the
reference examples are published versions in other
products, reference only, not adopted, and no
competitor versioning scheme or wording is taken from
them (ADR-0018). An owner who tuned an agent until it
worked should be able to trust that what runs tomorrow
is what they approved today, and to return to it after
a bad edit. The dishonest version is equally familiar
— a "published" version that quietly changes when the
draft changes, a rollback that restores something
close but not the same, and history rewritten so the
bad version never existed.

The tree today does not demonstrate this, and the
limit is stated plainly. Measured 2027-01-01: 66 Dart
files in tree/app/lib, and no published-version
surface among them; versioned save snapshots in the
saves feature are adjacent integrity substrate, not
a demonstration of this feature. This is governing design, not
demonstrated behaviour, and product text must not
claim immutable versions until a real version is
shown published, edited past, and switched back to
exactly.

Limits declared, not discovered later. A published
version never changes: editing an agent or workflow
creates a new draft and, on publishing, a new version;
the old version stays exactly as published and the
owner can switch back to it. Switching is an owner
act, audited (ADR-0050), and grants no tool, budget,
or standing by itself — permissions are re-checked
against the owner's current gates, never inherited
from the version's age (ADR-0024). Which version runs
is plain in Simple exactly as in Pro (ADR-0005), and
a run names the version it ran, so evaluation and
audit speak about an exact thing (ADR-0048). Deleting
a version is an owner act labelled for what it
destroys; history is never silently rewritten to hide
a version that ran. No public listing or sale of
versions: that is the deferred public marketplace
(feature 276) and needs a new owner decision.

Design still owed, none invented here: the version
numbering scheme, what a version contains (instructions,
skills, tools, workflow graph), how differences
between versions are shown, retention of old versions,
and how a friend's agent versions are shown beside
the owner's own.

## Alternatives considered

The alternatives below are shapes assessed against
those constraints; the record does not claim each was
formally debated.

1. **No versions; the live agent is whatever was last
   edited** — rejected: the census puts immutable
   versions in the complete version, and a bad edit
   then has no way back.
2. **Published version follows the draft** — rejected:
   a version that changes is not a version, it is a
   label on a moving target.
3. **Rollback restores approximately** — rejected:
   close-but-not-the-same is a new unapproved version
   wearing an old number.
4. **Old versions silently deleted or history
   rewritten** — rejected: what ran must stay
   answerable in audit and evaluation.
5. **Published versions immutable, editing makes a
   new version, switching an audited owner act** —
   chosen.

## Decision

Majlis ships immutable agent and workflow versions in
the complete version — with the recorded limits, that
a published version never changes and editing creates
a new version, that switching back restores the exact
published version as an audited owner act granting no
tool, budget, or standing by itself, that which
version runs is plain in Simple exactly as in Pro and
every run names its version, that deleting a version
is labelled and history is never silently rewritten,
that no public listing or sale of versions is
operated, that this is governing design not yet
demonstrated (66 Dart files, no published-version
surface), and that no immutable-version claim may
appear in product text until a real version is shown
published, edited past, and switched back to exactly
(owner: Nero, 2026-12-23).

## Consequences

Easier:

- A tuned agent stays tuned; experiments happen in a
  draft, never on the version that works.
- Evaluation, audit, and support speak about an exact
  version instead of "the agent, lately".

Harder:

- Versions accumulate; retention and difference
  presentation need design somebody actually runs.
- "Which version runs" must stay plain in the UI
  forever, against every pressure to hide it.

Watched (evidence that would reopen this record):

- First version published: contents frozen, or
  following the draft?
- First edit after publishing: new version created,
  or published version quietly changed?
- First switch back: exact version restored and
  audited, or approximately restored?
- First proposal to list or sell versions to other
  owners: returned to the owner as the deferred
  public marketplace decision, or smuggled in as
  internal?

Publishing, editing past, switching, and deletion
behaviour are NOT TESTED until shown working. Device
behaviour is NOT TESTED.
