# ADR-0036: Swarm over a long list inside the complete version — many bounded workers, never unbounded, partial never complete, governing design not yet demonstrated

- Status: accepted (governing)
- Decision date: 2026-12-23 (the app vision of that
  day lists a swarm of workers over a long list
  among the 17 hard features inside the one complete
  version)
- Record written: 2027-01-01 (thirty-sixth record
  under the `architecture_decision_records` rule in
  CONTRIBUTING.md; written retrospectively for an
  already-made decision, so the context below is
  reconstructed from project records —
  docs/APP-VISION.md, docs/PROJECT-PLAN.md, and
  docs/FEATURE-CENSUS.md — not from memory alone,
  and it does not claim a formal debate took place.
  Before writing, every prior record body,
  ADR-0001 to ADR-0035, was searched for this
  decision: no prior record mentions a swarm, in
  English or Arabic, so no earlier record governs
  it in brief and this record is not an elaboration;
  the co-governing fragments below were found by
  that same body-level search and are enumerated so
  superseding any of them re-checks this record)
- Owner: Nero (DreamScape Studio)
- Scope: whether many workers can be set over one
  long list of similar items inside Majlis, and
  what bounds that fan-out. Out of scope: racing
  several agents on the same task and choosing the
  best (census feature 100) and splitting one task
  into parallel parts (census feature 101), which
  the census lists separately as buildable and this
  record does not decide; the numbered task card,
  owner, reviewer, and closure rules themselves
  (ADR-0021); agent-loop brakes and caps (ADR-0023);
  per-tool permissions and budgets (ADR-0024); and
  stopping one response (ADR-0032) or cutting off
  one agent (ADR-0033). Overlap declared: ADR-0021
  already requires an owner, a non-executor
  reviewer, one delivery, and closure only on
  evidence, so a swarm run is owned and reviewed
  work, never anonymous labour; ADR-0023 and
  ADR-0024 already bound loops, tool use, and
  budget, so fan-out inherits those brakes and
  permissions and cannot widen them by being many;
  ADR-0015 already requires evidence before done,
  so a finished count is a record, not proof each
  item is correct; ADR-0005 already puts depth
  behind Pro disclosure, so a swarm is Pro depth
  and Simple never needs it to run a team; ADR-0028
  already forbids duplicate functions, so the swarm
  is one home for list fan-out, not a second way to
  assign ordinary tasks; ADR-0033 already lets the
  owner cut off one agent immediately, and that
  reach is not weakened because the agent is one
  worker among many. Those seven are co-governing
  fragments, enumerated here so that superseding
  any of them re-checks this record too, and
  superseding this record re-checks all seven.
- Staleness trigger: re-check this record at the
  first swarm run in the app, at the first list
  fanned out to more than one worker, at the first
  item that fails inside a swarm, at the first
  swarm stopped or cut off mid-list, at the first
  worker-count or cost claim in product text, or at
  the first claim in product text that Majlis has a
  swarm — whichever comes first.
- Supersedes: none. Superseded by: none.

## Context

The vision counts the complete version at 256 of
279 census features: all 239 buildable features,
17 of the 38 hard features that need no hosted
server and no operating cost on the owner, 21 hard
features deferred with declared reasons, and 2
declared impossible and compensated. Among those
17 hard features inside the version, the vision
names a swarm of workers over a long list. The
census lists it as feature 102, swarm over a long
list, hard to build for personal use and missing
at the reference application; the reference
applications named there, including a claim of up
to 1000 workers, are reference only, not adopted:
no competitor's worker model, count, or execution
design is taken from them (ADR-0018), and no
worker count is claimed for Majlis by this record.

The recorded shape is bounded fan-out over similar
items: one long list, many workers each taking
items from it, progress visible as items settle.
But the bounds are the decision, not the fan-out.
A swarm run has an owner and a non-executor
reviewer and closes on evidence (ADR-0021); its
workers inherit the agent-loop brakes of ADR-0023
and the per-tool permissions and budgets of
ADR-0024 and cannot widen either by being many;
and a partial result is declared partial: items
that failed or never ran are named, never silently
dropped and never counted as done, in the same
spirit as the durable outbox never silently losing
a message (ADR-0013).

The limits are declared, not discovered later. The
vision names the swarm in one line among the 17
and specifies no worker-count limit, no item
identity or deduplication rule, no retry rule for
a failed item, no cost cap per run, no rule for
how review covers many items, and no behaviour
when a worker is cut off mid-item; the articulation
below is a 2027 formalisation constrained by the
fragments above, and none of it may be described
as demonstrated until a design is recorded,
implemented, and reviewed. And as of this record
the shipped tree implements none of it: searching
`tree/app/lib` Dart sources (66 files) finds no
swarm code, so the rule below is governing design,
not demonstrated behaviour, and product text must
not claim a swarm until it exists and is tested.

## Alternatives considered

The alternatives below are the shapes assessed
against those constraints; the record does not
claim each was formally debated.

1. **No swarm: long lists worked item by item in
   chat and task cards only** — rejected: the
   vision puts the swarm inside the complete
   version, and a long list held only in chat is
   the invisible-drift shape the task system
   already exists to end (ADR-0021).
2. **An unbounded swarm: as many workers as the
   platforms allow, no run owner or budget** —
   rejected: fan-out without brakes, permissions,
   or budget is exactly what ADR-0023 and ADR-0024
   forbid, multiplied; cost and tool use would
   grow with worker count and no one would own
   the result.
3. **Copy a competitor's swarm, including its
   worker-count claim** — rejected: closed
   products are ideas only and reuse is only under
   licence with source recorded before adoption
   (ADR-0018); the census reference is not adopted
   and its count is not Majlis evidence.
4. **Swarm over a long list as Pro depth: bounded
   workers under an owned, reviewed run, brakes
   and permissions inherited and never widened by
   fan-out, partial results declared partial with
   failed items named, and the undemonstrated state
   stated wherever the feature is described** — chosen.

## Decision

Majlis includes a swarm over a long list in the
complete version — many workers taking items from
one long list, offered as Pro depth under ADR-0005
so Simple never needs it to run a team — with the
recorded limits, that a swarm run is owned work
with a non-executor reviewer closing on evidence
and never anonymous labour (ADR-0021), that
workers inherit the agent-loop brakes of ADR-0023
and the per-tool permissions and budgets of
ADR-0024 and cannot widen either by being many,
that a finished count is a record and not proof
each item is correct (ADR-0015), that a partial
result is declared partial with failed and unrun
items named and never silently dropped or counted
as done, that cutting off one agent under ADR-0033
is not weakened because that agent is one worker
among many, that racing agents on one task and
splitting one task into parallel parts are separate
census features this record does not decide, that
no worker count is claimed and the vision specifies
no worker-count limit, item identity or
deduplication rule, failed-item retry rule, cost
cap per run, review coverage over many items, or
mid-item cut-off behaviour, so those remain design
still owed and may not be described as decided
until recorded and reviewed, and that the shipped
tree today contains no swarm, so this behaviour is
governing design and not demonstrated behaviour,
never claimed in product text until implemented
and tested, stated wherever a swarm is described
(owner: Nero, 2026-12-23).

## Consequences

Easier:

- A long list of similar items can be worked in
  parallel with progress visible as items settle,
  instead of one agent walking the list in chat.
- The run has one owner and one reviewer, so a
  thousand-item result still has a name on it and
  evidence behind its closure (ADR-0021).
- Pro users get fan-out depth while Simple stays
  a team they can run without a swarm (ADR-0005).

Harder:

- Fan-out multiplies cost, tool use, and failure
  modes together: brakes and budgets must bound
  the run as a whole, not only each worker, or
  many bounded workers still produce an unbounded
  bill (ADR-0023, ADR-0024).
- Partial failure is the normal case at list
  scale: failed and unrun items must stay named
  and retryable or declared, never absorbed into
  a green count.
- Review over many items needs a recorded rule —
  every item, a sample, or checks per item — or
  closure on evidence becomes closure on a count
  (ADR-0015), and product text must keep the
  undemonstrated state attached until a swarm
  exists and is tested.

Watched (evidence that would reopen this record):

- First swarm run: owned and reviewed as one run,
  or anonymous workers with no name on the result?
- First long list: brakes and budget bounding the
  run whole, or only each worker separately?
- First failed item: named and declared partial,
  or silently dropped inside a finished count?
- First worker cut off mid-item: item settled
  honestly, or lost between workers?
- First product text claiming a swarm or a worker
  count: backed by tested code in the tree, or
  corrected to governing design?

Whether many bounded workers can work one long
list with honest partial results and closure on
evidence is NOT TESTED until a swarm exists in the
tree and a real list runs through it. Device
behaviour is NOT TESTED.
