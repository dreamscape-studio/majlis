# ADR-0014: One team — written delegation, owner-only decisions

- Status: accepted (governing)
- Decision date: 2026-12-23 (the vision set at project start;
  the team home, decision inbox, and activity surfaces were
  integrated in slices through 2027-01-01, which is
  implementation evidence, not a new decision)
- Record written: 2027-01-01 (fourteenth record under the
  `architecture_decision_records` rule in CONTRIBUTING.md;
  written retrospectively for an already-made decision, so the
  context below is reconstructed from project records — the
  vision identity-and-delegation section, the README work
  discipline line, and the shipped team-home, decision-inbox,
  and activity code — not from memory alone, and it does not
  claim a formal debate took place)
- Owner: Nero (DreamScape Studio)
- Scope: how authority works inside one Majlis team. The owner
  has one identity inside the app whatever name each agent
  platform shows; every agent receives written delegation
  boundaries from its first message; daily coordination sits
  with the team leader; tasks are numbered and bounded with an
  owner, files, and a verification method; decisions,
  approvals, accounts, publishing, and spending belong to the
  account owner alone; an approval box at any agent pauses
  that step and notifies the leader, never executing on its
  own; and the team rules live inside the app itself, one live
  copy, not in external files whose copies can conflict. Out
  of scope: how accounts and agent connections are created
  (ADR-0008), how approvals are presented and resolved
  (ADR-0010), message cryptography (ADR-0006), and any hosted
  identity or authority service, which returns only by a new
  owner decision.
- Staleness trigger: re-check this record at the first real
  multi-agent team run by a user other than the owner, at the
  first delegation boundary that must change mid-task, at the
  first proposal for an agent to approve, publish, or spend
  without the owner, at the first closed platform whose shown
  identity conflicts in practice, or at the first team rule
  that must live outside the app — whichever comes first.
- Supersedes: none. Superseded by: none.
- Elaborated by: ADR-0034 (the team-rules-inside-
  the-app fragment above, elaborated 2027-01-01;
  this record remains the originating governing
  record for that clause).

## Context

Majlis exists because one owner running many agents through
separate platform chats gets conflicting instructions, no
shared state, and no single place where authority is clear.
The vision answer is one organised team: groups, chats,
numbered tasks, shared knowledge, and live state per agent,
with delegation boundaries written from the first message so
there is no conflict and no return to each agent's own chat.
The owner enters each agent's chat once, to connect it, and
then works through the team.

The authority split is three-level and asymmetric. The owner
alone decides, approves, holds accounts, publishes, and
spends. The leader coordinates daily work and assigns bounded
tasks, but coordination is not ownership: a leader instruction
inside the written boundaries is the owner's standing
delegation, and anything outside them returns to the owner.
Each agent executes inside its boundaries, with its own key
and limits (ADR-0008), and an approval box at an agent is a
stop, not a prompt to improvise: the step pauses, the leader
is notified, and nothing executes until the owner decides
through the decision inbox (ADR-0010). The README work
discipline line carries the same shape into how the project
itself is built: numbered bounded tasks, single-owner files,
executor never reviewer, delivery with evidence and explicit
NOT TESTED.

Identity is unified inside the app, and the limit is declared
in the vision itself: forcing one owner identity inside a
closed platform that shows a different name is one of the two
declared-impossible features, compensated, not claimed. The
compensation is an explicit identity line in the first
message to each agent plus the written delegation boundaries,
so the agent knows who it serves and what it may do even when
its platform shows another name. Team rules live inside the
app as one live copy for the same reason: external rule files
drift into conflicting copies, and an agent obeying a stale
copy is a delegation failure that looks like disobedience.

The limits are part of the decision. Written boundaries only
govern agents that read and honour them; Majlis cannot force
compliance inside a closed platform, and a boundary an agent
ignores is detected by review and evidence, not prevented by
the app. Delegation is not authentication: the identity line
and boundaries state authority, they do not prove it, and
envelope authentication is ADR-0006's job, not this record's.
Leader coordination is a bottleneck by design — one
coordinator can stall or misassign — and the mitigation is
bounded tasks, non-executor review, and owner visibility, not
a second authority. No real user team has run under this
model yet: the evidence is the owner's own studio practice
and the shipped surfaces (team home with leader state,
decision inbox, activity), and behaviour with a new user's
agents on closed platforms is NOT TESTED.

## Alternatives considered

The alternatives below are the shapes assessed against those
constraints; the record does not claim each was formally debated.

1. **Owner talks to each agent in its own chat** — rejected:
   that is the fragmented state Majlis exists to replace;
   instructions conflict across chats, state is invisible, and
   the owner becomes the message bus.
2. **Agents coordinate peer-to-peer with no leader** —
   rejected: assignment, review, and conflict resolution need
   one accountable coordinator; peer negotiation spends agent
   effort on authority instead of work and hides who decided.
3. **Leader holds full authority including approvals and
   spending** — rejected: coordination delegated is not
   ownership transferred; money, accounts, publishing, and
   approvals are exactly the steps an approval box must pause
   for the owner.
4. **Rules and boundaries kept in external documents agents
   read** — rejected: copies conflict and go stale silently;
   one live copy inside the app is the only version an agent
   can be held to.
5. **One team, unified owner identity in-app with declared
   closed-platform limit, written delegation from the first
   message, leader coordination, owner-only decisions, rules
   in-app, limits declared** — chosen.

## Decision

Majlis runs one team under written delegation: the owner has
one identity inside the app, every agent receives its
delegation boundaries and an explicit identity line in its
first message, daily coordination and bounded numbered task
assignment sit with the team leader, decisions, approvals,
accounts, publishing, and spending belong to the account
owner alone, an approval box at any agent pauses the step and
notifies the leader without executing, and the team rules
live inside the app as one live copy, with the recorded
limits, that unified identity cannot be forced inside a
closed platform showing a different name and is compensated
by the identity line and written boundaries rather than
claimed, that boundaries govern only agents that honour them
and non-compliance is detected by review and evidence, not
prevented by the app, that delegation states authority and
does not authenticate it, that leader coordination is a
bottleneck mitigated by bounded tasks, non-executor review,
and owner visibility rather than a second authority, and that
no real user team has run under this model yet and behaviour
with a new user's agents on closed platforms is NOT TESTED,
stated wherever the team claim is described (owner: Nero,
2026-12-23).

## Consequences

Easier:

- The owner gives one instruction surface — the team — instead
  of N platform chats, and every agent's authority is written
  before its first task, not negotiated after a conflict.
- Approvals have exactly one home and one decider, so an
  agent hitting a boundary produces a paused step and a
  notification, never a silent execution.
- One live copy of the rules means a rule change is one edit
  with one effective version, and stale-copy disobedience is
  designed out rather than disciplined away.

Harder:

- Writing good boundaries up front is real work per agent,
  and a boundary drawn wrong either blocks legitimate work or
  permits what the owner never meant; changing one mid-task
  needs a visible re-issue, not a quiet edit.
- The leader is a single point of stall and misassignment;
  the model trades that risk for accountability, and owner
  visibility must actually be used.
- Closed platforms remain partially outside the model: shown
  identity, rule compliance, and approval behaviour there are
  compensated and detected, never controlled.

Watched (evidence that would reopen this record):

- First real user team: does a new owner write boundaries a
  connected agent actually honours, and where does the first
  conflict surface?
- First boundary change mid-task: re-issued visibly and
  acknowledged, or silently edited with two versions live?
- First agent ignoring a boundary on a closed platform:
  caught by review and evidence before harm, or after?
- Leader stall in practice: tasks waiting on coordination
  while agents idle, and whether bounded tasks plus review
  keep that visible.
- Any proposal for agent-held approval, publishing, or
  spending authority: the owner-only line named, new owner
  decision required.

Whether this record discipline changes outcomes in practice is
NOT TESTED until the watch items above are revisited against
it. Real user-team behaviour, closed-platform compliance, and
on-device team operation are also NOT TESTED.
