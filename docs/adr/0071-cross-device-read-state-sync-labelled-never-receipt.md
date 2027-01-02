# ADR-0071: Cross-device read state sync in the complete version (elaborates ADR-0003 and ADR-0042 fragments) — the owner's own read markers follow their devices, labelled stale when unsynced, never a read receipt to anyone else, governing design not yet demonstrated

- Status: accepted (governing)
- Decision date: 2026-12-23 (the app vision of that
  day puts all 239 buildable features of the 279-feature
  census inside the one complete version, 256 of 279;
  cross-device read state sync is one of the buildable
  239. Its census neighbours are feature 265 watch and
  widgets, hard and deferred outside the 256, and
  feature 267 offline work and later sync, hard and
  already governed by ADR-0042, not re-decided here)
- Record written: 2027-01-01 (seventy-first record
  under the `architecture_decision_records` rule in
  CONTRIBUTING.md; written retrospectively for an
  already-made decision, reconstructed from
  docs/APP-VISION.md and docs/FEATURE-CENSUS.md
  feature 266 cross-device read state sync — buildable
  for personal use, partial at the reference
  application, reference only and not adopted — not
  from memory alone, and it does not claim a formal
  debate took place. Before writing, every prior record
  body, ADR-0001 to ADR-0070, was searched in English
  and Arabic for this decision: "read state", "unread",
  "cross-device", and their Arabic equivalents appear
  only in ADR-0003 naming cross-device sync among the
  surfaces that depend on the optional relay, in
  ADR-0025 queuing cross-device sync behind a meeting
  point, in ADR-0024 using "unread" for an approval
  nobody read, and in ADR-0070 naming this feature
  separate and not decided there. The governing
  fragments already stand in ADR-0003 (cross-device
  sync rides the user's own optional relay and degrades
  to local-only without it) and ADR-0042 (one sync
  protocol, stale states labelled, divergence never
  settled by silent overwrite) — so this is an explicit
  elaboration of those fragments, ADR-0003 and ADR-0042
  remain the originating governing records, linked both
  ways, and no second governing copy is created)
- Owner: Nero (DreamScape Studio)
- Scope: synchronising the owner's own read markers —
  which rooms and messages this owner has read, and
  the unread counts derived from them — between the
  owner's own devices and surfaces (app, web, PWA,
  terminal) in the complete version. Out of scope:
  read receipts or "seen" signals to friends, agents,
  or any other person, which this record does not
  decide and which never ride along by default;
  message delivery itself (ADR-0013, ADR-0003); the
  general offline sync protocol (ADR-0042); and watch
  and widgets (feature 265, deferred hard). Overlap
  declared, eight co-governing fragments enumerated
  for re-check on supersession: ADR-0003 optional
  relay — read markers cross devices only over the
  user's own relay or meeting point, sealed, and the
  app stays complete local-only without one; ADR-0042
  offline sync — one sync protocol carries read
  markers too, stale unread state labelled with its
  age, divergence never settled by silent overwrite;
  ADR-0019 local-first — read state is the user's own
  data and lives with the user, never on a studio
  server; ADR-0006 sealed envelope — markers for
  private rooms travel sealed like the messages, the
  relay learns no room contents from them; ADR-0025
  friends sovereign accounts — the meeting point
  named here is the owner's own relay meeting point
  for their own devices, never a route that carries
  read markers to a friend or their agents; ADR-0055
  off-the-record — a room excluded from agents stays
  excluded, its read markers wake no agent; ADR-0005
  Simple and Pro — unread state and its staleness are
  plain in Simple exactly as in Pro; ADR-0028 one
  home — one read-state store and one sync path, no
  per-surface unread counters drifting apart.
- Staleness trigger: re-check this record at the
  first read marker synced between two real devices,
  the first stale-unread label shown, the first
  proposal to show anyone else a read receipt, or the
  first product-text claim about read state sync —
  whichever comes first.
- Supersedes: none. Superseded by: none.

## Context

The census marks feature 266, cross-device read state
sync, buildable for personal use and partial at the
reference application; the reference examples are
reference only, not adopted, and no competitor design
is taken from them (ADR-0018). An owner who reads a
room on the phone and opens the desktop to the same
room still marked unread is being lied to by their own
app, and unread counts that differ per device train
the owner to ignore them — but read state is also
behavioural data: the moment it leaves the owner's
devices it can become a receipt that tells senders
when the owner read, and a relay that can read markers
learns which rooms are active and when (ADR-0003,
ADR-0006).

The tree today does not demonstrate this, and the
limit is stated plainly. Measured 2027-01-01: 66 Dart
files in tree/app/lib, and no read-state store, unread
counter, last-read marker, or read-receipt surface
among them. This is governing design, not demonstrated
behaviour, and product text must not claim read state
sync until a marker set on one device is shown
clearing the unread state on another.

Limits declared, not discovered later. Read markers
sync only between the owner's own devices; no friend,
agent, or sender learns from this feature that the
owner read anything, and a read receipt to others
would need its own owner decision superseding this
record. Without a relay or meeting point the feature
degrades to local-only per device and says so plainly
(ADR-0003). Unread state that has not synced is
labelled stale with its age, never presented as
current (ADR-0042). Marking a room unread again is an
explicit owner act that syncs as itself; a stale
device reconnecting never silently resurrects or
erases the owner's later explicit act.

Design still owed, none invented here: marker
granularity (room, thread, or message), how explicit
mark-unread and read-elsewhere conflicts settle when
clocks disagree, marker retention for deleted rooms,
and how counts render while a sync is partial.

## Alternatives considered

The alternatives below are shapes assessed against
those constraints; the record does not claim each was
formally debated.

1. **Per-device read state only, never synced** —
   rejected: the census feature is the sync itself,
   and divergent unread counts make the signal useless
   across the owner's own surfaces.
2. **Studio server holds read state** — rejected:
   custody of behavioural data and operating cost, the
   hosted model refused by ADR-0003 and ADR-0019.
3. **Sync markers and tell senders (read receipts by
   default)** — rejected: turns the owner's own
   bookkeeping into surveillance of the owner, never
   decided, and not what the census feature names.
4. **Owner's markers sync sealed over the owner's own
   relay, stale labelled, receipts never implied** —
   chosen.

## Decision

Majlis synchronises the owner's own read state across
the owner's devices in the complete version — with the
recorded limits, that markers cross only over the
user's own optional relay or meeting point and sealed,
that without one the app stays complete local-only and
says so, that unsynced unread state is labelled stale
with its age and never presented as current, that an
explicit mark-unread syncs as itself and is never
silently overwritten by a stale device, that no friend,
agent, or sender learns the owner read anything from
this feature and a read receipt would need its own
superseding owner decision, that Simple shows unread
state and staleness exactly as Pro, that this is
governing design not yet demonstrated (66 Dart files,
no read-state surface), and that no read-state claim
may appear in product text until a marker set on one
device is shown clearing unread state on another
(owner: Nero, 2026-12-23).

## Consequences

Easier:

- Unread counts mean the same thing on every surface
  the owner opens, so the signal can be trusted.
- Reading on one device finishes the job everywhere,
  with no re-reading to clear badges.

Harder:

- Marker conflicts between an explicit mark-unread
  and a read on another device must settle visibly,
  not by whichever clock is ahead.
- Sealed markers must not leak room activity to the
  relay through timing or size.

Watched (evidence that would reopen this record):

- First synced marker: cleared everywhere, or a badge
  surviving on one surface?
- First offline stretch: stale unread labelled with
  its age, or presented as current?
- First receipt proposal: its own owner decision, or
  smuggled in as part of sync?

Read marker sync, stale labelling, mark-unread
settling, and partial-sync counts are NOT TESTED until
shown working. Device behaviour is NOT TESTED.
