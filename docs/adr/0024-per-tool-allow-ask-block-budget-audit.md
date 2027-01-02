# ADR-0024: Per-tool permissions — Allow, Ask, or Block, with a per-agent budget and an audit trail

- Status: accepted (governing)
- Decision date: 2026-12-23 (the vision and project plan of
  that day: the vision's core list carries per-tool
  permissions, written delegation limits, and owner
  approvals, and the plan's delegation model states the
  ternary rule in one line — per-tool Allow / Ask / Block,
  a budget cap per agent, and an audit log)
- Record written: 2027-01-01 (twenty-fourth record under the
  `architecture_decision_records` rule in CONTRIBUTING.md;
  written retrospectively for an already-made decision, so
  the context below is reconstructed from project records —
  docs/APP-VISION.md, docs/PROJECT-PLAN.md, and
  docs/FEATURE-CENSUS.md — not from memory alone, and it
  does not claim a formal debate took place)
- Owner: Nero (DreamScape Studio)
- Scope: how Majlis bounds what a connected agent may do
  with tools — every tool an agent can reach carries one of
  three owner-set states, Allow, Ask, or Block; Ask stops
  the step and routes the decision to the owner — the team
  leader is notified on that path (ADR-0014) but is never
  the decider — Block refuses it outright, and neither is
  decided by the agent itself.
  Each agent also carries a budget cap with alert and
  block, and every action leaves an audit-trail entry.
  Permissions inherited from the requester and reversible
  agent actions are in the version as hard features, named
  as hard wherever this record mentions them. Out of
  scope: the decision inbox an Ask lands in and its
  never-fake-resolved rule (ADR-0010), the written
  delegation limits and owner-only decisions set in the
  first message (ADR-0014), the local account an agent is
  bound to (ADR-0008), the caps on agent talk (ADR-0023 —
  brakes bound conversation, this record bounds tool use
  and spend), and message durability (ADR-0013). Overlap
  declared: ADR-0010 already governs what happens after an
  Ask is raised; this record is the governing home for
  which steps raise one. ADR-0014's written limits are the
  human-readable boundary; this record is the same boundary
  enforced per tool, and the two must never disagree — a
  tool the written limits forbid cannot be Allow. Approval
  before send, buy, or delete (census feature 137) is an
  Ask state on those tools, not a separate mechanism.
  Superseding any of these records requires re-checking
  the others, so the rule never survives silently in one
  after changing in another.
- Staleness trigger: re-check this record at the first
  tool an agent runs that carries no Allow/Ask/Block state,
  at the first Ask an agent answers itself or anyone but
  the owner decides, at the first budget figure adopted
  from a competitor default without a recorded reason, at
  the first agent action with no audit-trail entry, or at
  the first inherited-permission or reversible-action claim
  made before those hard features are demonstrated —
  whichever comes first.
- Supersedes: none. Superseded by: none.
- Elaborated by: ADR-0041 (the inherited-
  permissions and reversible-actions fragment
  above, elaborated 2027-01-01; this record
  remains the originating governing record for
  that clause).

## Context

The census carries the permission model as a cluster:
136, per-tool Allow/Ask/Block; 137, approval before send,
buy, or delete; 138, written delegation limits per agent;
140, permissions inherited from the requester (hard);
141, separately scoped agent permissions; 142, per-agent
budget with alert and block — where the 80/100 percent
figures are a competitor's defaults recorded as reference,
not Majlis choices, and this record does not adopt them;
143, audit trail of every action; and 144, reversible
agent actions (hard).

The vision puts per-tool permissions in the core, not the
hard list: its core summary names per-tool permissions,
delegation limits, and owner approvals together, while
inherited permissions and reversible actions sit in the
hard-17 inside the complete version. That split is part
of the decision: the ternary gate, the budget, and the
audit trail are core obligations; inheritance and
reversibility are owed but hard, and no surface may claim
them before they are demonstrated.

The project plan states the model in its delegation
section — per-tool Allow / Ask / Block, a budget limit
per agent, and an audit log, with inherited permissions
and reversible actions as hard-ins — and makes it a build
obligation: build block 2 (identity, accounts,
delegation, permissions) is done only with a local
encrypted account, the unified first message with
delegation limits, per-tool permissions, owner approvals,
an audit log, and old texts corrected when a decision
changes. Its acceptance evidence is a documented bypass
attempt that fails and an audit log that reads back.

The reason is structural. A team app whose agents hold
real tools — send, buy, delete, publish, spend — cannot
rest on the agent's judgement about its own limits: the
agent that would misuse a tool is the same agent that
would judge the use acceptable. The boundary has to sit
outside the agent, be set by the owner per tool, and
leave a record the owner can read afterwards. Ask exists
because a binary gate forces a bad choice between
blocking useful work and allowing dangerous work; the
middle state keeps the owner in the loop exactly where
the cost of being wrong is high.

The limits are declared, not discovered later. Ask has a
fatigue cost: too many Asks train the owner to approve
without reading, which quietly converts Ask into Allow,
so which tools default to Ask is a tuning decision, not
a slogan. A budget cap bounds spend only if every path
that spends is counted, including paths through other
agents. An audit trail records; it does not prevent, and
it is only as complete as the paths forced through it.
And as of this record the permission engine does not
exist in the shipped tree: searching `tree/app/lib` for
per-tool permission code finds no Allow/Ask/Block gate, no
per-agent budget, and no audit-trail writer — the only
permission surface is a knowledge screen's no-permission
display state, and the audit log exists as activity
titles in the localisation files — so the behaviour below
is governing design, not demonstrated behaviour.

## Alternatives considered

The alternatives below are the shapes assessed against those
constraints; the record does not claim each was formally debated.

1. **Trust the agent; no tool gate** — rejected: the
   written delegation limits (ADR-0014) would be advice
   the agent grades itself against, and the first
   consequential mistake — a send, a purchase, a delete —
   would already have happened before anyone reviewed it.
2. **Ask before every tool use** — rejected: it makes
   the owner the bottleneck for routine work, trains
   approval without reading, and contradicts the product's
   reason to exist, a team that works while the owner is
   away (ADR-0007); Ask must be reserved for steps where
   being wrong is expensive.
3. **Rely on each platform's native permissions only** —
   rejected: agents join by different routes (ADR-0017)
   with different native controls, some with none, so the
   owner's boundary would differ per agent and vanish on
   the routes that need it most; Majlis sets one boundary
   in its own layer and treats native controls as extra.
4. **Coarse roles only — one permission set per agent** —
   rejected: a role cannot express "may read mail, must
   ask before sending, may never delete"; per-tool states
   are the smallest unit that matches how risk actually
   differs between tools.
5. **Per-tool Allow/Ask/Block set by the owner, the Ask
   decision routed to the owner through the decision inbox
   with the leader notified but never deciding, a
   per-agent budget with alert and block, and an audit
   trail of every action — with inherited permissions and
   reversible actions as declared hard features** — chosen.

## Decision

Majlis bounds every connected agent per tool: each tool
carries an owner-set Allow, Ask, or Block state, Ask stops
the step and routes the decision to the owner through the
decision inbox, the leader notified but never deciding,
and is never answered by the agent itself, Block
refuses outright, each agent carries a budget cap that
alerts and then blocks, and every action leaves an
audit-trail entry the owner can read — with the recorded
limits, that Ask defaults must be tuned against approval
fatigue or Ask decays into Allow, that the budget figures
are not yet chosen and the census 80/100 percent
competitor defaults are reference only and not adopted,
that an audit trail records rather than prevents and
covers only paths forced through it, that permissions
inherited from the requester and reversible agent actions
are hard features owed in the version but not claimed
until demonstrated, and that the shipped tree today has
no per-tool gate, budget, or audit-trail writer, so this
behaviour is governing design and not demonstrated
behaviour, stated wherever agent permissions are described
(owner: Nero, 2026-12-23).

## Consequences

Easier:

- The owner can connect a powerful agent without handing
  it the keys: dangerous tools sit at Ask or Block by
  construction, not by the agent's good behaviour.
- Spend is bounded per agent with an alert before the
  block, so one runaway agent cannot silently consume the
  owner's quota for the whole team.
- After any incident the audit trail answers who did
  what and when, instead of the team reconstructing it
  from chat.

Harder:

- Every tool surface must pass through the gate —
  connectors, channels, scheduled check-ins, stored
  delivery — or the boundary is a door beside an open
  wall; the bypass test in build block 2 exists for this.
- Ask defaults need tuning from real use: too many Asks
  and the owner stops reading them, too few and the gate
  is decoration.
- Inherited permissions and reversible actions are hard
  precisely where they matter most — acting for a
  requester across agents, and undoing an action whose
  effects already left the app — so both need honest
  partial claims until demonstrated.

Watched (evidence that would reopen this record):

- First bypass attempt: does a documented attempt to run
  a Block tool, or to skip an Ask, fail — as build block
  2's acceptance evidence requires?
- First Ask in real use: decision routed to the owner
  with enough evidence to decide, or approved unread out
  of fatigue?
- First budget numbers chosen: tuned from observed
  Majlis behaviour, or copied from the census competitor
  defaults?
- First agent action outside the audit trail: which path
  skipped it, and is that path now forced through?
- First inherited-permission or reversible-action claim:
  demonstrated, or declared hard and not yet claimed?

Whether the ternary gate holds on every delivery path,
where Ask defaults separate caution from fatigue, and
whether inheritance and reversibility can be demonstrated
without leaking the requester's wider rights is
NOT TESTED until the gate, budget, and audit trail exist
in the tree and real connected agents run against them on
a real device. Device behaviour is NOT TESTED.
