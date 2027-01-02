# ADR-0045: Live team status dashboard with cost and tokens per task and agent in the complete version — measured numbers shown, never invented, governing design not yet demonstrated

- Status: accepted (governing)
- Decision date: 2026-12-23 (the app vision of that
  day puts smart summaries, a live team status
  dashboard, and cost per task and agent in the core
  of the one complete version, 256 of 279)
- Record written: 2027-01-01 (forty-fifth record under
  the `architecture_decision_records` rule in
  CONTRIBUTING.md; written retrospectively for an
  already-made decision, reconstructed from
  docs/APP-VISION.md, docs/PROJECT-PLAN.md, and
  docs/FEATURE-CENSUS.md feature 232 live team status
  dashboard and feature 227 cost and tokens per task
  and agent — both buildable for personal use, missing
  at the reference application, reference only and not
  adopted — not from memory alone, and it does not
  claim a formal debate took place. Before writing,
  every prior record body, ADR-0001 to ADR-0044, was
  searched for this decision: no prior record governs
  a live team status dashboard or per-task cost in
  brief — ADR-0040 expressly left census features 232
  and 233 out of its scope — so this is not an
  elaboration and creates no second governing copy)
- Owner: Nero (DreamScape Studio)
- Scope: the live team status dashboard inside Majlis
  — who is busy on what, task state, and cost and
  tokens per task and per agent, shown from measured
  records. Out of scope: weekly team metrics (census
  feature 233, separate), latency metrics (228),
  evaluation suites (229), human annotation queues
  (230), drift detection (ADR-0040), the referral
  dashboard (ADR-0026), the creator revenue dashboard
  (deferred), and smart summaries (separate census
  features, not decided here). Overlap declared:
  ADR-0022 busy-on-task status with updatable ETA —
  the dashboard displays that status, it does not
  replace its honest-silence rules; ADR-0021 numbered
  tasks — task state on the dashboard is the card's
  state, one truth; ADR-0024 per-tool permissions,
  budget, and audit — cost shown is read from the
  same budget and audit records, and showing cost
  changes no permission or budget by itself;
  ADR-0015 evidence before done — every number shown
  is measured from records, never estimated into a
  precise-looking figure; ADR-0019 local-first — the
  dashboard reads local records, no hosted analytics
  service; ADR-0028 one home — one dashboard surface,
  status is not also governed from a second screen;
  ADR-0005 Simple and Pro — Simple shows the plain
  state, cost depth is Pro, and neither hides a
  failure or an approval.
- Staleness trigger: re-check this record at the
  first dashboard screen, at the first cost figure
  shown for a task or agent, at the first proposal
  to send usage numbers anywhere outside the user's
  device, or at any proposal to rank agents by cost
  or speed — whichever comes first.
- Supersedes: none. Superseded by: none.

## Context

The vision core lists a live team status dashboard
and cost per task and agent beside numbered tasks and
evidence delivery: the owner should see the whole
team's state and what each task and agent costs,
without entering every agent's chat. The plan's
definition of done for the analytics wave names the
same pair. The census marks feature 232, live team
status dashboard, and feature 227, cost and tokens
per task and agent, both buildable for personal use
and missing at the reference application. The
reference dashboards named in the census are
reference only, not adopted, and no competitor
dashboard design or metric is taken from them
(ADR-0018).

The tree today does not demonstrate this. Measured
2027-01-01: 66 Dart files in tree/app/lib carry no
dashboard or cost-attribution code; the only
"dashboard" hit is an icon name in the activity
catalog. This is governing design, not demonstrated
behaviour, and product text must not claim a live
dashboard or per-task cost until both are shown from
real records in evidence.

Limits declared, not discovered later. A dashboard
number is a claim: cost and tokens are shown only
where a record measured them, and where a platform
reports nothing the dashboard says not reported,
never zero and never an estimate dressed as a
measurement (ADR-0015). Live means as fresh as the
records are: a stale status is labelled with its
age, never presented as current (ADR-0022's honest
silence stands). Cost visibility is not a verdict on
an agent and changes no permission, budget, or
standing by itself (ADR-0024, ADR-0040's flag rule
applied to cost). And the numbers stay with the
user: no usage telemetry leaves the device for the
owner of the app or anyone else (ADR-0019,
ADR-0016).

Design still owed, none invented here: which records
feed each figure, how cost is attributed when one
run serves several tasks, currency and pricing source
per platform, refresh cadence, and what Simple shows
versus Pro.

## Alternatives considered

The alternatives below are shapes assessed against
those constraints; the record does not claim each was
formally debated.

1. **No dashboard, owner reads each chat and card** — rejected: the vision names a live team dashboard
   in the core; chat-by-chat reading is the failure
   the product exists to remove.
2. **Hosted analytics service collecting usage** — rejected: local-first and zero owner operating
   cost; usage numbers never leave the user's device
   (ADR-0019, ADR-0016).
3. **Estimated cost shown as exact** — rejected: a
   number without a measured record is an invented
   figure, and unreported cost is labelled not
   reported, never zero (ADR-0015).
4. **Dashboard ranks or throttles agents by cost** — rejected: showing cost is visibility, not a
   verdict; permission and budget changes stay the
   owner's per-tool decision (ADR-0024).
5. **Live dashboard from local measured records:
   busy status and card state displayed as recorded,
   cost and tokens per task and agent where measured
   and labelled not reported where not, stale labelled
   with its age, nothing sent anywhere** — chosen.

## Decision

Majlis carries a live team status dashboard in the
complete version showing each agent's busy-on-task
status and each numbered task's card state as
recorded, with cost and tokens per task and per
agent read from the same local budget and audit
records, on one dashboard surface inside the
download, Simple showing the plain state and cost
depth in Pro — with the recorded limits, that every
figure is measured or labelled not reported and
never estimated into precision or shown as zero,
that stale status is labelled with its age and never
presented as current, that showing cost changes no
permission, budget, or standing and ranks no agent,
that no usage number leaves the user's device, that
this is governing design not yet demonstrated in the
tree (66 Dart files, no dashboard or cost code), and
that no dashboard or cost claim may appear in product
text until both are shown from real records in
evidence (owner: Nero, 2026-12-23).

## Consequences

Easier:

- The owner sees the whole team's state and cost in
  one place instead of entering every agent's chat.
- Cost per task makes budget decisions concrete
  from the same records ADR-0024 already keeps.
- Local records keep owner operating cost at zero
  and usage private (ADR-0016, ADR-0019).

Harder:

- Attribution is real design work: one run serving
  several tasks must not double-count or silently
  split cost.
- Platforms report usage unevenly, so not-reported
  labelling must be designed, not patched in.
- Freshness must be honest per figure, or the
  dashboard teaches the owner to trust stale numbers.

Watched (evidence that would reopen this record):

- First cost figure: measured from a record, or
  estimated and shown as exact?
- First platform reporting no usage: labelled not
  reported, or shown as zero?
- First stale status on the dashboard: age labelled,
  or presented as live?
- First proposal to rank, throttle, or reward agents
  by dashboard cost: returned to the owner, or
  smuggled in as display?
- First dashboard claim in product text: real-record
  evidence behind it, or ahead of it?

Live dashboard, cost attribution, freshness
labelling, and not-reported behaviour are NOT TESTED
until shown from real records. Device behaviour is
NOT TESTED.
