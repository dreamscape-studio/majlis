# ADR-0064: Agents on their own plans in the complete version — Majlis adds no per-agent billing, labelled, governing design not yet demonstrated

- Status: accepted (governing)
- Decision date: 2026-12-23 (the app vision of that
  day puts all 239 buildable features of the 279-feature
  census inside the one complete version, 256 of 279;
  agents on own plans is one of the buildable 239.
  Its census neighbour, feature 250 free-tier
  agent/group caps, is separate and is not decided
  here, and no cap is invented here)
- Record written: 2027-01-01 (sixty-fourth record under
  the `architecture_decision_records` rule in
  CONTRIBUTING.md; written retrospectively for an
  already-made decision, reconstructed from
  docs/APP-VISION.md cost model and
  docs/FEATURE-CENSUS.md feature 249 agents on own
  plans — buildable for personal use, present at the
  reference application, reference only and not adopted
  — not from memory alone, and it does not claim a
  formal debate took place. Before writing, every prior
  record body, ADR-0001 to ADR-0063, was searched in
  English and Arabic for this decision: "own plans"
  appears only in ADR-0063 naming this feature separate
  and not decided there, while the governing fragments
  already stand in ADR-0016 (zero owner operating cost,
  income from selling the copy, per-agent-hour billing
  deferred) and ADR-0008 (self-connected agents, no
  central account database) — so this record is an
  explicit elaboration of those fragments, ADR-0016
  and ADR-0008 remaining the originating governing
  records, linked both ways, and it creates no second
  governing copy)
- Elaborates: ADR-0016 and ADR-0008 fragments above.
- Owner: Nero (DreamScape Studio)
- Scope: who pays for an agent's running, and whether
  Majlis bills for agents. Each agent runs on the plan
  its owner already holds with that agent's platform,
  free or paid, connected by the owner; Majlis adds no
  per-agent seat, per-agent-hour, usage-credit, or
  resale charge on top, and takes no cut of the
  platform plan. Out of scope: the price of the Majlis
  copy itself, which ADR-0016 leaves an open owner
  decision — "free" in the census feature name is
  never read here as a promise that Majlis is free;
  what a platform charges or limits under its own
  terms (declared, never assumed — ADR-0017); and
  feature 250 caps, not decided here. Overlap
  declared, eight co-governing fragments enumerated
  for re-check on supersession: ADR-0016 zero owner
  operating cost — no owner bill, income from the
  copy; ADR-0008 self-connected agents — owner
  connects each agent under their own account;
  ADR-0003 optional free relay on the user's own
  account — same own-account shape; ADR-0017 allowed
  routes — platform terms and limits declared before
  connection; ADR-0024 budgets and audit — a budget
  caps use, it is not a bill Majlis collects;
  ADR-0025 friends sovereign — a friend's agents stay
  on the friend's plans, never billed through the
  meeting point; ADR-0028 one home — one cost surface
  stating who pays for what, not per-room copies that
  drift; ADR-0005 Simple and Pro — who-pays reads
  plainly in Simple exactly as in Pro.
- Staleness trigger: re-check this record at the first
  Majlis copy-price decision, the first proposal for
  per-agent, per-seat, credit, or resale billing, the
  first platform whose terms bar this connection shape
  or charge through Majlis, the first free-tier caps
  decision (feature 250), or the first product-text
  claim about cost or "free" — whichever comes first.
- Supersedes: none. Superseded by: none.
- Elaborated by: ADR-0066 (agents take no paid seat).

## Context

The vision's cost model already answers who pays:
owner operating cost zero in the download model, each
user runs their own copy and bears their own device
or free service, agents are connected by the owner
under their own accounts, and income comes from
selling the copy or a paid deeper-features version,
never from operating people's accounts. The census
marks feature 249, agents on own plans, buildable for
personal use and present at the reference application;
the census names products beside the feature, and
under ADR-0018 they are reference only, not adopted,
and no competitor pricing wording is taken from them.

The neighbouring records answer adjacent questions:
zero owner cost (ADR-0016) governs the owner's bill
and defers per-agent-hour billing as the hosted model,
self-connection (ADR-0008) governs how agents join,
and budgets (ADR-0024) govern capping use. None states
the user-facing rule plainly — your agents stay on
your plans, Majlis adds no agent bill of its own, and
the copy's own price is a separate open decision.
That statement is this elaboration's.

The tree today does not demonstrate this, and the
limit is stated plainly. Measured 2027-01-01: 66 Dart
files in tree/app/lib carry no billing, plan, or
who-pays surface. This is governing design, not
demonstrated behaviour, and product text must not
claim agents-on-own-plans until the who-pays statement
is shown in the app and a connected agent is shown
running on its owner's plan with no Majlis charge.

Limits declared, not discovered later. An agent's
plan limits are the platform's: rate, token, and
check-in limits bind however Majlis is shaped, are
declared where known and labelled not known where
not, and are never presented as Majlis limits or
Majlis generosity. Connecting an agent never transfers
its plan to Majlis or to a friend, and a friend's
agents are never billed through the owner. A budget
in Majlis caps and alerts; it collects nothing. And
the open copy price stays open: nothing here promises
Majlis free, a free tier, or any cap shape.

Design still owed, none invented here: the who-pays
surface and wording in every language, how each
route declares its plan limits, and how the copy
price, once decided, is stated beside agent costs
without confusing the two.

## Alternatives considered

The alternatives below are shapes assessed against
those constraints; the record does not claim each was
formally debated.

1. **Per-agent seat or per-agent-hour billing** —
   rejected: the hosted-service model ADR-0016 defers;
   Majlis would bill for running it does not operate.
2. **Resell platform plans with a markup** — rejected:
   accounts, payment, and support custody return to
   the owner, breaking zero operating cost.
3. **Promise Majlis free from the census name** —
   rejected: copy price is an open owner decision;
   a census label is not a price decision.
4. **Copy a competitor pricing page** — rejected:
   reference only under ADR-0018, and wording is not
   the billing behaviour it describes.
5. **Agents on their owners' own plans, no Majlis
   agent billing, copy price separate and open,
   labelled plainly** — chosen.

## Decision

Majlis carries agents on their own plans in the
complete version as a plainly labelled rule, elaborating
ADR-0016 and ADR-0008 — with the recorded limits, that
each agent runs on the plan its owner already holds
with that agent's platform and Majlis adds no per-agent
seat, per-agent-hour, usage-credit, or resale charge
and takes no cut of the platform plan, that platform
plan limits bind and are declared where known and
labelled not known where not, never presented as Majlis
limits, that connecting never transfers a plan and a
friend's agents are never billed through the owner,
that a Majlis budget caps and alerts and collects
nothing, that the Majlis copy price remains a separate
open owner decision and nothing here promises Majlis
free or any free-tier cap, that this is governing
design not yet demonstrated (66 Dart files, no billing
or who-pays surface), and that no agents-on-own-plans
or cost claim may appear in product text until the
who-pays statement is shown in the app and a connected
agent is shown running on its owner's plan with no
Majlis charge (owner: Nero, 2026-12-23).

## Consequences

Easier:

- Adding an agent adds no Majlis bill; cost stays
  where the owner already chose it, on their plans.
- No accounts, billing, or payment custody sits with
  the owner, matching the zero-cost record.
- Who pays is one plain statement in Simple exactly
  as in Pro, separate from the copy price.

Harder:

- Platform plan limits bind the team and can change
  under the user; declaring them honestly is owed
  per route.
- Users may read "free" into the feature name; the
  open copy price must be stated without confusion.
- Support questions about platform billing land on
  Majlis anyway; the boundary must be said plainly.

Watched (evidence that would reopen this record):

- First copy-price decision: stated beside agent
  costs, or confused with them?
- First per-agent billing proposal: judged as a new
  decision superseding ADR-0016, or slipped in?
- First platform barring this shape or charging
  through Majlis: declared before connection, or
  discovered after?
- First cost claim in product text: who-pays surface
  and connected-agent evidence behind it, or ahead?

Who-pays statement display, per-route plan-limit
declaration, and a connected agent running on its
owner's plan with no Majlis charge are NOT TESTED
until shown in the app. Device behaviour is NOT
TESTED.
