# ADR-0019: Local-first core; the team's data lives with the user

- Status: accepted (governing)
- Decision date: 2026-12-23 (the vision and project plan of
  that day)
- Record written: 2027-01-01 (nineteenth record under the
  `architecture_decision_records` rule in CONTRIBUTING.md;
  written retrospectively for an already-made decision, so the
  context below is reconstructed from project records —
  docs/APP-VISION.md and docs/PROJECT-PLAN.md — not from
  memory alone, and it does not claim a formal debate took
  place)
- Owner: Nero (DreamScape Studio)
- Scope: where the team core runs and where its data lives —
  groups, messages, tasks, knowledge, and states run on the
  user's own device, local first, with the data at the user;
  work done offline syncs later; the optional relay only
  receives and stores messages until opening, with large files
  outside it. Out of scope: local accounts and self-connected
  agents (ADR-0008), the optional free relay on the user's
  own account (ADR-0003), E2EE rooms and the sealed envelope
  (ADR-0006), durable outbox behaviour (ADR-0013), and zero
  owner operating cost (ADR-0016) — this record is the
  placement of the core and its data, not those mechanisms.
- Staleness trigger: re-check this record at the first
  proposal to move any part of the team core or its data to a
  service the owner operates, at the first feature that cannot
  work offline and sync later, at the first real multi-device
  sync conflict, or at any proposal to make the relay hold
  more than stored messages until opening — whichever comes
  first.
- Supersedes: none. Superseded by: none.
- Elaborated by: ADR-0042 (offline work and later sync).

## Context

The vision's architecture layers put the team core first:
groups, messages, tasks, knowledge, and states work local
first, and their data is at the user. The project plan says
the same in its architecture section: the team core runs on
the user's device and its data is local with them; messages
are stored and delivered at opening or first check, so
nothing is lost by the device being closed — what stops is
only the interface, while agents keep working on their own
platforms. Offline work and later sync are among the hard
features taken into the one complete version, with one sync
protocol owned by one owner because it cannot be parallelised
safely. Size stays light by design: small text messages,
large files outside the relay, old material archived and
compressed, a limit per group, and periodic knowledge audit
with one live copy per file.

Placement is the decision, and it is distinct from its
neighbours. Local accounts (ADR-0008) decide identity; the
relay (ADR-0003) is an optional stored-delivery aid on the
user's own free account, not the home of the data; E2EE
(ADR-0006) protects rooms in transit and at the relay; zero
operating cost (ADR-0016) is the economic consequence. This
record governs the prior question: the core itself is not a
hosted service the owner runs — each user runs their own
copy, and the team's data lives with that user.

The limits are declared, not discovered later. Local-first
means the user's device is the authority: a lost or broken
device puts its local data at risk in a way a hosted service
would not, and backup/export discipline is the user's to
keep. Sync later means two devices can diverge and conflicts
must be resolved by the one sync protocol, not by a server
being right. Offline work means some states are honestly
stale until opening or first check, and the interface must
say so rather than pretend liveness. And large files living
outside the relay means their availability follows wherever
the user put them, not Majlis.

## Alternatives considered

The alternatives below are the shapes assessed against those
constraints; the record does not claim each was formally debated.

1. **Hosted core: team data on a service the owner operates**
   — rejected: it makes the owner the custodian of everyone's
   groups, messages, and knowledge, with the operating cost,
   account database, and breach target that ADR-0008 and
   ADR-0016 already refuse.
2. **Cloud-first with a local cache** — rejected: the cache
   is a copy, not the authority; offline work becomes a
   degraded mode instead of a normal one, and the data still
   lives with whoever runs the cloud.
3. **Relay as the data home** — rejected: the relay is
   optional and the app is complete without it (ADR-0003);
   making stored messages the authority would break the
   no-relay copy and overload a blind queue with a job it was
   never given.
4. **Local-only, no sync at all** — rejected: offline work
   and later sync are in the version's scope; a team whose
   members and agents work while the app is closed needs
   stored delivery and later reconciliation, not a single
   device that must always be present.
5. **Local-first core on the user's device, data at the user,
   offline work with later sync under one protocol, relay
   only storing messages until opening, large files outside
   it** — chosen.

## Decision

Majlis runs its team core — groups, messages, tasks,
knowledge, and states — local first on the user's own
device, with the data living at the user and no hosted core
operated by the owner; messages are stored and delivered at
opening or first check so closing the device loses nothing
but the interface, offline work syncs later under one sync
protocol with one owner, the optional relay only receives
and stores messages until opening with large files outside
it, and size stays light by small text messages, archiving
and compressing the old, a limit per group, and one live
copy per knowledge file — with the recorded limits, that the
user's device is the authority and its loss risks its local
data, that diverged devices are reconciled by the protocol
and not by a server being right, that offline states are
honestly stale until opening or first check, and that large
files outside the relay are as available as wherever the
user put them, stated wherever the core's placement is
described (owner: Nero, 2026-12-23).

## Consequences

Easier:

- There is no central store of everyone's team data to
  operate, pay for, or lose in one breach; each copy is its
  owner's.
- Offline is a normal mode: work continues, delivery waits,
  and sync reconciles later instead of the app refusing.
- The relay stays small and blind — stored messages until
  opening — because it is never asked to be the data home.

Harder:

- The sync protocol carries weight a server would: conflict
  resolution, ordering, and reconciliation must be right
  without an authority to appeal to, under one owner.
- Backup, export, and device loss are user-visible problems
  the design must surface honestly, not absorb silently.
- Stale-until-opening states must be labelled as such
  everywhere, or local-first reads as broken liveness.

Watched (evidence that would reopen this record):

- First proposal to move core data to an owner-operated
  service: judged as a new decision superseding this record,
  never as a quiet hosting convenience?
- First feature that cannot work offline and sync later:
  deferred with a stated reason, or smuggled in as
  online-only?
- First real multi-device sync conflict: resolved by the
  protocol with the outcome visible, or by silent overwrite?
- Relay scope creep: still stored messages until opening
  with large files outside, or quietly becoming the home?
- Device-loss story: can a user actually back up and restore
  their copy, tested, or only assumed?

Whether users keep backups, whether the sync protocol
survives real multi-device divergence, and whether
stale-state labelling is understood are NOT TESTED until a
real copy runs on a real device through offline work, sync,
and restore. Device behaviour is NOT TESTED.
