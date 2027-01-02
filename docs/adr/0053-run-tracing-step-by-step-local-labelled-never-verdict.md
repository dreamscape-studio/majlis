# ADR-0053: Run tracing step by step in the complete version — local trace of recorded steps, gaps labelled, never a verdict, governing design not yet demonstrated

- Status: accepted (governing)
- Decision date: 2026-12-23 (the app vision of that
  day puts all 239 buildable features of the 279-feature
  census inside the one complete version, 256 of 279;
  run tracing step by step is one of the buildable
  239)
- Record written: 2027-01-01 (fifty-third record
  under the `architecture_decision_records` rule in
  CONTRIBUTING.md; written retrospectively for an
  already-made decision, reconstructed from
  docs/APP-VISION.md and docs/FEATURE-CENSUS.md feature
  225 run tracing step by step — buildable for
  personal use, missing at the reference application,
  reference only and not adopted — not from memory
  alone, and it does not claim a formal debate took
  place. Before writing, every prior record body,
  ADR-0001 to ADR-0052, was searched in English and
  Arabic, whitespace-normalised, for this decision: no
  prior record governs run tracing in brief — the
  word trace appears only in an unrelated sense,
  losing work without a trace in ADR-0037 and
  ADR-0042, tracing in none, and step-by-step only
  as guided setup in ADR-0003 and ADR-0008, none of
  them a run trace —
  so this is not an elaboration and creates no second
  governing copy)
- Owner: Nero (DreamScape Studio)
- Scope: run tracing inside Majlis — a step-by-step
  record of one agent run the owner can open after
  the fact: steps taken, tool calls made, order and
  timing, and where the run stopped, computed and
  kept on the user's device from local records. Out
  of scope: the execution graph drawing of step
  relations (census feature 226, separate), the audit
  trail itself (ADR-0024), latency figures
  (ADR-0047), evaluation scores (ADR-0048), human
  labels (ADR-0049), any hosted tracing service or
  telemetry leaving the device, and any automatic
  action, permission, approval, or standing change
  triggered by a trace. Overlap declared, eight
  co-governing fragments enumerated for re-check on
  supersession: ADR-0024 per-tool permissions,
  budget, and audit — a trace shows the same tool
  actions the audit records, grants no permission,
  and never exposes a secret value a tool handled;
  ADR-0015 evidence before done — a trace is a
  record of recorded steps, a step never recorded is
  labelled not recorded and never shown as not
  taken, and a complete-looking trace is not proof
  the work was good; ADR-0047 latency metrics —
  step timing in a trace keeps its span-named,
  unrecorded-never-zero rule; ADR-0048 evaluation
  suites — a trace may feed an evaluation, the
  evaluated agent never grades its own trace;
  ADR-0049 human annotation — a trace may be queued
  for a human label, labelling approves nothing;
  ADR-0019 local-first — traces are computed and
  kept on the user's device, no telemetry is sent to
  a hosted service by the app; ADR-0028 one home —
  one trace surface per run, steps are not also
  governed from a second screen; ADR-0005 Simple
  and Pro — Simple gets a plain what-happened view,
  step detail is Pro, and neither hides a failed or
  unrecorded step.
- Staleness trigger: re-check this record at the
  first run trace opened, at the first trace with an
  unrecorded or partial step, at the first trace
  showing a tool call that handled a secret, at the
  first proposal to send traces or telemetry to a
  hosted service or another person, or at any
  proposal for a trace to act automatically —
  whichever comes first.
- Supersedes: none. Superseded by: none.

## Context

The vision's complete version includes every buildable
census feature, and the census marks feature 225,
run tracing step by step, buildable for personal use
and missing at the reference application. The census
lists tracing products beside the feature; under
ADR-0018 they are reference only, not adopted, and
no competitor tracing design, span model, or replay
design is taken from them. The neighbouring records answer different
questions: the audit trail (ADR-0024) records tool
actions for permission and accountability, latency
metrics (ADR-0047) roll up timing, evaluation
(ADR-0048) scores fixed test sets, and annotation
(ADR-0049) queues runs for a human label. None
answers "what did this one run actually do, step by
step, and where are the gaps in that record" — that
trace is this record's, and the execution graph of
feature 226 stays separate and undecided here.

The tree today does not demonstrate this. Measured
2027-01-01: 66 Dart files in tree/app/lib carry no
run-tracing code — trace hits are two generic
`stackTrace` error parameters, with no step, span,
or run-record logic behind either of them. This is
governing design, not demonstrated behaviour, and
product text must not claim run tracing until a
recorded trace is shown in evidence.

Limits declared, not discovered later. Traces are
computed and kept on the user's device from local
records; no telemetry leaves the device and no
hosted service watches the runs (ADR-0019). Every
trace shows the recorded steps in order; a step the
app never recorded is labelled not recorded, never
shown as not taken or as succeeded (ADR-0015). A
trace is a record to inspect, never a verdict on an
agent, and it acts on nothing by itself: it grants
no permission, approves nothing, and changes no
budget or standing (ADR-0024). And a trace never
exposes a secret value a tool handled; the step is
shown, the secret is not.

Design still owed, none invented here: which events
become steps, step identity and ordering across
agents, retention and size limits for traces, how a
trace links to its task card and audit entries, and
what Simple shows versus Pro.

## Alternatives considered

The alternatives below are shapes assessed against
those constraints; the record does not claim each was
formally debated.

1. **No trace, final message and audit only** —
   rejected: the complete version includes every
   buildable feature, and a wrong result with no
   step record cannot be diagnosed.
2. **Hosted tracing service watching the runs** —
   rejected: local-first; telemetry never leaves the
   device by the app itself (ADR-0019).
3. **Trace as proof of good work** — rejected: a
   trace is a record, never a verdict; evidence and
   review keep their own records (ADR-0015,
   ADR-0021).
4. **Record every internal event without limit** —
   rejected: unbounded traces bury the step that
   matters and grow without a retention rule;
   recorded steps are declared, not maximal.
5. **Local run tracing step by step on recorded
   steps: gaps labelled, secrets never shown, never
   a verdict** — chosen.

## Decision

Majlis carries run tracing step by step in the
complete version as one trace surface per run inside
the download, Simple getting a plain what-happened
view and step detail in Pro — with the recorded
limits, that traces are computed and kept on the
user's device from local records and no telemetry is
sent to a hosted service by the app, that every
trace shows the recorded steps in order, that a step
never recorded is labelled not recorded and never
shown as not taken or as succeeded, that a trace is
a record to inspect and never a verdict on an agent,
that a trace grants no permission, approves nothing,
and changes no budget or standing by itself, that a
trace never exposes a secret value a tool handled,
that this is governing design not yet demonstrated
in the tree (66 Dart files, no run-tracing code),
and that no run-tracing claim may appear in product
text until a recorded trace is shown in evidence
(owner: Nero, 2026-12-23).

## Consequences

Easier:

- A wrong or stalled result can be diagnosed from
  the steps actually recorded, not guessed.
- Gaps labelled not recorded make coverage honest
  instead of complete-looking.
- Local computation keeps tracing inside the
  local-first promise (ADR-0019).

Harder:

- Coverage must be honest: an unrecorded step shown
  as not taken would make absence look like proof.
- Traces that capture tool inputs risk exposing
  secrets unless redaction is designed first.
- Step records across agents and routes must order
  honestly or the trace misleads.

Watched (evidence that would reopen this record):

- First trace opened: recorded steps in order, or a
  summary dressed as a trace?
- First unrecorded step: labelled not recorded, or
  shown as not taken?
- First tool call handling a secret: step shown,
  secret hidden, or secret exposed?
- First proposal to send traces to a hosted
  service: refused under this record, or quietly
  applied?
- First trace cited as proof of good work: refused,
  or accepted?
- First run-tracing claim in product text:
  recorded-trace evidence behind it, or ahead of it?

Tracing, step recording, redaction, and retention
are NOT TESTED until a trace is recorded and shown.
Device behaviour is NOT TESTED.
