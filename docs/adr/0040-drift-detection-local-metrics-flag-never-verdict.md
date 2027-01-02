# ADR-0040: Drift detection from local metrics — a flag for human judgement, never a verdict, governing design not yet demonstrated

- Status: accepted (governing)
- Decision date: 2026-12-23 (the app vision of that
  day lists drift detection from local metrics
  among the 17 hard features inside the one
  complete version)
- Record written: 2027-01-01 (fortieth record
  under the `architecture_decision_records` rule in
  CONTRIBUTING.md; written retrospectively for an
  already-made decision, so the context below is
  reconstructed from project records —
  docs/APP-VISION.md, docs/PROJECT-PLAN.md, and
  docs/FEATURE-CENSUS.md — not from memory alone,
  and it does not claim a formal debate took place.
  Before writing, every prior record body,
  ADR-0001 to ADR-0039, was searched for this
  decision: no prior record governs quality drift
  detection in brief — the word drift appears only
  as a metaphor for copies, counts, and values
  diverging (ADR-0005, ADR-0009, ADR-0011,
  ADR-0012, ADR-0014, ADR-0015, ADR-0027,
  ADR-0028, ADR-0034, ADR-0035,
  ADR-0036, ADR-0037), none of them
  deciding this feature — so this record is not an
  elaboration. The co-governing fragments below
  were found by that same body-level search and
  are enumerated so superseding any of them
  re-checks this record)
- Owner: Nero (DreamScape Studio)
- Scope: whether Majlis watches local quality
  metrics for drift — an agent's output quality
  sliding over time — and flags it to the owner,
  and what bounds that flag. Out of scope: human
  annotation queues, census feature 230, a
  separate buildable feature no source here
  decides in this record; the live status dashboard and
  weekly team metrics, census features 232
  and 233; and any automatic correction,
  retraining, or punishment of an agent, which no
  source decides here. Overlap declared:
  ADR-0015 already sets evidence before done with
  gates that can fail, so a drift flag is a
  measured signal with its numbers shown, never a
  verdict that an agent has worsened; ADR-0021
  already closes tasks only on evidence with a
  non-executor reviewer, so drift is read from
  those reviewed outcomes, not from an agent
  grading itself; ADR-0019 already keeps data
  local-first with the user, so the metrics and
  the flag are computed and kept locally, never
  sent to a hosted analytics service; ADR-0016
  already sets zero owner operating cost, so no
  drift detection may need a hosted service the
  owner operates or pays for; ADR-0024 already
  sets per-tool Allow/Ask/Block with budget and
  audit, so a drift flag may inform the owner's
  permission and budget decisions but never
  changes them by itself; ADR-0022 already sets
  honest status with unconfirmed never
  disconnected, so a flag states what was measured
  and what was not, never a silent downgrade of
  an agent's standing; ADR-0018 already allows
  reuse only under licence with closed products as
  ideas only, so no competitor's drift model,
  sampling method, or thresholds are adopted; and
  ADR-0028 already forbids duplicate functions, so
  drift detection has one home, not a per-screen
  quality score. Those eight are co-governing
  fragments, enumerated here so that superseding
  any of them re-checks this record too, and
  superseding this record re-checks all eight.
- Staleness trigger: re-check this record at the
  first drift metric computed, at the first drift
  flag shown to the owner, at the first flag
  described as proof an agent worsened, at the
  first automatic action taken on a flag, at the
  first metric leaving the device, or at the first
  claim in product text that Majlis detects
  quality drift — whichever comes first.
- Supersedes: none. Superseded by: none.

## Context

The vision counts the complete version at 256 of
279 census features: all 239 buildable features,
17 of the 38 hard features that need no hosted
server and no operating cost on the owner, 21 hard
features deferred with declared reasons, and 2
declared impossible and compensated. Among those
17 hard features inside the version, the vision
names drift detection from local metrics. The
census lists it as feature 231, drift detection,
hard to build for personal use and missing at the
reference application; the application named there
is reference only, not adopted: no competitor's
drift model is taken from it (ADR-0018). The
project plan puts drift detection in the 17 hard
features in one line beside bridges, connectors,
and offline work, which are separate features.

The recorded shape is a local watch, not a judge:
quality signals Majlis already holds — reviewed
task outcomes, closures on evidence, rejections
and rework — are watched over time on the user's
own device, and a slide is flagged to the owner
with the numbers behind it. But the bounds are
the decision, not the flag. A flag is a signal
for human judgement, never proof an agent
worsened (ADR-0015); it is read from reviewed
outcomes, never an agent grading itself
(ADR-0021); it is computed and kept locally
(ADR-0019) with no hosted service (ADR-0016); and
it changes no permission, budget, or standing by
itself (ADR-0024, ADR-0022).

The limits are declared, not discovered later.
The vision and plan name drift detection in one
line each and specify no metric set, no baseline
window, no threshold, no minimum sample before a
flag may fire, no false-flag handling, and no
distinction between an agent sliding and the work
itself getting harder; the articulation below is
a 2027 formalisation constrained by the fragments
above, and none of it may be described as
demonstrated until a design is recorded,
implemented, and reviewed. And as of this record
the shipped tree implements none of it: searching
`tree/app/lib` Dart sources (66 files) finds no
drift-detection code at all, so the rule below is
governing design, not demonstrated behaviour, and
product text must not claim drift detection until
it exists and is tested.

## Alternatives considered

The alternatives below are the shapes assessed
against those constraints; the record does not
claim each was formally debated.

1. **No drift detection: the owner notices quality
   sliding by feel** — rejected: the vision puts
   drift detection inside the complete version,
   and a slow slide is exactly what feel misses
   until it is expensive.
2. **A hosted analytics service scoring agents
   centrally** — rejected: it needs continuous
   operation and cost on the owner against
   ADR-0016, and sends the user's quality data off
   the device against ADR-0019.
3. **Automatic correction: a flag tightens
   permissions, cuts budget, or benches the agent
   without the owner** — rejected: permissions and
   budgets are the owner's decisions (ADR-0024),
   and a flag is a signal, not a verdict
   (ADR-0015); automating on it would punish
   harder work as if it were worse work.
4. **Drift detection inside Majlis from local
   metrics, flagging a slide to the owner with the
   numbers shown, changing nothing by itself, and
   the undemonstrated state stated wherever drift
   detection is described** — chosen.

## Decision

Majlis includes drift detection in the complete
version, from local metrics — watching reviewed
quality signals over time on the user's own device
and flagging a slide to the owner — with the
recorded limits, that a flag is a measured signal
with its numbers shown, never a verdict that an
agent has worsened (ADR-0015), that it is read
from reviewed task outcomes and never from an
agent grading itself (ADR-0021), that the metrics
and the flag are computed and kept locally and
never sent to a hosted analytics service
(ADR-0019), that no drift detection may need a
hosted service the owner operates or pays for
(ADR-0016), that a flag may inform the owner's
permission and budget decisions but never changes
them, an agent's standing, or any task by itself
(ADR-0024, ADR-0022), that no competitor's drift
model, sampling method, or thresholds are adopted
(ADR-0018), that drift detection has one home and
not a per-screen quality score (ADR-0028), that
human annotation queues, weekly metrics, the live
dashboard, and any automatic correction are
separate features not decided by this record,
that the vision and plan specify no metric set,
baseline window, threshold, minimum sample, or
false-flag handling, so those remain design still owed and may not be described as decided until
recorded and reviewed, and that the shipped tree
today contains no drift detection, so this
behaviour is governing design and not demonstrated
behaviour, never claimed in product text until
implemented and tested, stated wherever drift
detection is described (owner: Nero, 2026-12-23).

## Consequences

Easier:

- A slow quality slide surfaces while it is still
  cheap to correct, with the numbers behind the
  flag instead of a feeling.
- The watch reuses evidence Majlis already holds
  — reviewed outcomes and closures — so no new
  data collection is needed to begin (ADR-0021).
- Keeping the flag advisory keeps the owner's
  judgement in charge of permissions, budgets,
  and standing (ADR-0024).

Harder:

- Small samples lie: a handful of hard tasks can
  look like a slide, so minimum sample and
  threshold design is owed, not a detail to
  improvise, and a false flag costs owner trust.
- Harder work and worse work look alike in raw
  outcomes; separating them is the hard core of
  this feature and no source here settles it.
- A flag shown without its numbers becomes a
  verdict in practice, so the interface must hold
  the signal-not-verdict line every time
  (ADR-0015).

Watched (evidence that would reopen this record):

- First metric computed: from reviewed outcomes
  locally, or from an agent grading itself?
- First flag shown: numbers and sample stated, or
  a bare warning?
- First flag acted on: owner's decision recorded,
  or an automatic tightening?
- First metric leaving the device: declared and
  decided, or silent?
- First product text claiming drift detection:
  backed by tested code in the tree, or corrected
  to governing design?

Whether drift detection from local metrics can
flag a real slide without crying wolf on small
samples or harder work is NOT TESTED until it
exists in the tree and flags under review. Device
behaviour is NOT TESTED.
