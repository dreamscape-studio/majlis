# ADR-0013: Durable outbox — a message is never silently lost

- Status: accepted (governing)
- Decision date: 2026-12-23 (offline work and later sync is in
  the launch scope set at project start; the journal/outbox was
  integrated and hardened in slices through 2027-01-01, which is
  implementation evidence, not a new decision)
- Record written: 2027-01-01 (thirteenth record under the
  `architecture_decision_records` rule in CONTRIBUTING.md;
  written retrospectively for an already-made decision, so the
  context below is reconstructed from project records — the
  vision scope line, the README integrated-status line, and the
  shipped outbox, policy, controller, and screen code — not from
  memory alone, and it does not claim a formal debate took
  place)
- Owner: Nero (DreamScape Studio)
- Scope: every outgoing chat envelope and every failure notice
  about one. An envelope is journaled before any send attempt,
  carries an idempotency key, retries under a bounded policy,
  and ends in exactly one visible state while the app lives:
  accepted, still pending, dead-lettered with retry and discard offered, or
  discarded by the user's explicit confirmed choice. A failure
  the user has not seen is held by the controller and surfaced
  on the next screen, never dropped with a disposed screen.
  Out of scope: relay-side storage and delivery (ADR-0003),
  envelope cryptography (ADR-0006), approval decisions
  (ADR-0010), and any server-side queue, which returns only by
  a new owner decision.
- Staleness trigger: re-check this record at the first real
  relay deployment, at the first on-device offline-to-online
  session, at the first proposal to drop or auto-expire a dead
  letter, at the first journal-format change, or at the first
  send path that bypasses the outbox — whichever comes first.
- Supersedes: none. Superseded by: none.
- Elaborated by: ADR-0042 (offline work and later sync).

## Context

Majlis agents work app-closed and delivery is stored, not
instant (ADR-0007), and the relay is optional and user-owned
(ADR-0003), so the sending device is the only place that can
guarantee an outgoing message survives a crash, a closed app,
or a dead network. The vision scope includes offline work and
later sync, and the README integrated-status line records chat
on envelope v2 with a durable replay journal/outbox. That
placement matters: losing a composed message silently is worse
than delivering it late, because the user believes an agent was
told something it never received.

The shipped mechanism (`tree/app/lib/features/chat/outbox.dart`)
is persist-before-send: `enqueue` appends the journal record
before the entry enters the pending map, and a duplicate
idempotency key across pending, done, or dead is refused
rather than double-sent. Every state change is journal-first —
attempt counts, requeue, and abandon are appended before memory
mutates, so memory never diverges from restart replay.
`dead_letter_policy.dart` bounds retry at 5 attempts with
backoff from 1 second doubling to a 60 second cap; exhaustion
moves the envelope to the dead-letter map, it does not delete
it. The screen shows dead letters in a banner with per-envelope
retry and a confirmed discard, and the controller holds
send, retry, discard, and refresh failure notices across screen
disposal and remount, re-deriving them live on every outcome,
so a failure that lands after the user navigates away is still
announced on return. The flutter chat suite
evidence behind these slices is widget and unit evidence, not a
device.

The limits are part of the decision. Durability is only as
strong as the journal store beneath it, and no durable store is
wired in the shipped app yet: the only construction in lib is
the controller's in-memory default, and routing ships that
loopback default, so the journal as shipped does not survive a
restart at all — wiring a real on-device store is NOT DONE YET,
and its behaviour under OS kill, storage-full, and corruption
is NOT TESTED. Likewise the backoff schedule is defined by the
policy but not yet scheduled by any caller: flush never delays,
so retries happen on the next send or retry flush, not on a
timer. Held failure
notices are in-memory only: after a restart a dead letter
still shows in the banner, which is the honest state, but a
message that failed before it was ever queued is gone with no
notice, and peer-mode composed text is deliberately never
persisted as plaintext, so a restart before relay acceptance
honestly shows no bubble. Retry is bounded, so a permanently
refused envelope waits for the user; nothing auto-expires, and
a dead letter the user ignores stays visible forever, which is
the chosen cost. Exactly-once is not claimed: an acknowledgement
lost after acceptance can resend under the same idempotency
key, and deduplication then depends on the receiving side
honouring that key, which is NOT TESTED against a real relay.

## Alternatives considered

The alternatives below are the shapes assessed against those
constraints; the record does not claim each was formally debated.

1. **Send directly, retry in memory only** — rejected: closing
   the app or an OS kill loses the message silently, which is
   exactly the failure this record exists to prevent, and
   app-closed agent work (ADR-0007) makes long gaps normal.
2. **Retry forever until accepted** — rejected: a permanently
   refused envelope would spin against the relay and the
   battery forever, and the user would never be told; bounded
   retry with a visible dead letter hands the decision back.
3. **Drop after the retry budget, show a toast** — rejected: a
   transient notice is not a state the user can act on later,
   and the composed content would be unrecoverable; the dead
   letter keeps retry and discard available until chosen.
4. **Server-side queue as the durability guarantee** —
   rejected: there is no studio-operated server in the
   download model (ADR-0003, ADR-0008), and the user's own
   relay may be absent, so the guarantee must live on the
   sending device.
5. **Persist-before-send journal, idempotency key, bounded
   retry, dead letter with retry/discard, controller-held
   failure notices, limits declared** — chosen.

## Decision

Majlis never silently loses an outgoing message: every
envelope is journaled before any send attempt under an
idempotency key, attempts at most 5 sends with a defined backoff capped
at 60 seconds that no caller schedules yet, then waits as a visible dead letter offering
retry or explicitly confirmed discard, and every send, retry,
discard, or refresh failure is held by the controller and
announced on the next screen even if it landed after the user
navigated away, with the recorded limits, that no durable
journal store is wired in the shipped app yet and the in-memory
default does not survive a restart, on-device durability under
OS kill, storage-full, and corruption being NOT TESTED, that held notices are in-memory only and a
never-queued message or unaccepted peer-mode text does not
survive a restart, that nothing auto-expires and an ignored
dead letter stays visible, and that exactly-once delivery is
not claimed and resend deduplication against a real relay is
NOT TESTED, stated wherever the delivery claim is described
(owner: Nero, 2026-12-23).

## Consequences

Easier:

- A crash, a closed app, or a dead network delays a message;
  it does not erase it, and restart replay rebuilds the exact
  pending and dead state from the journal.
- Every failure has a visible, actionable state, so support
  and debugging start from what the banner and notices show,
  not from a user's memory of a toast.
- Idempotency keys make retry and resend safe to attempt
  aggressively within the bounded policy.

Harder:

- The journal is a format that must be replayed forever;
  changing it needs migration or a superseding record, and an
  old app meeting a newer journal kind can fail rather than
  degrade.
- Never dropping means never tidying: dead letters and held
  notices accumulate until the user acts, and every new send
  path must join the outbox or it breaks this record quietly.
- The notice-holding discipline is subtle — disposal, remount,
  controller swap, and concurrent flush and poll all race it —
  and each race needs its own test, as the slice history shows.

Watched (evidence that would reopen this record):

- First on-device offline session: compose offline, kill the
  app, relaunch, reconnect — does the envelope deliver once,
  and does the banner tell the truth at every step?
- First real relay deployment: acknowledgement loss and resend
  under the same idempotency key deduplicated by the receiver,
  or a duplicate delivered?
- Journal growth and corruption: replay time and behaviour on
  a truncated or corrupted final line, storage-full on append.
- First proposal to auto-expire, cap, or silently drop a dead
  letter: the user-visible cost named, new owner decision.
- Any send path found bypassing the journal is this record
  being broken, caught by review or by a planted test.

Whether this record discipline changes outcomes in practice is
NOT TESTED until the watch items above are revisited against
it. On-device durability, real-relay deduplication, and
TalkBack announcement of the held notices are also NOT TESTED.
