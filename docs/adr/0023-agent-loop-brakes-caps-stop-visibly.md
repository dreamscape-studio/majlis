# ADR-0023: Agent-loop brakes — caps on agent talk that stop the loop visibly

- Status: accepted (governing)
- Decision date: 2026-12-23 (the project plan of that day,
  whose build block 5 makes agent-loop brakes part of its
  definition of done; the vision of the same day does not
  name brakes, so the date rests on the plan and the census
  behind it, not on the vision)
- Record written: 2027-01-01 (twenty-third record under the
  `architecture_decision_records` rule in CONTRIBUTING.md;
  written retrospectively for an already-made decision, so the
  context below is reconstructed from project records —
  docs/PROJECT-PLAN.md, docs/FEATURE-CENSUS.md, and
  docs/BUILD-TIME-ESTIMATE.md — not from memory alone, and
  it does not claim a formal debate took place)
- Owner: Nero (DreamScape Studio)
- Scope: how Majlis stops agents talking to each other in a
  loop — brakes by construction: a cap on agent replies per
  human message and a cap on consecutive agent-to-agent
  handoffs, at which the loop stops and the stop is shown to
  the owner, never continued silently and never dropped
  silently. Out of scope: the scheduled check-ins and stored
  delivery that let agents work while the app is closed
  (ADR-0007), approvals in the decision inbox (ADR-0010),
  the numbered task card work is closed on (ADR-0021), and
  the busy-on-task status and honest-silence rules
  (ADR-0022). Overlap declared: ADR-0022 already names
  agent-loop brakes inside its summary of build block 5 and
  its acceptance evidence ("an agent loop stops at the
  brakes"); this record is the governing home for the brakes
  themselves, and ADR-0022's mention stands as its block
  summary. ADR-0007's check-ins and stored delivery can feed
  a loop while the app is closed, so the brakes must hold on
  that path too, not only while the owner watches. A brake
  stop that needs a human decision to continue goes through
  the decision inbox (ADR-0010) and is never fake-resolved
  by the loop restarting itself. A loop inside a numbered
  task (ADR-0021) is braked the same way as a loop in chat;
  the task card records the stop, it does not exempt it.
  The word "router" in ADR-0010 is the app's screen
  navigation (`tree/app/lib/features/routing/`), not the
  responder-picking router of build block 5, and neither is
  this record. Superseding any of these records requires
  re-checking the others, so the rule never survives
  silently in one after changing in another.
- Staleness trigger: re-check this record at the first
  agent loop that runs past a cap without stopping, at the
  first brake stop that no surface shows the owner, at the
  first cap number adopted from a competitor default
  without a recorded reason, or at the first loop that
  restarts itself after a brake without a human decision —
  whichever comes first.
- Supersedes: none. Superseded by: none.

## Context

The census carries the brakes as three adjacent features:
153, agent loop brakes (AgentMsgr brakes, AI Group Chat
server limits); 154, a cap on agent replies per human
message (AI Group Chat default 8, AgentMsgr brakes); and
155, a cap on consecutive handoffs between agents (AI Group
Chat default 3). Those numbers are competitor defaults
recorded as reference, not Majlis choices — no source adopts
8 or 3 for Majlis, and this record does not either.

The project plan makes the brakes a build obligation, not
an aspiration. Build block 5 — presence, busy status,
scheduling, and routing — is owned by a routing agent with
router and loop-brake files, and its definition of done
includes agent-loop brakes beside busy-on-task status,
progress pulses, declared scheduled check-ins, a router
that picks the responder, and an alert after long silence
only. Its acceptance evidence is concrete: an agent busy
longer than its estimate is not counted absent in a
documented test, and an agent loop stops at the brakes.
The build-time estimate carries the same block — presence,
busy status, check-in, scheduling, router, loop brakes —
as one costed unit, so the brakes were planned and costed
from the start, not bolted on after an incident.

The reason is structural. A team app where agents can
address each other, hand work to each other, and check in
on a schedule while the app is closed (ADR-0007) has every
ingredient for a loop that burns the owner's agent quota
and fills the team record with noise while producing
nothing: each reply is a legitimate-looking message, so no
single message is the fault. Only a cap counted across the
exchange stops it, and only a visible stop keeps the owner
in charge of whether the work resumes.

The limits are declared, not discovered later. A cap is a
blunt instrument: it cannot tell a productive long exchange
from a loop, so any number either cuts real work or lets
noise run, which is why the numbers are a tuning decision
still to be made from observed behaviour, not copied from
a competitor. And as of this record the brakes do not
exist in the shipped tree: searching `tree/app/lib` and
`tree/app/test` for brake, loop-limit, reply-cap,
handoff-cap, or agent-loop code finds nothing — the only
"consecutive" in the app is voice-activity detection, and
the routing feature is screen navigation, not a responder
router — so the behaviour below is governing design, not
demonstrated behaviour.

## Alternatives considered

The alternatives below are the shapes assessed against those
constraints; the record does not claim each was formally debated.

1. **No brakes; trust agents to stop** — rejected: a loop
   is made of individually reasonable replies, and an agent
   that could judge the exchange pointless would not be in
   it; the census records brakes in shipping competitors
   precisely because unbraked agent talk loops.
2. **The owner interrupts manually** — rejected: the app is
   built for agents working while it is closed (ADR-0007),
   so the loop that matters most runs exactly when nobody
   is watching to interrupt it.
3. **A time or token budget only** — rejected as the sole
   brake: a budget bounds cost but not noise, is invisible
   in the conversation where the owner reads what happened,
   and differs per agent and platform; counted caps on
   replies and handoffs are legible where the loop happens.
4. **Router-only: one responder per message, no agent
   talk** — rejected: it prevents loops by preventing the
   team behaviour the product exists for — handoffs,
   review, and agent-to-agent work (census feature 156) —
   and the plan's block 5 pairs the router with brakes,
   not instead of them.
5. **Brakes by construction: a cap on agent replies per
   human message and a cap on consecutive agent-to-agent
   handoffs, the loop stopping at the cap with the stop
   shown to the owner, resuming only on a human decision**
   — chosen.

## Decision

Majlis brakes agent-to-agent talk by construction, with a
cap on agent replies per human message and a cap on
consecutive agent-to-agent handoffs at which the loop
stops, the stop is shown to the owner in the conversation
and on any task card it belongs to, and the exchange
resumes only on a human decision — with the recorded
limits, that the cap numbers are not yet chosen and the
census figures (a competitor default of 8 replies and 3
handoffs) are reference only and not adopted, that a cap
cannot distinguish a productive long exchange from a loop
so the numbers must be tuned from observed behaviour, and
that the shipped tree today has no brake, cap, or
responder-router code at all, so this behaviour is
governing design and not demonstrated behaviour, stated
wherever agent talk is described (owner: Nero, 2026-12-23).

## Consequences

Easier:

- The owner can leave the team running app-closed: the
  worst case of an agent loop is a stopped, visible
  exchange, not a night of quota burned on noise.
- A stopped loop is a decision point, not a mystery: the
  owner sees where it stopped and decides whether it
  resumes, through the decision inbox when a decision is
  needed (ADR-0010).
- Cost stays bounded by construction: replies per human
  message are counted, so one human message cannot fan out
  into unbounded agent work.

Harder:

- The cap numbers have no free answer: too low and real
  multi-agent work is cut mid-exchange, too high and loops
  run long before stopping; tuning needs observed loops,
  which need the brakes built first.
- Every delivery path must count the same way — live chat,
  scheduled check-ins, stored delivery on reopen — or the
  loop simply moves to the uncounted path.
- A brake stop must not read as failure or absence: it has
  to sit beside busy-on-task status (ADR-0022) without
  either label contradicting the other.

Watched (evidence that would reopen this record):

- First agent loop: did it stop at the cap in a documented
  test, as build block 5's acceptance evidence requires?
- First brake stop: shown to the owner where the exchange
  happened, or only in a log nobody opens?
- First cap numbers chosen: tuned from observed Majlis
  behaviour, or copied from the census competitor defaults?
- First productive exchange cut by a cap: how often, and
  did the owner resume it or abandon it?
- App-closed path: does a loop fed by scheduled check-ins
  and stored delivery stop at the same caps?

Whether the caps separate loops from productive exchanges
in practice, what numbers do that, and whether owners
resume or abandon braked exchanges are NOT TESTED until
brakes exist in the tree and real connected agents run
against them on a real device. Device behaviour is
NOT TESTED.
