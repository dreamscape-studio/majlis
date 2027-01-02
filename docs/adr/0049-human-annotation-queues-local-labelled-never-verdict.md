# ADR-0049: Human annotation queues in the complete version — runs queued for a human label on the user's device, labels measured and shown with who labelled what, never a verdict, governing design not yet demonstrated

- Status: accepted (governing)
- Decision date: 2026-12-23 (the app vision of that
  day puts all 239 buildable features of the 279-feature
  census inside the one complete version, 256 of 279;
  human annotation queues is one of the buildable 239)
- Record written: 2027-01-01 (forty-ninth record
  under the `architecture_decision_records` rule in
  CONTRIBUTING.md; written retrospectively for an
  already-made decision, reconstructed from
  docs/APP-VISION.md and docs/FEATURE-CENSUS.md feature
  230 human annotation queues — buildable for
  personal use, missing at the reference application,
  reference only and not adopted — not from memory
  alone, and it does not claim a formal debate took
  place. Before writing, every prior record body,
  ADR-0001 to ADR-0048, was searched in English and
  Arabic for this decision: no prior record governs
  human annotation queues in brief — ADR-0040,
  ADR-0045, ADR-0046, ADR-0047, and ADR-0048 each
  mention census feature 230 only as out of scope,
  a separate feature — so this is not an
  elaboration and creates no second governing copy)
- Owner: Nero (DreamScape Studio)
- Scope: human annotation queues inside Majlis — named
  queues of agent runs or outputs waiting for a human
  label, judgement, or correction, kept on the user's
  device, worked by the owner or a human the owner
  names, with each label recorded beside who gave it
  and what it covered. Out of scope: evaluation
  suites and datasets (ADR-0048), drift detection
  (ADR-0040), latency metrics (ADR-0047), weekly team
  metrics (ADR-0046), the live dashboard (ADR-0045),
  configuration change log (census feature 234),
  audit log export (235), production monitoring
  alerts (236), any hosted annotation service or
  crowd-labelling marketplace, and any automatic
  reward, punishment, permission, or budget change
  from a label. Overlap declared, nine co-governing
  fragments enumerated for re-check on supersession:
  ADR-0048 evaluation suites — labels may feed a
  suite as expected outcomes only by the owner's
  explicit act, never silently, and a label is not a
  suite score; ADR-0015 evidence before done — a
  label is measured evidence about the run labelled,
  never a claim about runs nobody labelled, and
  unlabelled items are labelled unlabelled, never
  counted as good; ADR-0021 numbered tasks — working
  a queue is owned work with a delivery, and the
  agent whose run is labelled never labels its own
  run; ADR-0010 decision inbox — an annotation queue
  is not a second approval inbox, labelling approves
  nothing and resolves no decision; ADR-0024 per-tool
  permissions and audit — queueing, viewing, and
  exporting labels are permitted, audited actions and
  a label changes no permission or budget by itself;
  ADR-0019 local-first — queues, runs, and labels
  live on the user's device and none is sent to a
  hosted service; ADR-0020 shared and private
  knowledge — a queue built from private material
  stays private and is never silently shared with
  the team or another owner; ADR-0028 one home — one
  annotation surface, queues are not also governed
  from a second screen; ADR-0005 Simple and Pro —
  Simple shows the plain queue and label, queue depth
  is Pro, and neither hides an unlabelled backlog.
- Staleness trigger: re-check this record at the first
  queue shown, at the first label given by anyone
  other than the owner, at the first proposal to send
  runs or labels anywhere outside the user's device,
  at the first label folded into an evaluation suite,
  or at any proposal to rank, reward, or throttle an
  agent from labels — whichever comes first.
- Supersedes: none. Superseded by: none.

## Context

The vision's complete version includes every buildable
census feature, and the census marks feature 230,
human annotation queues, buildable for personal
use and missing at the reference application. The
census names hosted annotation products as reference
only, not adopted, and no competitor queue design,
label taxonomy, or dashboard design is taken from
them (ADR-0018). The neighbouring records answer
different questions: evaluation suites (ADR-0048)
re-run fixed cases, drift detection (ADR-0040) flags
a slide in reviewed work, and the dashboard and
weekly metrics (ADR-0045, ADR-0046) show what is
happening and what finished. None answers "which of
these real runs has a human actually judged, and what
did they say" — that queue is this record's, and the
five neighbours named above expressly left it
undecided.

The tree today does not demonstrate this. Measured
2027-01-01: 66 Dart files in tree/app/lib carry no
annotation-queue code and no label store. This is
governing design, not demonstrated behaviour, and
product text must not claim human annotation queues
until a queue is worked and its recorded labels shown
in evidence.

Limits declared, not discovered later. A label is a
claim about the run labelled: every label names who
gave it, when, and what it covered, and items not
labelled are labelled unlabelled, never counted as
good and never silently dropped from the queue count
(ADR-0015). A label changed later is a new label:
the earlier label stays in the record, declared
superseded, never overwritten as if it never stood.
The agent whose run is queued never labels its own
run and never edits a human label on it (ADR-0021).
Labelling is judgement, not approval: it resolves no
decision in the decision inbox and approves no
pending action (ADR-0010). And a label is visibility,
not a verdict: it ranks no agent, changes no
permission, budget, or standing by itself, and any
consequence stays the owner's decision (ADR-0024,
ADR-0040's flag rule applied to labels).

Design still owed, none invented here: the label and
correction format, how runs enter a queue and in what
order, who besides the owner may label and under what
grant, disagreement between two human labels on one
run, retention of labelled and unlabelled items, and
what Simple shows versus Pro.

## Alternatives considered

The alternatives below are shapes assessed against
those constraints; the record does not claim each was
formally debated.

1. **No annotation queues, owner judges runs in chat
   and reviewed work alone** — rejected: the
   complete version includes every buildable feature,
   and chat judgement leaves no queue showing which
   runs nobody has judged yet.
2. **Hosted annotation service or crowd labellers
   holding runs and labels** — rejected: local-first;
   runs and labels never leave the user's device
   (ADR-0019).
3. **Agent labels its own runs, or edits human labels
   to match its account** — rejected: the labelled
   agent never reviews its own work, and a queue it
   can rewrite measures nothing (ADR-0021, ADR-0015).
4. **Labels rank, reward, or throttle agents
   automatically** — rejected: showing a label is
   visibility, not a verdict; permission and budget
   changes stay the owner's per-tool decision
   (ADR-0024).
5. **Annotation queues on the user's device: labeller
   named, unlabelled labelled, nothing sent
   anywhere** — chosen.

## Decision

Majlis carries human annotation queues in the
complete version as one annotation surface inside the
download, queues, runs, and labels kept on the user's
device and worked by the owner or a human the owner
names, Simple showing the plain queue and label and
queue depth in Pro — with the recorded limits, that
every label names who gave it and what it covered
and items not labelled are labelled unlabelled and
never counted as good or dropped from the queue
count, that a changed label supersedes the earlier
label in the record and never overwrites it, that
the agent whose run is queued never labels its own
run or edits a human label on it, that labelling
approves nothing and resolves no decision, that
showing a label changes no permission, budget, or
standing and ranks no agent, that no run or label
leaves the user's device, that this is governing
design not yet demonstrated in the tree (66 Dart
files, no annotation-queue code), and that no
human-annotation-queues claim may appear in product
text until a worked queue and its recorded labels are
shown in evidence (owner: Nero, 2026-12-23).

## Consequences

Easier:

- The owner sees which real runs a human has judged
  and which still wait, instead of guessing.
- Labeller and coverage naming keep one person's
  label from being read as everyone's verdict.
- Local queues and labels keep private material
  private (ADR-0019, ADR-0020).

Harder:

- Labelling is real human time; a neglected queue
  manufactures a backlog, not quality.
- Two humans can disagree on one run, so disagreement
  must be designed for, not averaged away.
- Queues built from private material need the
  shared/private boundary kept in the interface.

Watched (evidence that would reopen this record):

- First queue shown: unlabelled items labelled, or a
  bare labelled count?
- First changed label: earlier label kept and
  declared superseded, or overwritten?
- First run by the labelled agent: labelled by a
  human hand, or self-labelled?
- First label by someone other than the owner: named
  grant behind it, or silent access?
- First proposal to rank, reward, or throttle from
  labels: returned to the owner, or smuggled in as
  display?
- First human-annotation-queues claim in product
  text: recorded-label evidence behind it, or ahead
  of it?

Queue working, unlabelled labelling, label
supersession, and private-queue handling are NOT
TESTED until a queue is worked and its labels shown.
Device behaviour is NOT TESTED.
