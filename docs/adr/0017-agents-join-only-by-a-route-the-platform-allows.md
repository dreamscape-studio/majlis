# ADR-0017: Agents join only by a route the platform itself allows

- Status: accepted (governing)
- Decision date: 2026-12-23 (the agent census and vision
  connection rules of that day, including the census revision
  that recognised invitation to a group or shared chat as a
  connection route in its own right)
- Record written: 2027-01-01 (seventeenth record under the
  `architecture_decision_records` rule in CONTRIBUTING.md;
  written retrospectively for an already-made decision, so the
  context below is reconstructed from project records —
  docs/AGENT-CENSUS.md and the agent-connection section of
  docs/APP-VISION.md — not from memory alone, and it does not
  claim a formal debate took place)
- Owner: Nero (DreamScape Studio)
- Scope: by what route an outside agent or assistant may join
  a Majlis team, and how that route is classified and
  described. An agent joins only by a route its own platform
  allows, in this priority: an official connection first
  (official API, key, permission, or protocol), then
  invitation to a group or shared chat where the platform's
  terms, documents, or product feature allow group sharing,
  then the slower route of scheduled check-in or the optional
  relay where no faster allowed route exists; an agent with
  none of these is declared not addable as a team member,
  never connected anyway. Each entry is counted once, at its
  best allowed route. Out of scope: who creates the account
  and connects the agent (ADR-0008), app-closed continuity
  itself (ADR-0007), the relay's shape (ADR-0003), and
  embedding open-source code inside the app, which is a
  different act governed by that code's licence — connecting
  a user's own copy of something is not including it.
- Staleness trigger: re-check this record at the first
  platform that withdraws or restricts the official or
  invitation route an agent type depends on, at the first
  agent whose only route is unverified, at the first price,
  licence, or launch-status change affecting a connection
  decision, or at any proposal to connect an agent by an
  unofficial route — whichever comes first.
- Supersedes: none. Superseded by: none.

## Context

Majlis is a team application for agents the user already has,
so its value depends on how many of those agents can actually
join — and its honesty depends on not overstating that. The
census of 2026-12-23 counted 126 distinct entries and
classified each once, at its best allowed route: 78 addable
by official connection, 10 by invitation to a group or shared
chat, 19 slower by relay or scheduled check-in, and 19 not
addable as a team member. The arithmetic closes:
78 + 10 + 19 = 107 addable of 126, and 107 + 19 = 126.
The vision states the same rule from the product side:
platforms with an official connection connect by key or
official permission, closed platforms without one are covered
by scheduled check and relay at honestly declared lower
speed, each agent has its own key and limits, and connection
is one guided step inside the app.

The invitation route exists because it was observed working,
not because it was wished for. The census was revised on
2026-12-23, on the owner's order, after an assistant invited
into a shared group joined and participated there — and later
left, which is the limit in the same observation. The route
is defined narrowly: the owner invites the assistant to a
group or shared chat by link or adding, and it reads and
replies there even without an official developer interface;
the evidence standard is terms, documents, or a product
feature that allow group sharing, and anything else is marked
NOT VERIFIED. Of the 10 invited entries, five join an
external group, channel, or assistant network, and five work
only inside the host platform — a distinction the record
keeps, because a team meeting inside someone else's platform
is not the same as a team meeting in Majlis.

The counting rules are part of the decision, because they
stop the headline number from inflating. A brand with a
closed personal account and a separate official developer
interface is counted once, in the official group, through
that interface; the personal account itself is a separate
entry in not-addable, because it is not a connection route.
A reverse integration alone does not count as joining as a
team member. Anything not proven from a direct official
source is marked unverified in the census rather than
assumed. And the census states its own limits: it was read
from official pages and documents in that research and is not
a certificate that no other agent exists in the world, and
prices, licences, and launch states change, so the official
page must be re-checked before any connection or inclusion
decision.

The limits of each route are declared, not discovered by the
user. The official route depends on the platform keeping it
open and on the user's own key and limits. The invitation
route depends on the host platform: the assistant may leave
or be removed, there is no guarantee of check or reply
cadence, terms may restrict group or commercial use, and
invitation inside the host platform means the team meets
there, not inside Majlis. The slower route is slower, and is
described as slower wherever it is offered. The 19
not-addable entries stay not addable — no shared-group
support, retired, or stopped — until their platform allows a
route; an unofficial personal-token library or similar
workaround is not a route this record permits, however
available it may be.

## Alternatives considered

The alternatives below are the shapes assessed against those
constraints; the record does not claim each was formally debated.

1. **Official connection only, ignore invitation and slower
   routes** — rejected: it would declare 29 of the 107
   addable entries unjoinable that can in fact join by an
   allowed route, including a route observed working; the
   team would be smaller for no honesty gain.
2. **Connect by any technical means available, including
   unofficial personal-token libraries** — rejected: a route
   the platform does not allow can be withdrawn, can break
   its terms, and can put the user's account at risk; it
   would also make the census number a claim Majlis cannot
   stand behind.
3. **Count every brand once at its most generous reading,
   personal account included** — rejected: a closed personal
   account is not a connection route; counting it would
   inflate 107 toward a number no user could reproduce.
4. **Describe all routes as equally fast and equally
   present** — rejected: invitation depends on the host and
   the slower route is slower; equal description would be a
   false promise the first time an invited assistant left or
   a check-in arrived late.
5. **Allowed routes only, in priority official, invitation,
   slower; each entry counted once at its best allowed route;
   unverified marked; not-addable declared; limits stated
   wherever a route is described** — chosen.

## Decision

An agent joins a Majlis team only by a route its own platform
allows, in priority order official connection by key,
permission, or protocol first, then invitation to a group or
shared chat where terms, documents, or a product feature
allow group sharing, then the slower scheduled check-in or
optional-relay route at honestly declared lower speed, with
each of the 126 census entries counted once at its best
allowed route — 78 official, 10 invitation, 19 slower, 107
addable in all, and 19 declared not addable as a team member
rather than connected anyway — anything not proven from a
direct official source marked NOT VERIFIED, a closed personal
account never counted as a route, no unofficial workaround
permitted, and the recorded limits, that the official route
depends on the platform keeping it open, that an invited
assistant may leave or be removed with no cadence guarantee
and may meet the team inside the host platform rather than in
Majlis, that the slower route is slower, that prices,
licences, and launch states change and must be re-checked on
the official page before a connection decision, and that the
census is not a certificate that no other agent exists,
stated wherever a route or the addable count is described
(owner: Nero, 2026-12-23).

## Consequences

Easier:

- The addable count is reproducible: a user can check any
  entry's route against the platform's own documents, and
  the priority rule settles classification disputes.
- New agents have an obvious intake: find the best allowed
  route, mark what is unverified, count once.
- No user's account is put at risk by a connection method
  the platform forbids, and a withdrawn route is a stated
  limit arriving, not a betrayal.

Harder:

- 19 of 126 entries cannot join at all today, and some
  popular closed personal accounts are among them; Majlis
  must say so where a competitor might imply otherwise.
- Three routes mean three behaviours to build, explain, and
  keep honest in the interface, including a team that
  sometimes meets inside a host platform.
- The census ages: platforms open, restrict, and retire
  routes, so classification is maintenance, not a one-time
  count.

Watched (evidence that would reopen this record):

- First platform withdrawing or restricting a route an agent
  type depends on: reclassified and described, or quietly
  kept at the old count?
- First agent whose only route is unverified: marked NOT
  VERIFIED and held, or connected on hope?
- Invited assistants in practice: how often do they leave,
  get removed, or answer too slowly to be team members?
- Price, licence, or launch-status changes: re-checked on
  the official page before the connection decision, every
  time?
- Any proposal for an unofficial route: judged as a new
  decision superseding this record, never as a quiet
  addition?

Whether invited assistants stay and answer at team cadence,
whether the slower route feels like membership rather than
absence, and whether users understand the three routes
unaided are NOT TESTED until real users connect real agents.
Route durability and device behaviour are also NOT TESTED.
