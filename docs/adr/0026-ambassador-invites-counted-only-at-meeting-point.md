# ADR-0026: Ambassador invites — sharing always, counting and rewards only at a meeting point

- Status: accepted (governing)
- Decision date: 2026-12-23 (the project plan of that day:
  its saved-decisions section gives the settings an
  ambassador section — a personal invite link, a
  distinctive identifier the user chooses, an invite code
  entered at registration, a referral dashboard counting
  who registered and whose agents actually connected
  through the relay, badges and levels, ready-made share
  texts without spam, and rewards the app owner
  determines — with the boundary in the same breath:
  locally alone, sharing without counting and without
  rewards; counting and rewards ride the relay)
- Record written: 2027-01-01 (twenty-sixth record under
  the `architecture_decision_records` rule in
  CONTRIBUTING.md; written retrospectively for an
  already-made decision, so the context below is
  reconstructed from project records —
  docs/PROJECT-PLAN.md and docs/FEATURE-CENSUS.md — not
  from memory alone, and it does not claim a formal
  debate took place)
- Owner: Nero (DreamScape Studio)
- Scope: how inviting new users works and what may be
  claimed for it — every user can share a personal invite
  link and ready-made share texts from an ambassador
  section in settings, with a distinctive identifier the
  user chooses and an invite code the invited person
  enters at registration; a referral dashboard, badges,
  and levels count only registrations and agent
  connections actually observed at a meeting point, the
  optional relay; rewards exist only as the app owner
  determines them, and no reward is promised before that
  determination. Counting's observer is the relay
  specifically: a connected channel is a meeting point
  for talk (ADR-0025), but channel-observed counting is
  outside this decision, and adding it would supersede
  this record, not slip in under it. Locally alone
  there is sharing only: no
  counting, no badges earned, no rewards, and no surface
  may imply otherwise. Out of scope: the relay itself and
  its capacity (ADR-0003), friends meeting and account
  sovereignty (ADR-0025, which names ambassador counting
  as a separate decision — this record is that decision),
  the local account registration itself (ADR-0008), price
  and payout (still an open owner decision, ADR-0016),
  and any advertising or paid acquisition. Overlap
  declared: ADR-0025 already governs why a meeting point
  is required at all; this record is the governing home
  for what the ambassador section may count and promise.
  ADR-0016's zero-operating-cost rule bounds this record:
  counting must not grow into a hosted service the app
  owner runs. Superseding any of these records requires
  re-checking the others, so the rule never survives
  silently in one after changing in another.
- Staleness trigger: re-check this record at the first
  referral counted with no relay observing it, at
  the first reward promised before the app owner has
  determined it, at the first badge or level granted for
  a registration whose agents never connected, at the
  first share text that sends unsolicited messages in the
  user's name, or at the first hosted counting service
  proposed to replace relay observation — whichever
  comes first.
- Supersedes: none. Superseded by: none.

## Context

The census carries the surface plainly: feature 257,
referral programme, buildable for personal use and
present in the reference app, whose shape is an invite
code plus connecting agents within a stated window. The
plan gives Majlis its own shape: an ambassador section
in settings with a personal invite link, a distinctive
identifier the user chooses, an invite code at
registration, a dashboard counting who registered and
whose agents actually connected through the relay,
badges and levels, ready-made share texts without spam,
and rewards determined by the app owner.

The reason counting needs a meeting point is the same
local-first shape as ADR-0025: there is no central
account database (ADR-0008) and no hosted service
(ADR-0016), so one copy of Majlis cannot observe a
registration happening on another device. The plan's
saved decisions list ambassador referral counting and
rewards among the five things that need a meeting point,
resolved by the optional relay or a connected channel;
for counting, the relay is the observer named, because
the dashboard counts agent connections made through it.
Sharing needs no observer, so sharing is always
available and counting is not — that asymmetry is the
decision, stated before any surface is built, so no
user is led to expect credit the app cannot see.

The limits are declared, not discovered later. Locally
alone: sharing without counting and without rewards.
Badges and levels therefore measure observed
registrations and real agent connections, never clicks,
sends, or claims. Rewards are undetermined until the
app owner determines them; the ambassador section may
show the mechanism, never an invented prize. A
distinctive identifier the user chooses is also a
privacy surface: the dashboard tells the inviter who
registered and whose agents connected, so what the
invited person reveals by entering a code must be plain
before they enter it. Self-invitation and manufactured
registrations are the obvious gaming path for any
counted programme, and counting only agent connections
actually observed at the relay is the declared brake,
not a proof against gaming. And as of this record the
ambassador surface does not exist in the shipped tree:
searching the Dart sources in `tree/app/lib` for
ambassador or referral code finds nothing (the one hit
in `tree/app/lib` is a localisation README noting a
removed `ambassador` key) — no invite link, no code
entry, no dashboard — so the behaviour below is
governing design, not demonstrated behaviour.

## Alternatives considered

The alternatives below are the shapes assessed against
those constraints; the record does not claim each was
formally debated.

1. **A hosted referral and counting service run by the
   app owner** — rejected: it reintroduces the hosted
   service deferred by owner decision (ADR-0016), puts a
   central list of who invited whom with the app owner,
   and makes every reward depend on a service one person
   pays to keep alive.
2. **No ambassador section at all** — rejected: census
   feature 257 and the plan's ambassador section are in
   the version, and users inviting friends is how a
   download with no advertising budget grows; sharing
   alone remains the honest local default, not the whole
   design.
3. **Count locally and trust the claim** — rejected: a
   count no meeting point observed is unverifiable, and
   badges or rewards granted on claims would reward
   manufactured registrations; the dashboard counts
   registrations and agent connections actually observed
   through the relay, or it counts nothing.
4. **Promise fixed rewards now to make the programme
   attractive** — rejected: rewards are the app owner's
   to determine, price and payout are still open owner
   decisions, and a promised prize the owner has not
   determined is a debt invented by a settings screen.
5. **An ambassador section in settings where sharing is
   always available, while counting, badges, levels, and
   rewards exist only for registrations and agent
   connections actually observed at the meeting point,
   with rewards only as the app owner determines them
   and share texts that never spam** — chosen.

## Decision

Majlis gives every user an ambassador section in
settings with a personal invite link, a distinctive
identifier the user chooses, an invite code entered at
registration, and ready-made share texts without spam,
while the referral dashboard, badges, and levels count
only who registered and whose agents actually connected
through the relay, and rewards exist only as the app
owner determines them — with the recorded limits, that
locally alone there is sharing without counting and
without rewards and no surface may imply otherwise, that
no badge or level is earned by clicks, sends, or
unobserved claims, that no reward is promised before the
app owner determines it, that what an invited person
reveals by entering a code is stated plainly before they
enter it, that counting observed agent connections is a
brake on gaming and not a proof against it, and that
the shipped tree today has no invite link, code entry,
or dashboard, so this behaviour is governing design and
not demonstrated behaviour, stated wherever the
ambassador section is described
(owner: Nero, 2026-12-23).

## Consequences

Easier:

- Every user can invite from day one, with or without a
  relay; growth does not wait for infrastructure.
- Counted credit rests on observed registrations and
  real agent connections, so badges mean something a
  claim cannot fake cheaply.
- No hosted counting service means no central
  who-invited-whom list to leak or keep alive; the app
  owner's cost stays zero (ADR-0016).

Harder:

- A user who shares without a relay earns nothing
  visible, and the section must say so plainly instead
  of letting them discover it after inviting everyone.
- The dashboard is a privacy surface in both directions:
  the inviter learns who registered, and the invited
  person's code entry must disclose that before it
  happens.
- Rewards stay undetermined until the owner decides
  them, so the programme's pull is badges and levels
  alone until then, and relay capacity and terms
  (ADR-0003) bound how much counting can be observed.

Watched (evidence that would reopen this record):

- First counted referral: observed at the relay as
  declared, or credited from a local claim?
- First badge or level: earned by a registration whose
  agents actually connected, or by sends and clicks?
- First reward shown: determined by the app owner, or
  invented by the surface?
- First code entry: told plainly what the inviter will
  see, or surprised afterwards?
- First local-only sharer: told plainly that sharing
  earns no count without a meeting point, or left
  expecting credit?

Whether observed counting resists gaming in practice,
whether badges and levels alone motivate sharing,
whether the disclosure at code entry is understood, and
whether rewards, once determined, stay inside the
zero-operating-cost model is NOT TESTED until the
ambassador surface exists in the tree and real
invitations are counted through a real relay on real
devices. Device behaviour is NOT TESTED.
