# ADR-0035: Visual workflow canvas with graph nodes and edges inside the complete version — a view and editor over numbered tasks, never a second execution truth, governing design not yet demonstrated

- Status: accepted (governing)
- Decision date: 2026-12-23 (the app vision of that
  day lists a visual workflow canvas and a graph
  workflow of nodes and edges among the 17 hard
  features inside the one complete version)
- Record written: 2027-01-01 (thirty-fifth record
  under the `architecture_decision_records` rule in
  CONTRIBUTING.md; written retrospectively for an
  already-made decision, so the context below is
  reconstructed from project records —
  docs/APP-VISION.md and docs/FEATURE-CENSUS.md —
  not from memory alone, and it does not claim a
  formal debate took place. Before writing, every
  prior record body, ADR-0001 to ADR-0034, was
  searched for this decision: no prior record
  mentions a workflow, a canvas, or graph nodes and
  edges, so no earlier record governs it in brief
  and this record is not an elaboration; the
  co-governing fragments below were found by that
  same body-level search and are enumerated so
  superseding any of them re-checks this record)
- Owner: Nero (DreamScape Studio)
- Scope: whether multi-step team work can be drawn
  and edited as a visual graph of steps and
  dependencies inside Majlis, and what that graph
  is allowed to mean. Out of scope: the numbered
  task card, owner, reviewer, and closure rules
  themselves (ADR-0021), agent-loop brakes and caps
  (ADR-0023), per-tool permissions and budgets
  (ADR-0024), stopping one response (ADR-0032) or
  cutting off one agent (ADR-0033), and any
  event-triggered, multi-day, durable-execution,
  checkpoint, or retry-step feature, which the
  census lists separately and this record does not
  decide. Overlap declared: ADR-0021 already makes
  the task card state the truth and any board its
  view, never the reverse, and the canvas is that
  rule applied to dependencies; ADR-0028 already
  forbids duplicate functions and crowded screens,
  so the canvas is one home for drawing a flow, not
  a second place to assign, approve, or close work;
  ADR-0005 already puts depth behind Pro disclosure,
  so the canvas is Pro depth and Simple never needs
  it to run a team; ADR-0015 already requires
  evidence before done, so a green node is a record,
  not proof; ADR-0023 and ADR-0024 already bound
  loops and tool use, so a drawn cycle or fan-out
  inherits those brakes and permissions and cannot
  widen them. Those six are co-governing
  fragments, enumerated here so that superseding
  any of them re-checks this record too, and
  superseding this record re-checks all six.
- Staleness trigger: re-check this record at the
  first workflow canvas or graph editor in the app,
  at the first workflow run started from a drawn
  graph, at the first node or edge that changes
  task state, at the first drawn cycle or fan-out,
  at the first workflow shared or exported, or at
  the first claim in product text that Majlis has a
  visual workflow canvas — whichever comes first.
- Supersedes: none. Superseded by: none.

## Context

The vision counts the complete version at 256 of
279 census features: all 239 buildable features,
17 of the 38 hard features that need no hosted
server and no operating cost on the owner, 21 hard
features deferred with declared reasons, and 2
declared impossible and compensated. Among those
17 hard features inside the version, the vision
names a visual workflow canvas and a graph workflow
of nodes and edges. The census lists them as two
separate hard features — feature 78, visual
workflow canvas, and feature 162, graph workflow
nodes and edges — each missing at the reference
application, and the reference is reference only,
not adopted: no competitor's canvas, node types, or
execution model is taken from it (ADR-0018).

The recorded shape is a drawing surface over the
team system that already governs the work. A node
is a step of team work and an edge is a dependency
between steps, drawn so the owner and leader can
see a multi-step flow whole instead of holding it
in chat. But the numbered task card remains the
truth (ADR-0021): assignment, reviewer, delivery,
and closure live on the card, and the canvas shows
and arranges that state rather than owning a second
copy of it. A node turning green records that its
card closed on evidence; the drawing itself proves
nothing (ADR-0015).

The limits are declared, not discovered later. The
vision names the canvas in one line among the 17
and specifies no node or edge types, no execution
engine, no rule for cycles, branches, or fan-out,
no versioning of a drawn flow, no sharing or export
format, and no accessibility route for a graph that
cannot be seen; the articulation below is a 2027
formalisation constrained by the fragments above,
and none of it may be described as demonstrated
until a design is recorded, implemented, and
reviewed. And as of this record the shipped tree
implements none of it: searching `tree/app/lib`
Dart sources (66 files) finds no workflow or canvas
code and no graph editor — the word "nodes" appears
only for keyboard focus nodes in the chat screen —
so the rule
below is governing design, not demonstrated
behaviour, and product text must not claim a visual
workflow canvas until it exists and is tested.

## Alternatives considered

The alternatives below are the shapes assessed
against those constraints; the record does not
claim each was formally debated.

1. **No canvas: flows described in chat and task
   cards only** — rejected: the vision puts the
   canvas inside the complete version, and a
   multi-step dependency flow held only in chat is
   the invisible-drift shape the task board already
   exists to end (ADR-0021).
2. **A canvas that is its own execution engine,
   separate from numbered tasks** — rejected: two
   execution truths would let a flow run work no
   card owns, with no reviewer and no evidence
   closure, against ADR-0021 and ADR-0015.
3. **Embed or copy a competitor's workflow builder**
   — rejected: closed products are ideas only and
   reuse is only under licence with source recorded
   before adoption (ADR-0018); the census reference
   is not adopted.
4. **Visual workflow canvas with graph nodes and
   edges as a Pro view and editor over numbered
   tasks: nodes are steps, edges are dependencies,
   card state stays the truth, brakes and
   permissions are inherited and never widened by
   drawing, and the undemonstrated state stated
   wherever the feature is described** — chosen.

## Decision

Majlis includes a visual workflow canvas in the
complete version — multi-step team work drawn as a
graph of nodes for steps and edges for dependencies,
edited as Pro depth under ADR-0005 so Simple never
needs it to run a team — with the recorded limits,
that the numbered task card remains the one truth
for assignment, reviewer, delivery, and closure and
the canvas is its view and arrangement, never a
second execution truth or a second place to assign,
approve, or close work (ADR-0021, ADR-0028), that a
completed-looking node is a record of a card closed
on evidence and not proof the work is correct
(ADR-0015), that drawn cycles, branches, and
fan-out inherit the agent-loop brakes of ADR-0023
and the per-tool permissions and budgets of
ADR-0024 and cannot widen either by being drawn,
that event-triggered runs, multi-day missions,
durable execution, checkpointing, and retrying a
failed step are separate census features this
record does not decide, that the vision specifies
no node or edge types, execution engine, cycle or
branch rules, flow versioning, sharing or export
format, or non-visual accessibility route, so those
remain design still owed and may not be described
as decided until recorded and reviewed, and that
the shipped tree today contains no workflow canvas
or graph editor, so this behaviour is governing
design and not demonstrated behaviour, never claimed
in product text until implemented and tested,
stated wherever a visual workflow canvas is
described (owner: Nero, 2026-12-23).

## Consequences

Easier:

- A multi-step flow can be seen whole: which step
  waits on which, where the bottleneck sits, and
  what a delay blocks, without reconstructing it
  from chat.
- Dependencies stop being tribal knowledge: the
  edge is drawn once and every agent reading the
  flow reads the same dependency.
- Pro users get graph depth while Simple stays a
  team they can run without drawing anything
  (ADR-0005).

Harder:

- The canvas and the card state must agree by
  construction, or the drawing becomes a second,
  lying truth — the exact failure ADR-0021 already
  names for the board.
- Cycles and fan-out must be designed against the
  brakes and budgets they inherit: a drawn loop
  that the brakes stop must stop visibly on the
  canvas too, never spin silently (ADR-0023).
- A graph needs a non-visual route — list or text
  form with the same dependencies — or the feature
  excludes anyone who cannot see the drawing, and
  product text must keep the undemonstrated state
  attached until the canvas exists and is tested.

Watched (evidence that would reopen this record):

- First canvas in the tree: a view over card state,
  or a second execution truth?
- First workflow run: every node owned by a
  numbered card with a reviewer, or work running
  that no card owns?
- First drawn cycle or fan-out: bounded visibly by
  the brakes and budgets, or widening them by being
  drawn?
- First green node: backed by a card closed on
  evidence, or coloured by the drawing alone?
- First product text claiming a visual workflow
  canvas: backed by tested code in the tree, or
  corrected to governing design?

Whether multi-step work can be drawn, edited, and
followed as a graph whose state never disagrees
with the numbered cards under it is NOT TESTED
until a canvas exists in the tree and a real flow
runs through it. Device behaviour is NOT TESTED.
