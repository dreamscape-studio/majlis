# ADR-0022: Busy-on-task status with an updatable ETA, progress pulses, and honest silence

- Status: accepted (governing)
- Decision date: 2026-12-23 (the vision and project plan of
  that day)
- Record written: 2027-01-01 (twenty-second record under the
  `architecture_decision_records` rule in CONTRIBUTING.md;
  written retrospectively for an already-made decision, so the
  context below is reconstructed from project records —
  docs/APP-VISION.md and docs/PROJECT-PLAN.md — not from
  memory alone, and it does not claim a formal debate took
  place)
- Owner: Nero (DreamScape Studio)
- Scope: how Majlis shows whether an agent is working —
  every agent carries a live status; while on a task the
  status is busy-on-task with an estimated time that the
  agent can update as the work changes, progress pulses
  while it runs, and an alert only after long silence with
  no update, at which point the state is shown as
  unconfirmed, never as disconnected. Out of scope: the
  scheduled check-ins and stored delivery that let agents
  work while the app is closed (ADR-0007), the numbered
  task card the status refers to (ADR-0021), approvals in
  the decision inbox (ADR-0010), and the navy-gold material
  the status chip is drawn in (ADR-0011) — this record is
  what the status means and how silence is read, not those
  mechanisms. Overlap declared: ADR-0007 already states
  this rule inside its app-closed decision, as one part of
  the compensation for platforms that cannot wake an agent
  instantly; this record is the governing home for status
  semantics themselves — live status generally, progress
  pulses, the silence threshold, and the tree state — and
  ADR-0007's statement stands as its compensation summary.
  Superseding either record requires re-checking the other,
  so the rule never survives silently in one after changing
  in the other.
- Staleness trigger: re-check this record at the first
  proposal to show a working agent as absent or offline
  because an estimate passed, at the first alert raised on
  a wrong estimate rather than on long silence, at the
  first status that claims a state no update supports, or
  at the first busy status with no way for the agent to
  update its estimate — whichever comes first.
- Supersedes: none. Superseded by: none.

## Context

The vision names busy-on-task status with an updatable
estimate as one of the parts that define the product, beside
the numbered task card, evidence delivery, and unified owner
identity. The reason is stated plainly: an agent deep in a
long task must not be counted absent while it is working.
The closed-device section gives the reading rules: the
estimate is indicative and updatable, a wrong estimate
raises no false alarm, an alert comes only after long
silence with no update, and the state then is unconfirmed,
not disconnected. The same status is one of the three parts of the declared
compensation for the impossible feature — instant wake
inside a closed platform that does not support it is
compensated by short scheduled check-ins, busy-on-task
status with an updatable estimate, and stored messages
(ADR-0007 covers the check-ins; this record covers the
status).

The project plan repeats the rule in its one-page product
definition — busy-on-task status with an updatable estimate,
so a worker is not counted absent while working — and makes
it a build block of its own: presence, busy status,
scheduling, and routing, whose definition of done is
busy-on-task status with an updatable estimate, progress
pulses, declared scheduled check-ins, a router that picks
the responder, agent-loop brakes, and an alert after long
silence only, with no false alarm. Its acceptance evidence
is equally concrete: an agent busy longer than its estimate
is not counted absent in a documented test, and an agent
loop stops at the brakes. The core feature list carries the
same shape: presence, busy-on-task status, scheduled
check-ins, and progress pulses, with a live team status
board above them.

The limits are declared, not discovered later. An estimate
is a statement by the agent, not a measurement: it can be
wrong in either direction, which is exactly why passing it
must never flip the status to absent and why the alert keys
on silence, not on the estimate. Silence itself is
ambiguous — a long task, a closed platform, and a dead
connection look the same from outside — so the honest label
after long silence is unconfirmed, and claiming disconnected
would be inventing a fact. And as of this record the status
in the shipped tree is a drawn chip, not a live signal: the
design layer defines an agent-state chip (working, thinking,
waiting, done) — an enum that cannot even represent
busy-on-task or unconfirmed — and the home screen shows
hardcoded chips with fixed labels, but no estimate field, no
progress pulse, and no agent-silence rule exist in the app
code yet, so the behaviour below is governing design, not
demonstrated behaviour.

## Alternatives considered

The alternatives below are the shapes assessed against those
constraints; the record does not claim each was formally debated.

1. **Online/offline presence only, like a chat app** —
   rejected: it cannot distinguish an agent working quietly
   on a long task from one that is gone, so a working agent
   reads as absent — the exact failure the vision names.
2. **A fixed estimate, with an alert when it passes** —
   rejected: estimates for real tasks are routinely wrong,
   so alerting on the estimate manufactures false alarms
   and trains the owner to ignore real ones; the vision
   keys the alert on long silence instead.
3. **Silence shown as disconnected** — rejected: silence
   does not prove disconnection on platforms that only
   check in on a schedule, and a false disconnected label
   breaks trust in every other status the app shows; the
   declared label is unconfirmed.
4. **No status at all; the owner asks in chat** — rejected:
   that is the chat-tool shape the product exists to
   replace, and it makes every long task look like absence
   until someone interrupts it to ask.
5. **Busy-on-task status with an estimate the agent can
   update, progress pulses while it runs, an alert only
   after long silence with no update, and the state then
   shown as unconfirmed, never disconnected** — chosen.

## Decision

Majlis shows every agent with a live status, and while an
agent is on a task that status is busy-on-task carrying an
estimated time the agent can update as the work changes,
with progress pulses while it runs; passing the estimate
never marks the agent absent and raises no alarm, an alert
comes only after long silence with no update, and the state
is then shown as unconfirmed and never as disconnected —
with the recorded limits, that an estimate is the agent's
statement and not a measurement, that silence is ambiguous
between a long task, a closed platform, and a dead
connection so unconfirmed is the strongest honest label, and
that the shipped tree today draws hardcoded state chips
whose enum cannot represent busy-on-task or unconfirmed and
has no estimate field, progress pulse, or agent-silence
rule yet, so this behaviour is governing design and not
demonstrated behaviour, stated wherever agent status is
described (owner: Nero, 2026-12-23).

## Consequences

Easier:

- The owner can leave a long task alone: busy with a moving
  estimate reads as working, not as absence, so nobody has
  to interrupt an agent to ask whether it is alive.
- Alerts mean something: because a wrong estimate never
  raises one, an alert after long silence is worth acting
  on instead of being one more false alarm to dismiss.
- Every status label stays defensible: the app only claims
  what an update supports, and says unconfirmed when it
  does not know.

Harder:

- Agents must actually send updates — an estimate at task
  start, a revision when it slips, pulses while running —
  and a platform that cannot report mid-task gets a weaker
  status, which must be declared rather than papered over.
- The silence threshold is a tuning decision with no free
  answer: too short and long tasks false-alarm, too long
  and a genuinely dead agent hides behind unconfirmed.
- Status, task state, and delivery must agree by
  construction, or the board shows busy on a task that
  already closed, or done on one still running.

Watched (evidence that would reopen this record):

- First agent busy longer than its estimate: still shown
  busy in a documented test, or flipped to absent?
- First alert raised: was it long silence with no update,
  or merely a passed estimate?
- First long silence: labelled unconfirmed, or did any
  surface claim disconnected without evidence?
- Pulse reality: do progress pulses arrive from real
  connected agents, or only from agents on open platforms?
- Threshold reality: measured false-alarm and missed-death
  rates at the chosen silence threshold, or a guessed one?

Whether agents update estimates honestly, whether the
silence threshold separates long tasks from dead agents in
practice, and whether owners trust unconfirmed instead of
reading it as broken are NOT TESTED until status is a live
signal from real connected agents on a real device. Device
behaviour is NOT TESTED.
