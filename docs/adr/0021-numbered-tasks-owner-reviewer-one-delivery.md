# ADR-0021: Numbered tasks with an owner and a non-executor reviewer, one delivery, closure only on evidence

- Status: accepted (governing)
- Decision date: 2026-12-23 (the vision and project plan of
  that day)
- Record written: 2027-01-01 (twenty-first record under the
  `architecture_decision_records` rule in CONTRIBUTING.md;
  written retrospectively for an already-made decision, so the
  context below is reconstructed from project records —
  docs/APP-VISION.md and docs/PROJECT-PLAN.md — not from
  memory alone, and it does not claim a formal debate took
  place)
- Owner: Nero (DreamScape Studio)
- Scope: how work is represented and closed inside Majlis —
  every unit of team work is a numbered task with a card
  naming its owner, a reviewer who is not the executor, the
  files or scope it owns, its dependencies, and how it is
  verified; tasks are shown on a status board; delivery is
  one unified delivery of file, evidence, and explicit
  NOT TESTED; a task closes only on evidence, never twice,
  and the next task opens immediately after closure.
  Out of scope: written delegation boundaries and owner-only
  decisions (ADR-0014), the evidence discipline and gates
  that judge a delivery (ADR-0015), approvals in the decision
  inbox (ADR-0010), busy status and scheduled check-ins
  (ADR-0007), and shared versus private knowledge
  (ADR-0020) — this record is the task object and its
  lifecycle, not those mechanisms.
- Staleness trigger: re-check this record at the first
  proposal to let work live only in chat without a numbered
  card, at the first task closed without evidence or closed
  twice, at the first delivery accepted from its executor's
  summary alone, or at the first board that shows a status
  the underlying task state does not support — whichever
  comes first.
- Supersedes: none. Superseded by: none.

## Context

The vision defines the product by its difference from chat
tools: a complete team-management system built into the app
itself, not just chat. Its named parts are a numbered task
card with an owner and a non-executor reviewer, busy-on-task
status, and evidence delivery with explicit NOT TESTED. The
tasks-and-knowledge section adds the shape: large independent
tasks with single-owner files and a reviewer named from
assignment, a task board with status columns and a card per
task carrying number, owner, required files, dependencies,
and verification, and one unified delivery — file, evidence,
and what was not tested — with no closure except on evidence
and no double closure.

The project plan repeats the same rule as the rule of every
work block: a large independent numbered task, one owner for
its files, a non-executor reviewer named from assignment, a
definition of done written before building, delivery with
file, evidence, and explicit NOT TESTED, closure on evidence
only, no double closure, and the newest decision first when a
decision changes. Its tasks block makes the acceptance test
concrete: one complete task cycle, from assignment to closure
on evidence, inside the app itself, documented with
screenshots. Its team discipline adds that closure opens the
next task immediately, so the queue never idles waiting to be
told.

The limits are declared, not discovered later. A card is a
record, not proof: numbering, ownership, and a board column
do not make the work correct, which is why the reviewer is
never the executor and closure needs evidence rather than a
status move (ADR-0015). The board can also lie by lag — a
column is only as true as the task state under it — so the
card state is the truth and the board is its view, never the
reverse. And as of this record the task board itself is not
yet in the shipped tree: no task feature directory exists
under the app's features, so the lifecycle below is governing
design, not demonstrated behaviour.

## Alternatives considered

The alternatives below are the shapes assessed against those
constraints; the record does not claim each was formally debated.

1. **Work lives in chat, tasks are messages** — rejected:
   chat scrollback has no owner, no reviewer, no closure
   state, and no way to tell done from merely discussed;
   that is exactly the competitor shape the vision rejects.
2. **Tasks without a named reviewer, owner self-closes** —
   rejected: the executor judging their own delivery is how
   false-green work closes; the vision and plan both name a
   non-executor reviewer from assignment.
3. **A board whose columns are the state, moved by hand** —
   rejected: a hand-moved column can claim done with no
   delivery behind it; closure must follow evidence, and the
   board must be a view of card state, not a second truth.
4. **Many small deliveries and partial closures per task** —
   rejected: the plan requires one unified delivery — file,
   evidence, NOT TESTED, remaining limit — and no double
   closure; partial closures make the remaining work
   invisible and let the same task close twice.
5. **Numbered task card with owner, non-executor reviewer,
   owned files, dependencies, and verification; status board
   as a view of card state; one unified delivery; closure
   only on evidence, never twice, next task opened
   immediately** — chosen.

## Decision

Majlis represents team work as numbered tasks, each with a
card naming one owner, a reviewer who is not the executor
named from assignment, the files or scope the owner alone
writes, its dependencies, and how completion is verified,
shown on a status board that is a view of card state and
never a second truth; delivery is one unified delivery of
file, evidence, explicit NOT TESTED, and the remaining
limit, a task closes only on evidence judged by its
reviewer and never closes twice, and closure opens the next
task immediately — with the recorded limits, that a card and
a board column are records and not proof the work is
correct, that the board can lag the state under it, and that
the task board is not yet in the shipped tree, so this
lifecycle is governing design and not demonstrated
behaviour, stated wherever the task system is described
(owner: Nero, 2026-12-23).

## Consequences

Easier:

- Anyone can see, from the board alone, what is being done,
  by whom, who will judge it, and what it waits on — without
  reading every chat.
- Closure means one thing everywhere: evidence judged by a
  non-executor, so done is comparable across agents and
  tasks.
- The next task opening at closure keeps the queue moving
  without the owner having to prompt each step.

Harder:

- Every unit of work needs a card before it starts, which is
  friction chat-only work does not have, and small fixes must
  still be bounded rather than waved through.
- The board, the card state, and the delivery record must be
  kept in agreement by construction, or the board becomes a
  second, lying truth.
- Reviewer capacity becomes the visible bottleneck: tasks
  can finish faster than they can be judged, and that queue
  must be shown honestly instead of hidden by self-closure.

Watched (evidence that would reopen this record):

- First task closed without evidence, or closed twice:
  treated as a lifecycle defect with a regression check, or
  explained away?
- First delivery accepted from the executor's summary alone:
  reviewer judgement bypassed, or evidence actually read?
- Board reality: does every column match the card state
  under it, tested, or can a card sit in done with no
  delivery behind it?
- Queue reality: does closure open the next task
  immediately in the app, or does work idle until prompted?
- Card reality: can a user run one complete task cycle,
  assignment to closure on evidence, inside the app itself?

Whether users run real work through numbered cards, whether
the board stays truthful under concurrent agents, and
whether reviewer capacity keeps up are NOT TESTED until the
task board exists in the tree and a real team closes real
tasks through it on a real device. Device behaviour is
NOT TESTED.
