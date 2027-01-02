# ADR-0007: Agents keep working with the app closed, by scheduled check-ins and stored delivery

- Status: accepted (governing)
- Decision date: 2026-12-23
- Record written: 2027-01-01 (seventh record under the
  `architecture_decision_records` rule in CONTRIBUTING.md; written
  retrospectively for an already-made decision, so the context below
  is reconstructed from project records — `docs/APP-VISION.md`,
  `README.md`, and ADR-0003 — not from memory alone, and it does
  not claim a formal debate took place)
- Owner: Nero (DreamScape Studio)
- Scope: continuity of agent work and message delivery while the
  user's app or device is closed: agents running on their own
  platforms, scheduled agent check-ins, stored messages delivered
  at the first check or next open, busy-on-task status with an
  updatable ETA, and the optional free relay (ADR-0003) as an
  extra continuity layer. Out of scope: instant wake inside a
  closed platform that does not support it (declared impossible
  and compensated, ADR-0004), agents that run only on the user's
  own device (they cannot run while that device is off, and must
  be described so), and any hosted always-on service, which the
  owner deferred on 2026-12-23.
- Staleness trigger: re-check this record at the first real-device
  app-closed run, at any platform offering (or withdrawing) an
  official wake/push path for connected agents, at the first real
  relay deployment (ADR-0003), or at any proposal for a hosted
  always-on tier — whichever comes first.
- Supersedes: none. Superseded by: none.

## Context

The vision dated 2026-12-23 states the product promise plainly:
"Agents keep working when the app is closed" (`README.md`), and
its closed-device section gives the mechanism, not magic. The
agents themselves run on their own platforms, so their work does
not stop when the user's device closes; what stops is only the
app's interface. Each agent has a scheduled check-in — a pattern
the vision records as tried in the owner's studio — so work
continues with no device open, and messages are stored and
delivered at the first check, so nothing is lost
(`docs/APP-VISION.md`, closed-device section).

Presence is part of the same decision. A busy-on-task status with
an updatable estimated time keeps a working agent from being read
as absent; a wrong estimate raises no false alarm, and only long
silence with no update raises a notice, at which point the state
is "unconfirmed", never "disconnected". Closed platforms without
an official connection are covered by the same scheduled check
plus the relay, at honestly declared lower speed. The optional
free relay on the user's own account (ADR-0003) is an extra
continuity layer for those who want it; the app is complete
without it, and without any server at all messages are stored
locally and delivered on open.

The honest limit is recorded in the vision itself and binds how
this decision may be described: instant wake inside a closed
platform that does not support it is one of the 2 declared-
impossible features, compensated by the short scheduled check,
the busy status, and stored messages — never claimed as solved.
An approval box at an agent still pauses that step and notifies
the leader; app-closed work never executes an approval-gated
step on its own. This record governs the decision and its
description; it does not upgrade those limits.

## Alternatives considered

The alternatives below are the shapes assessed against those
constraints; the record does not claim each was formally debated.

1. **App must stay open for agents to work** — rejected: it
   breaks the product promise and the team model; the owner
   cannot keep a device awake for a team that works while they
   sleep, and the agents' own platforms already keep running.
2. **Hosted always-on service run by the app owner** — rejected
   for now: the owner deferred the hosted subscription on
   2026-12-23 (ADR-0003, ADR-0004); it adds server cost, account
   support, and custody of user data that the download model
   deliberately avoids, and it returns only by a new owner
   decision.
3. **Claim instant wake everywhere** — rejected: inside a closed
   platform without support it is declared impossible; claiming
   it would be a false promise, so the compensation (short
   scheduled check, busy status with ETA, stored delivery) is
   declared instead, with lower speed stated honestly.
4. **Relay required for app-closed work** — rejected: the relay
   is optional on the user's own free account and the app is
   complete without it (ADR-0003); scheduled check-ins plus
   stored delivery carry the promise alone, and the relay only
   adds continuity.
5. **Agents work app-closed by scheduled check-ins and stored
   delivery, busy status with updatable ETA, optional relay as
   extra continuity, instant-wake limit declared** — chosen.

## Decision

Agents keep working while the user's app or device is closed —
they run on their own platforms, check in on a schedule, and
stored messages are delivered at the first check or next open so
nothing is lost, with busy-on-task status and an updatable ETA
instead of false absence, the optional free relay (ADR-0003) as
extra continuity only, and the recorded limits — no instant wake
inside a closed platform without support, honestly declared
lower speed there, local-only agents cannot run while their
device is off, and approval-gated steps pause rather than
execute — stated wherever the feature is described (owner: Nero,
2026-12-23).

## Consequences

Easier:

- The team model survives the owner's sleep and a closed device:
  work, reviews, and deliveries continue on the agents' own
  platforms, and the app catches up from stored messages.
- No always-on server is needed for the promise, so the download
  model keeps zero owner operating cost and user data stays with
  the user (ADR-0003, ADR-0004).
- Presence stays honest without a live connection: busy status
  plus ETA, silence read as unconfirmed, never as disconnected.

Harder:

- Latency is real on closed platforms: a short scheduled check
  is not instant, so task design, numbered bounded work, and
  review queues must tolerate check-in cadence instead of
  assuming live chat.
- Stored delivery must be durable and replay-safe across app
  restarts and relay redelivery; a lost or double-delivered
  message breaks the "nothing is lost" half of the promise.
- Every platform's background rules differ, so app-closed
  behaviour needs per-platform evidence; a desktop promise does
  not prove a phone promise.

Watched (evidence that would reopen this record):

- First real-device app-closed run: do check-ins fire, stored
  messages arrive once, and busy status stay truthful with the
  app closed and the device asleep?
- Any platform adding or removing an official wake/push path:
  the declared-impossible compensation changes only by that
  evidence, recorded by superseding this record.
- First real relay deployment (ADR-0003): does stored delivery
  through the relay keep the nothing-lost promise under its free
  limits?
- Any proposal for a hosted always-on tier, or for executing
  approval-gated steps while the owner is away: that is a new
  owner decision superseding this record, never a quiet
  exception.

Whether this record discipline changes outcomes in practice is
NOT TESTED until the watch items above are revisited against it.
Real-device app-closed behaviour, per-platform background
limits, relay stored delivery under load, and check-in cadence
on closed platforms are also NOT TESTED.
