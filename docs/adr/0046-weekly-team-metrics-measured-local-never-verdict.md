# ADR-0046: Weekly team metrics in the complete version — measured from local records, shown with their window, never a verdict, governing design not yet demonstrated

- Status: accepted (governing)
- Decision date: 2026-12-23 (the app vision of that
  day puts all 239 buildable features of the 279-feature
  census inside the one complete version, 256 of 279;
  weekly team metrics is one of the buildable 239)
- Record written: 2027-01-01 (forty-sixth record under
  the `architecture_decision_records` rule in
  CONTRIBUTING.md; written retrospectively for an
  already-made decision, reconstructed from
  docs/APP-VISION.md and docs/FEATURE-CENSUS.md feature
  233 weekly team metrics — buildable for personal use,
  missing at the reference application, reference only
  and not adopted — not from memory alone, and it does
  not claim a formal debate took place. Before writing,
  every prior record body, ADR-0001 to ADR-0045, was
  searched in English and Arabic for this decision:
  no prior record governs weekly team metrics in brief —
  ADR-0040 and ADR-0045 each expressly left census
  feature 233 out of scope as a separate feature — so
  this is not an elaboration and creates no second
  governing copy)
- Owner: Nero (DreamScape Studio)
- Scope: a weekly roll-up of the team's own measured
  records inside Majlis — tasks closed on evidence,
  tasks still open, deliveries reviewed, cost and
  tokens where measured — for a named seven-day window.
  Out of scope: the live team status dashboard and
  per-task cost display (ADR-0045), drift detection
  (ADR-0040), latency metrics (census feature 228),
  evaluation suites (229), human annotation queues
  (230), configuration change log (234), audit log
  export (235), and any ranking, reward, or punishment
  of an agent from these numbers. Overlap declared:
  ADR-0045 dashboard — the weekly roll-up reads the
  same local records, it is not a second live surface;
  ADR-0040 drift detection — a weekly number is a
  record, a slide flagged as drift stays that record's
  rule, never this one's verdict; ADR-0021 numbered
  tasks — a task counts closed only as its card closed,
  on evidence, never by the week ending; ADR-0024
  per-tool permissions, budget, and audit — cost in the
  roll-up is read from the same budget and audit
  records, and showing it changes no permission or
  budget by itself; ADR-0015 evidence before done —
  every weekly figure is measured from records with its
  window named, never estimated into precision;
  ADR-0019 local-first and ADR-0016 zero owner operating
  cost — the roll-up is computed and kept on the user's
  device, no hosted analytics service and no usage
  number sent anywhere; ADR-0028 one home — one weekly
  surface, metrics are not also governed from a second
  screen; ADR-0005 Simple and Pro — Simple shows the
  plain week, metric depth is Pro, and neither hides a
  failure or an approval.
- Staleness trigger: re-check this record at the first
  weekly roll-up shown, at the first figure compared
  week over week, at the first proposal to send weekly
  numbers anywhere outside the user's device, or at any
  proposal to rank, reward, or throttle an agent from
  them — whichever comes first.
- Supersedes: none. Superseded by: none.

## Context

The vision's complete version includes every buildable
census feature, and the census marks feature 233,
weekly team metrics, buildable for personal use and
missing at the reference application. The census names
studio practice and reporting dashboards as reference
only, not adopted, and no competitor metric definition
or dashboard design is taken from them (ADR-0018). A
live dashboard (ADR-0045) answers "what is happening
now"; it does not answer "what did the team finish this
week, at what measured cost, and what is still open" —
that weekly question is this record's, and both prior
neighbours expressly left it undecided.

The tree today does not demonstrate this. Measured
2027-01-01: 66 Dart files in tree/app/lib carry no
weekly-metrics or roll-up code. This is governing
design, not demonstrated behaviour, and product text
must not claim weekly team metrics until a roll-up is
shown from real records in evidence.

Limits declared, not discovered later. A weekly figure
is a claim with a window: every number names its
seven-day window and the records it was measured from,
and a partial week is labelled partial, never presented
as a full week (ADR-0015). Where a platform reports no
usage, cost is labelled not reported, never zero and
never an estimate dressed as a measurement (ADR-0045's
rule, same records). Week-over-week comparison is
shown only where both windows were measured the same
way; a changed definition breaks the comparison visibly
instead of manufacturing a trend. And the roll-up is
visibility, not a verdict: it ranks no agent, changes
no permission, budget, or standing by itself, and any
consequence stays the owner's decision (ADR-0024,
ADR-0040's flag rule applied to the week).

Design still owed, none invented here: which records
feed each figure, where the week boundary falls and in
whose timezone, how a task spanning two weeks counts,
retention of past weeks, and what Simple shows versus
Pro.

## Alternatives considered

The alternatives below are shapes assessed against
those constraints; the record does not claim each was
formally debated.

1. **No weekly roll-up, owner reads cards and the
   live dashboard** — rejected: the complete version
   includes every buildable feature, and the weekly
   question is not answered by a live surface.
2. **Hosted analytics service computing the week** —
   rejected: local-first and zero owner operating cost;
   usage numbers never leave the user's device
   (ADR-0019, ADR-0016).
3. **Estimated or back-filled weekly figures shown as
   exact** — rejected: a number without a measured
   record is an invented figure, a partial week is
   labelled partial, and unreported cost is labelled
   not reported, never zero (ADR-0015).
4. **Weekly metrics rank, reward, or throttle agents**
   — rejected: showing the week is visibility, not a
   verdict; permission and budget changes stay the
   owner's per-tool decision (ADR-0024).
5. **Weekly roll-up from local measured records:
   window named, partial labelled, closed counted only
   as cards closed on evidence, cost where measured
   and labelled not reported where not, nothing sent
   anywhere** — chosen.

## Decision

Majlis carries weekly team metrics in the complete
version as one weekly roll-up surface inside the
download, computed on the user's device from the same
local task, budget, and audit records the dashboard
reads, Simple showing the plain week and metric depth
in Pro — with the recorded limits, that every figure
names its seven-day window and is measured or labelled
not reported and never estimated into precision or
shown as zero, that a partial week is labelled partial
and a task counts closed only as its card closed on
evidence, that week-over-week comparison breaks
visibly when a definition changes, that showing the
week changes no permission, budget, or standing and
ranks no agent, that no weekly number leaves the
user's device, that this is governing design not yet
demonstrated in the tree (66 Dart files, no weekly
metrics code), and that no weekly-metrics claim may
appear in product text until a roll-up is shown from
real records in evidence (owner: Nero, 2026-12-23).

## Consequences

Easier:

- The owner sees what the team finished, what is still
  open, and the measured cost of the week in one place,
  without re-reading every card.
- The same local records feed dashboard and week, so
  the two surfaces cannot quietly disagree.
- Local computation keeps owner operating cost at zero
  and usage private (ADR-0016, ADR-0019).

Harder:

- Week boundaries, spanning tasks, and partial weeks
  are real design work; a sloppy boundary manufactures
  trends that never happened.
- Platforms report usage unevenly, so not-reported
  labelling must be designed, not patched in.
- Definitions will change as the product grows, and
  each change must break comparisons visibly rather
  than rewrite past weeks.

Watched (evidence that would reopen this record):

- First weekly figure: window named and measured, or
  estimated and shown as exact?
- First partial week: labelled partial, or presented
  as a full week?
- First platform reporting no usage: labelled not
  reported, or shown as zero?
- First definition change: comparison broken visibly,
  or past weeks silently recomputed?
- First proposal to rank, reward, or throttle agents
  from weekly numbers: returned to the owner, or
  smuggled in as display?
- First weekly-metrics claim in product text:
  real-record evidence behind it, or ahead of it?

Weekly roll-up, window and partial-week labelling,
not-reported behaviour, and comparison breaking are
NOT TESTED until shown from real records. Device
behaviour is NOT TESTED.
