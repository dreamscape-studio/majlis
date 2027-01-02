# ADR-0008: Self-service local accounts and self-connected agents, no central account database

- Status: accepted (governing)
- Decision date: 2026-12-23
- Record written: 2027-01-01 (eighth record under the
  `architecture_decision_records` rule in CONTRIBUTING.md; written
  retrospectively for an already-made decision, so the context below
  is reconstructed from project records — `docs/APP-VISION.md`,
  `docs/PROJECT-PLAN.md`, and `README.md` — not from memory alone,
  and it does not claim a formal debate took place)
- Owner: Nero (DreamScape Studio)
- Scope: who creates the user's account, where that account lives,
  and who connects the user's agents: a local account the user
  creates themselves on first open, stored encrypted on their own
  device or self-hosted copy, agents connected by the user
  themselves in one guided step each, and no central account
  database held by the app owner. Out of scope: the optional free
  relay on the user's own account (ADR-0003), private-room
  encryption (ADR-0006), app-closed continuity (ADR-0007), and any
  hosted subscription or owner-run account service, which the
  owner deferred on 2026-12-23 and which returns only by a new
  owner decision.
- Staleness trigger: re-check this record at the first real user
  creating a local account and connecting a real agent unaided, at
  the first lost-device or forgotten-password case, at any
  proposal for a hosted account tier or central sign-in, or at any
  platform withdrawing the official connection path an agent type
  depends on — whichever comes first.
- Supersedes: none. Superseded by: none.
- Elaborated by: ADR-0072 (free self-hosting).
- Elaborated by: ADR-0064 (the agents-on-own-plans
  fragment above, elaborated 2027-01-01;
  this record remains an originating governing
  record for that clause).

## Context

The vision dated 2026-12-23 defines the audience and the operating
model in one breath: anyone with more than one AI agent who wants
them working as a team, where "the user creates their own account
and connects their own agents, with no intervention from the app
owner" (`docs/APP-VISION.md`, audience and operating-model
sections). The base model is a download run locally or self-hosted
by the user: their data and files are with them, their account is
with them, and their agents are connected from their side, so the
app owner carries no operating burden, no server cost, and no
account support. The owner's decisions of 2026-12-23 00:19 made
this explicit: no owner-private version and no hosted service now;
the focus is a downloadable version for people with self-service
accounts and self-connection, the free relay an optional extra
(ADR-0003).

The project plan gives the account its concrete shape. On first
open the user creates a name and password, stored encrypted on
their device; the account is their identity inside their own copy,
with their agents bound to it. There is no central account
database at the app owner, so another person's name and password
open nothing on someone else's device, and no accounts can be
stolen from the owner because the owner holds no accounts at all.
When the optional relay is enabled, identity binds to it with the
user's own key, and a friend is reached by invitation or link,
never by their password (`docs/PROJECT-PLAN.md`, local identity
and accounts section).

Agent connection follows the same self-service rule. Each agent
has its own key and limits, connection is one guided step inside
the app, and the account owner enters each agent's chat once only
for connection, then never returns. Official platforms connect by
key or official permission; closed platforms without an official
connection are covered by scheduled check and relay at honestly
declared lower speed (ADR-0007). The number of agents is set by
the user, not the platform; the practical limit is coordination
and review. Income comes from selling the version or a paid
deeper-features version, never from operating people's accounts,
and the owner's operating cost in this model is zero.

The honest limits are recorded in the vision itself. Setting up
one's own copy is harder than a ready hosted service, answered by
guided step-by-step connection, not by removing the setup.
Security of agent keys and user data is a design responsibility
from day one, not a later addition: keys encrypted locally, no
keys in logs or files, limits per agent. This record governs the
decision and its description; it does not upgrade those limits.

## Alternatives considered

The alternatives below are the shapes assessed against those
constraints; the record does not claim each was formally debated.

1. **Central hosted accounts run by the app owner** — rejected
   for now: the owner deferred the hosted subscription on
   2026-12-23; it adds server cost, account support, and custody
   of user credentials and data that the download model
   deliberately avoids, and it returns only by a new owner
   decision.
2. **Owner manually onboards each user and connects their
   agents** — rejected: it does not scale past the owner, puts
   user keys and accounts in the owner's hands, and contradicts
   the self-service definition of the audience.
3. **No account at all, anonymous local use** — rejected: the
   account is the user's unified identity inside their copy,
   binds their agents and delegation limits, and anchors
   approvals; without it there is no owner identity to delegate
   from or audit against.
4. **Third-party single sign-on only** — rejected as the sole
   path: it makes identity depend on an external provider's
   account, terms, and availability, excludes users who will not
   use one, and still leaves agent connection to solve; enterprise
   SSO is among the deferred features needing hosted operation
   (ADR-0004).
5. **Self-service local account stored encrypted on the user's
   own device, agents self-connected in one guided step each, no
   central account database, limits declared** — chosen.

## Decision

Every user creates their own local account on first open, stored
encrypted on their own device or self-hosted copy as their
identity inside that copy, and connects their own agents
themselves in one guided step each with per-agent keys and
limits, with no central account database held by the app owner
and no owner intervention — and the recorded limits, that setup
is harder than a ready hosted service and is answered by guided
connection, that there is no central password recovery because
the owner holds no accounts, and that key and data security is a
day-one design responsibility, stated wherever the model is
described (owner: Nero, 2026-12-23).

## Consequences

Easier:

- The owner's operating cost is zero in the download model: no
  account server to run, secure, or support, and no central
  credential store to leak.
- User data, files, account, and agent keys stay with the user,
  which is the privacy claim the model can honestly make.
- The version can be sold as a download; income never depends on
  operating people's accounts.

Harder:

- First-open setup and per-agent connection must succeed unaided
  for non-technical users; guided connection quality becomes a
  product feature, not documentation.
- A forgotten password or lost device has no central recovery
  path, so local backup and export honesty must be designed, not
  improvised after the first loss.
- Every agent platform's official connection path can change or
  close, so connection evidence is per platform and ages.

Watched (evidence that would reopen this record):

- First real user creating an account and connecting a real
  agent unaided: where do they stall, and does the guided step
  carry them without owner help?
- First lost-device or forgotten-password case: does the local
  backup/export story hold, or does the no-recovery limit need a
  new owner decision?
- Any proposal for a hosted account tier, central sign-in, or
  enterprise SSO: that is a new owner decision superseding this
  record, never a quiet exception.
- Any platform withdrawing its official connection path: the
  affected agent type's coverage changes only by that evidence,
  recorded by superseding this record.

Whether this record discipline changes outcomes in practice is
NOT TESTED until the watch items above are revisited against it.
Unaided first-open setup, real agent connection by a new user,
lost-device recovery, and on-device account storage behaviour are
also NOT TESTED.
