# ADR-0054: Execution graph of step relations in the complete version — local drawing of recorded relations, gaps labelled, never a verdict, governing design not yet demonstrated

- Status: accepted (governing)
- Decision date: 2026-12-23 (the app vision of that
  day puts all 239 buildable features of the 279-feature
  census inside the one complete version, 256 of 279;
  an execution graph of step relations is one of the
  buildable 239)
- Record written: 2027-01-01 (fifty-fourth record
  under the `architecture_decision_records` rule in
  CONTRIBUTING.md; written retrospectively for an
  already-made decision, reconstructed from
  docs/APP-VISION.md and docs/FEATURE-CENSUS.md feature
  226 execution graph — buildable for personal use,
  missing at the reference application, reference only
  and not adopted — not from memory alone, and it does
  not claim a formal debate took place. Before writing,
  every prior record body, ADR-0001 to ADR-0053, was
  searched in English and Arabic, whitespace-normalised,
  for this decision: no prior record governs an
  execution graph in brief — the phrase appears only in
  ADR-0053, twice, each time declaring the execution
  graph separate and undecided there, and graph in
  ADR-0035 is the planned workflow canvas of nodes and
  edges, not the relations of steps that actually ran —
  so this is not an elaboration and creates no second
  governing copy)
- Owner: Nero (DreamScape Studio)
- Scope: the execution graph inside Majlis — a drawing
  of how the recorded steps of one agent run relate:
  which step led to which, branches, joins, retries,
  and where the run stopped, computed and kept on the
  user's device from local records. Out of scope: the
  planned workflow canvas drawn before a run
  (ADR-0035), the step-by-step trace list itself
  (ADR-0053), the audit trail (ADR-0024), latency
  figures (ADR-0047), evaluation scores (ADR-0048),
  any hosted graph or telemetry service, and any
  automatic action, permission, approval, or standing
  change triggered by a graph. Overlap declared, eight
  co-governing fragments enumerated for re-check on
  supersession: ADR-0053 run tracing — the graph draws
  relations between the same recorded steps the trace
  lists, and a step never recorded is labelled not
  recorded in the graph too, never drawn as a clean
  join; ADR-0035 workflow canvas — the canvas is the
  plan drawn before work, this graph is what actually
  ran, and neither is edited into the other;
  ADR-0015 evidence before done — a tidy graph is a
  record of recorded relations, not proof the work was
  good, and a missing relation is labelled unknown,
  never drawn as no relation; ADR-0024 per-tool
  permissions, budget, and audit — the graph shows the
  same tool actions the audit records, grants no
  permission, and never exposes a secret value a tool
  handled; ADR-0047 latency metrics — timing shown on
  a node or edge keeps its span-named,
  unrecorded-never-zero rule; ADR-0019 local-first —
  graphs are computed and kept on the user's device, no
  telemetry is sent to a hosted service by the app;
  ADR-0028 one home — one execution-graph surface per
  run, relations are not also governed from a second
  screen; ADR-0005 Simple and Pro — Simple gets a plain
  what-led-to-what view, the full graph is Pro, and
  neither hides a failed, retried, or unrecorded step.
- Staleness trigger: re-check this record at the first
  execution graph drawn, at the first graph with an
  unknown or unrecorded relation, at the first graph
  showing a tool call that handled a secret, at the
  first proposal to merge the graph with the planned
  workflow canvas, at the first proposal to send graphs
  or telemetry to a hosted service or another person,
  or at any proposal for a graph to act automatically —
  whichever comes first.
- Supersedes: none. Superseded by: none.

## Context

The vision's complete version includes every buildable
census feature, and the census marks feature 226,
execution graph, buildable for personal use and missing
at the reference application. The census lists graph
products beside the feature; under ADR-0018 they are
reference only, not adopted, and no competitor graph
design, node model, or layout is taken from them. The
neighbouring records answer different questions: the
trace (ADR-0053) lists one run's steps in order, the
workflow canvas (ADR-0035) draws planned dependencies
before work starts, and the audit trail (ADR-0024)
records tool actions for accountability. None answers
"how did this run's steps actually relate — what
branched, what joined, what retried, and where is that
relation unknown" — that drawing is this record's.

The tree today does not demonstrate this. Measured
2027-01-01: 66 Dart files in tree/app/lib carry no
execution-graph code — no execution graph, node, or
edge logic for run steps exists behind any name. This
is governing design, not demonstrated behaviour, and
product text must not claim an execution graph until a
recorded graph is shown in evidence.

Limits declared, not discovered later. Graphs are
computed and kept on the user's device from local
records; no telemetry leaves the device and no hosted
service watches the runs (ADR-0019). Every graph draws
only recorded relations; a relation the app never
recorded is labelled unknown, never drawn as no
relation or as a clean join (ADR-0015). A graph is a
record to inspect, never a verdict on an agent, and it
acts on nothing by itself: it grants no permission,
approves nothing, and changes no budget or standing
(ADR-0024). And a graph never exposes a secret value a
tool handled; the node is shown, the secret is not.

Design still owed, none invented here: which recorded
events become nodes, which relations become edges,
branch, join, and retry identity across agents, layout
and non-visual access to the same relations, retention
and size limits, how a graph links to its trace, task
card, and audit entries, and what Simple shows versus
Pro.

## Alternatives considered

The alternatives below are shapes assessed against
those constraints; the record does not claim each was
formally debated.

1. **No graph, trace list only** — rejected: the
   complete version includes every buildable feature,
   and branching or retrying runs cannot be read from a
   flat list alone.
2. **Reuse the planned workflow canvas as the graph** —
   rejected: plan and actuality are different records;
   editing one into the other would rewrite what was
   planned or what ran (ADR-0035).
3. **Hosted graph service watching the runs** —
   rejected: local-first; telemetry never leaves the
   device by the app itself (ADR-0019).
4. **Graph as proof of good work** — rejected: a graph
   is a record, never a verdict; evidence and review
   keep their own records (ADR-0015, ADR-0021).
5. **Local execution graph of recorded step relations:
   unknown relations labelled, secrets never shown,
   never a verdict** — chosen.

## Decision

Majlis carries an execution graph of step relations in
the complete version as one execution-graph surface per
run inside the download, Simple getting a plain
what-led-to-what view and the full graph in Pro — with
the recorded limits, that graphs are computed and kept
on the user's device from local records and no
telemetry is sent to a hosted service by the app, that
every graph draws only recorded relations, that a
relation never recorded is labelled unknown and never
drawn as no relation or as a clean join, that the
graph is what actually ran and is never edited into
the planned workflow canvas or the canvas into it, that
a graph is a record to inspect and never a verdict on
an agent, that a graph grants no permission, approves
nothing, and changes no budget or standing by itself,
that a graph never exposes a secret value a tool
handled, that this is governing design not yet
demonstrated in the tree (66 Dart files, no
execution-graph code), and that no execution-graph
claim may appear in product text until a recorded graph
is shown in evidence (owner: Nero, 2026-12-23).

## Consequences

Easier:

- Branching, joining, and retrying runs can be read at
  a glance instead of reconstructed from a flat list.
- Unknown relations labelled unknown make coverage
  honest instead of complete-looking.
- Local computation keeps the graph inside the
  local-first promise (ADR-0019).

Harder:

- Coverage must be honest: an unknown relation drawn
  as no relation would make absence look like proof.
- Plan and actuality must stay visibly distinct, or
  the graph quietly becomes the canvas (ADR-0035).
- Relations across agents and routes must be recorded
  honestly or the drawing misleads.

Watched (evidence that would reopen this record):

- First graph drawn: recorded relations, or a plan
  dressed as what ran?
- First unknown relation: labelled unknown, or drawn
  as no relation?
- First tool call handling a secret: node shown,
  secret hidden, or secret exposed?
- First proposal to merge graph and canvas: refused
  under this record, or quietly applied?
- First graph cited as proof of good work: refused,
  or accepted?
- First execution-graph claim in product text:
  recorded-graph evidence behind it, or ahead of it?

Graph drawing, relation recording, redaction, and
retention are NOT TESTED until a graph is recorded and
shown. Device behaviour is NOT TESTED.
