# ADR-0025: Friends and their agents — sovereign accounts, meeting only at a meeting point

- Status: accepted (governing)
- Decision date: 2026-12-23 (the vision and project plan of
  that day: the plan's friends section puts human friends and
  their agents in shared groups with each account owner
  sovereign over their own account, and its saved-decisions
  section names friend talk as one of the things that needs
  a meeting point — the optional relay or a connected
  channel — with each user alone with their team locally
  when neither exists)
- Record written: 2027-01-01 (twenty-fifth record under the
  `architecture_decision_records` rule in CONTRIBUTING.md;
  written retrospectively for an already-made decision, so
  the context below is reconstructed from project records —
  docs/APP-VISION.md, docs/PROJECT-PLAN.md, and
  docs/FEATURE-CENSUS.md — not from memory alone, and it
  does not claim a formal debate took place)
- Owner: Nero (DreamScape Studio)
- Scope: how two Majlis users and their agent teams meet —
  a human friend can be added, private chat or a shared
  group opened, and the friend's agents can work with your
  team in that group, while every account owner stays
  sovereign: their limits and permissions are theirs, and
  their agents never act in another account's name. Meeting
  needs a meeting point: the optional relay on one side's
  own free account, or a connected channel both sides
  already share; without either, each user stays local with
  their own team and the work continues. Out of scope: the
  relay itself and its capacity (ADR-0003), the local
  account an agent is bound to (ADR-0008), private-room
  encryption between participants (ADR-0006), the written
  delegation limits inside one team (ADR-0014), per-tool
  permissions and budgets (ADR-0024), and the ambassador /
  referral counting that also rides the relay, which is a
  separate decision. Overlap declared: ADR-0003 already
  governs the relay as an optional layer; this record is
  the governing home for why a meeting point is required at
  all and for the sovereignty rule that survives whichever
  meeting point is used. ADR-0024's inherited permissions
  (a declared hard feature) must never be read as letting
  a friend's agent inherit the host owner's rights: acting
  for a requester inside one account is not acting in
  another account's name. Superseding any of these records
  requires re-checking the others, so the rule never
  survives silently in one after changing in another.
- Staleness trigger: re-check this record at the first
  friend connection that works with no meeting point and
  no declared mechanism, at the first agent action taken
  in another account's name or under another owner's
  limits, at the first shared group where one side's
  Block or budget is overridden by the other side, at the
  first friend-discovery claim made before discovery by
  name or identifier is demonstrated, or at the first
  hosted directory of users proposed as the meeting point
  — whichever comes first.
- Supersedes: none. Superseded by: none.

## Context

The census carries the meeting surface small and plain:
feature 5, invite friends and their agents, buildable for
personal use and present in the reference app. The plan
gives it shape: human friends added, a private chat or a
shared group, the friend's agents working with your team
in the same group, invitations and join links and a role
for each member — and the boundary in the same breath:
each account owner is sovereign over their account, their
limits and permissions are theirs, and their agents do not
act in the name of another account.

The reason a meeting point is required is the local-first
shape itself (ADR-0019): there is no central account
database and no hosted service holding everyone's team
(ADR-0008, ADR-0016), so two copies of Majlis on two
devices have no natural place to find each other. The
plan's saved decisions name the five things that need a
meeting point — a friend and their agents talking,
ambassador referral counting and rewards, instant delivery
while the
app is closed, friend discovery by name or identifier, and
sync between the user's own devices — and resolve all of
them the same way: the optional relay, or a connected
channel; with neither, each user is with their team
locally and the work goes on.

That resolution is the decision, not a workaround. A
hosted directory would make meeting easy and would break
the zero-operating-cost model (ADR-0016) and put user
data with the app owner, which the download model exists
to avoid. A channel the two friends already share —
a chat network both are on — is a meeting point neither
side has to run. The relay on one side's own free account
is the meeting point for friends who want the full
in-app group. Both keep sovereignty intact because the
meeting point carries messages; it does not hold either
side's account, limits, or permissions.

The limits are declared, not discovered later. Without a
meeting point there is no friend talk at all — the app is
complete for one team without it (ADR-0003) and silent
between two, and no surface may imply otherwise.
Discovery by name or identifier needs a meeting point to
resolve the name — the relay, or a connected channel
where the friend is already reachable — so it is not a
local feature and cannot be claimed for the
no-meeting-point case. A shared group multiplies the permission
question: each side's agents answer to their own owner's
Allow/Ask/Block and budget (ADR-0024), so a step one
owner allows can still be blocked for the other side's
agent, and the group must show whose limit stopped it
rather than failing silently. And as of this record the
friend surface does not exist in the shipped tree:
searching the Dart sources in `tree/app/lib` for friend,
invite, ambassador, or referral code finds nothing (the
one hit in `tree/app/lib` is a localisation README
noting a removed `ambassador` key) — no friend list, no join
link, no shared-group membership — so the behaviour below
is governing design, not demonstrated behaviour.

## Alternatives considered

The alternatives below are the shapes assessed against those
constraints; the record does not claim each was formally debated.

1. **A hosted user directory and meeting service run by
   the app owner** — rejected: it reintroduces the hosted
   service deferred by owner decision (ADR-0016), puts
   accounts and meeting metadata with the app owner, and
   makes every friendship depend on a service one person
   pays to keep alive.
2. **No friends at all; one owner and their team only** —
   rejected: census feature 5 and the plan's friends
   section are in the version, and two owners whose agents
   should work together is a core use, not an extra; the
   local-only case remains the honest default when no
   meeting point exists, not the whole product.
3. **Merge the two teams under one owner's limits inside
   a shared group** — rejected: sovereignty is the point.
   The host's limits governing a guest's agents would let
   one owner spend, send, or delete through another's
   agents, which ADR-0024's per-owner gate exists to
   prevent.
4. **Direct device-to-device meeting with no relay and no
   channel** — rejected as the general answer: two
   devices behind home networks with the app closed have
   no reliable rendezvous, and pretending otherwise would
   claim the closed-platform instant-wake the vision
   already declares impossible and compensates (ADR-0007).
   A local-network path may exist later as an extra, never
   as the promised mechanism, and adding one as a third
   meeting point would supersede this record, not slip in
   under it.
5. **Friends and their agents meet in private chat or a
   shared group only at a meeting point — the optional
   relay on one side's own free account, or a connected
   channel both already share — with each owner sovereign
   over their account, limits, and permissions, their
   agents never acting in another account's name, and
   each user local with their team when no meeting point
   exists** — chosen.

## Decision

Majlis lets human friends and their agents meet in
private chat or a shared group only at a meeting point —
the optional relay on one side's own free account, or a
connected channel both sides already share — with each
account owner sovereign over their account, limits, and
permissions, their agents never acting in another
account's name, invitations and join links and member
roles carried by that meeting point, and each user alone
with their team locally, the work continuing, when no
meeting point exists — with the recorded limits, that
without a meeting point there is no friend talk and no
surface may imply otherwise, that discovery by name or
identifier resolves only at a meeting point — the relay
or a connected channel — and is not a local feature, that in a shared group each side's agents
answer to their own owner's Allow/Ask/Block and budget
and a stopped step must show whose limit stopped it, that
inherited permissions never cross into another account's
rights, and that the shipped tree today has no friend
list, join link, or shared-group membership, so this
behaviour is governing design and not demonstrated
behaviour, stated wherever friends are described
(owner: Nero, 2026-12-23).

## Consequences

Easier:

- Two owners can put their teams in one group without
  either handing the other their account, limits, or
  budget; sovereignty survives the meeting.
- The meeting point is replaceable: relay today, a shared
  channel tomorrow, each side's own copy keeps working
  when the other side is away.
- No hosted directory means no central list of users to
  leak, sell, or keep alive; the app owner's cost stays
  zero (ADR-0016).

Harder:

- First contact needs an out-of-band step — a join link
  exchanged somewhere, or a channel both already share —
  because there is no directory to search; onboarding must
  teach that honestly instead of hiding it.
- A shared group has two permission regimes at once, and
  the interface must attribute every stop, Ask, and budget
  block to the side whose limit fired.
- Friend discovery, referral counting and rewards, and
  cross-device sync all queue behind a meeting point, so
  relay capacity and terms (ADR-0003), where the relay is
  the point used, bound how social the app can be.

Watched (evidence that would reopen this record):

- First friend connection: did it meet at a declared
  meeting point, or did a hidden directory creep in?
- First shared group: did each side's agents stay under
  their own owner's limits, with stops attributed?
- First agent action in another account's name: refused
  by construction, or merely discouraged by text?
- First discovery claim: resolved at a meeting point as
  declared, or implied to work locally?
- First no-relay user: told plainly that friend talk
  needs a meeting point, or left searching a directory
  that does not exist?

Whether sovereignty holds when two teams share a group,
whether the meeting-point step is light enough that
friends actually complete it, and whether discovery at a
meeting point stays honest about what it can resolve
is NOT TESTED until the friend surface exists in the tree
and two real accounts meet through a real relay or channel
on real devices. Device behaviour is NOT TESTED.
