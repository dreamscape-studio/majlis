# ADR-0042: Offline work and later sync, hard in the complete version (elaborates ADR-0019 and ADR-0013 fragments) — offline is a normal mode, stale states labelled, divergence reconciled visibly never by silent overwrite, governing design not yet demonstrated

- Status: accepted (governing)
- Decision date: 2026-12-23 (the app vision of that day
  lists offline work and later sync among the 17 hard
  features inside the one complete version, 256 of 279;
  the project plan carries it in its hard-17 build block)
- Record written: 2027-01-01 (forty-second record under
  the `architecture_decision_records` rule in
  CONTRIBUTING.md; written retrospectively for an
  already-made decision, reconstructed from
  docs/APP-VISION.md, docs/PROJECT-PLAN.md, and
  docs/FEATURE-CENSUS.md feature 267 — hard, missing at
  the reference application, reference only and not
  adopted — not from memory alone, and it does not claim
  a formal debate took place. Before writing, every
  prior record body, ADR-0001 to ADR-0041, was searched
  for this decision. It is already governed in brief by
  two fragments: ADR-0019 (local-first core) decides
  offline work syncs later under one sync protocol,
  states honestly stale until opening, diverged devices
  reconciled by the protocol not a server; ADR-0013
  (durable outbox) decides a message is never silently
  lost to a closed app or dead network. Those remain
  the originating governing records; this record
  elaborates only what offline work may never claim and
  design still owed, never a second governing copy, and
  where readings differ all three are re-checked
  together)
- Owner: Nero (DreamScape Studio)
- Scope: working with no connection and reconciling
  later — what the user may do offline, how stale
  states are shown, how divergence between copies is
  settled, and what sync may never silently do. Out of
  scope: placement of the core and its data (ADR-0019),
  outbox durability mechanics (ADR-0013), the optional
  relay as stored-delivery aid (ADR-0003), large files
  outside the relay (ADR-0027), and agents working
  app-closed on their own platforms (ADR-0007), which
  is their liveness, not this device's sync. Overlap
  declared: ADR-0022 already requires honest silence
  and unconfirmed-never-disconnected status, so an
  offline copy never reports an agent or peer as gone
  merely because this device cannot reach them;
  ADR-0010 already forbids fake-resolved approvals, so
  an approval made offline is recorded as made and
  syncs as itself, never backdated or silently dropped
  on conflict; ADR-0028 one home: one sync protocol,
  not a second reconciliation path per feature.
- Staleness trigger: re-check this record at the first
  offline-capable surface shipped, at the first real
  multi-device divergence, at the first conflict the
  protocol cannot settle without the owner, or at any
  proposal for an online-only feature — whichever
  comes first.
- Supersedes: none. Superseded by: none.
- Elaborated by: ADR-0071 (cross-device read state sync).

## Context

The vision takes offline work and later sync into the
complete version as one of the 17 hard features: the
team core is local first, messages are stored and
delivered at opening or first check, and closing the
device loses only the interface. The census marks
feature 267 hard and missing at the reference
application; its listed reference mechanism is
reference only, not adopted, and no competitor sync
design is taken from it (ADR-0018).

The tree today does not demonstrate this. Measured
2027-01-01: 66 Dart files in tree/app/lib; no sync
protocol code exists — a comment in main.dart says a
store stays in-memory until the sync slice wires the
real store, other sync mentions are a save-manager
backend note, a recovery-key comment, and a pagination
guard, and offline appears as a knowledge-list stale
banner over its repository, not as offline work with
later reconciliation. This is
governing design, not demonstrated behaviour, and
product text must not claim offline work or sync
until implemented and tested.

Limits declared, not discovered later. Offline work
means this copy can diverge from every other copy —
the owner's second device, a friend's meeting point,
an agent's stored deliveries — and later sync must
reconcile without a server being right. Some acts
cannot complete offline at all: anything needing a
live route, a fresh permission answer, or another
party's present consent waits, labelled waiting, and
is never shown as done. Stale is a state to label
with its age, not a defect to hide. And sync itself
can fail halfway; a partial sync is declared partial,
with what did and did not cross named, never rounded
up to synced.

Design still owed, none invented here: the sync
protocol itself (ordering, identity of records,
tombstones for deletions), the conflict rule per data
kind (messages, tasks, knowledge, approvals, rules),
what the owner is asked versus what settles
automatically, partial-sync resume, clock disagreement
between devices, and backup/restore interplay with a
diverged copy.

## Alternatives considered

The alternatives below are shapes assessed against
those constraints; the record does not claim each was
formally debated.

1. **Online-only, refuse work without a connection** —
   rejected: offline work is in the version's scope,
   and a local-first core that refuses offline is a
   hosted app with a cache (ADR-0019).
2. **Last writer wins by wall clock, silently** —
   rejected: clocks disagree, and silent overwrite
   loses the other copy's work without a trace; the
   owner cannot audit what vanished.
3. **Server arbitrates conflicts** — rejected: there
   is no hosted core to arbitrate (ADR-0019, ADR-0016);
   the relay stores messages until opening and is
   never the authority (ADR-0003).
4. **Fork forever: each copy keeps its own truth** —
   rejected: one team, one governing copy of rules and
   tasks (ADR-0034, ADR-0021); permanent divergence is
   two teams pretending to be one.
5. **Offline as a normal mode under one sync
   protocol: work recorded locally, stale labelled,
   divergence reconciled visibly, unsettleable
   conflicts put to the owner, partial sync declared
   partial** — chosen.

## Decision

Majlis treats offline work and later sync as one hard
feature of the complete version elaborating ADR-0019
and ADR-0013: the user keeps working on their own
copy with no connection, every act recorded locally
and none silently lost, states that may be stale are
labelled stale with their age and acts that need a
live route or another party's present consent wait
labelled waiting and are never shown done, and on
reconnection one sync protocol reconciles divergence
visibly — never by silent overwrite, never by a
server or the relay being right, conflicts it cannot
settle put to the owner with both sides shown, a
partial sync declared partial with what crossed and
what did not named — with the recorded limits, that
this is governing design not yet demonstrated in the
tree, that the protocol, per-kind conflict rules, and
partial-sync resume are design still owed, and that
no offline or sync claim may appear in product text
until implemented and tested (owner: Nero,
2026-12-23).

## Consequences

Easier:

- A dead network or closed app interrupts delivery,
  not work; the user's copy stays usable and honest
  about what is waiting.
- Conflict handling has one home and one rule —
  visible reconciliation — instead of each feature
  inventing its own overwrite.
- The relay stays a blind stored-delivery aid because
  reconciliation lives in the protocol on the user's
  copies, not in a hosted authority.

Harder:

- The protocol carries ordering, deletion, and
  conflict weight a server would, across data kinds
  with different honest rules.
- Every surface must label staleness and waiting
  correctly in 14 languages, or offline reads as
  broken liveness.
- Owner-asked conflicts must be rare and legible, or
  sync becomes a chore the user learns to dread.

Watched (evidence that would reopen this record):

- First offline surface shipped: stale and waiting
  labelled everywhere, or liveness faked?
- First real divergence: reconciled visibly with both
  sides recoverable, or something silently overwritten?
- First unsettleable conflict: put to the owner
  legibly, or settled by clock behind their back?
- First partial sync: declared partial with the
  remainder named and resumable, or rounded up?
- First online-only proposal: deferred with a stated
  reason under this record, or smuggled in?

Offline work, later sync, conflict settling, partial
sync, and staleness labelling are NOT TESTED until a
real copy works offline on a real device, diverges,
and reconciles. Device behaviour is NOT TESTED.
