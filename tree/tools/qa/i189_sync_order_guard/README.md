# I-189 — Sync event ordering guard (`core-rust/sync_order_guard/`)

Fail-closed guard for Lamport-ordered sync events, exclusively in
`core-rust/sync_order_guard/`. Reviewer: Muse 10 (non-implementer, after
I-191). No self-closure, no overall PASS; acceptance and the I-00 gate are
Leader's.

## Behaviour

Events are ordered by `(lamport, actor)`: Lamport clock first, then actor
identity lexicographically as a deterministic tie-break, so every replica
derives the same total order from the same events. `SyncOrderGuard` is
constructed with the complete set of known actor identities and accepts an
event only when its order key strictly advances past the last accepted key.
It rejects, leaving its state exactly unchanged (fail closed, not wedged —
a later valid event is still accepted):

- unknown identity (actor not registered) → `OrderError::UnknownIdentity`
- duplicate exact `(actor, lamport)` already seen → `OrderError::Duplicate`
- backwards event (order key behind the last accepted key, including a
  same-Lamport actor that sorts earlier, and per-actor regression) →
  `OrderError::Backwards`

Also: empty actor set, blank identities and duplicate identity registration
are rejected at construction; `observe_all` applies a batch atomically (all
events or none); `next_local`/`tick` implement the Lamport tick (one past
the highest clock seen, failing closed at `u64::MAX`). There is deliberately
no reset/forget API, so already-seen events can never be silently re-allowed.

## Files

- `core-rust/sync_order_guard/Cargo.toml` — package `majlis-sync-order-guard`, no dependencies
- `core-rust/sync_order_guard/src/lib.rs` — guard implementation and 18 unit tests
- `core-rust/sync_order_guard/README.md` — this file
- `core-rust/sync_order_guard/MANIFEST.txt` — SHA-256 of the files above

## Commands and measured results

Toolchain: rustc/cargo 1.100.1.

```text
$ cargo test --offline
running 18 tests
test result: ok. 18 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out
Doc-tests: 0 passed; 0 failed
```

The same command was re-run from a clean extraction of the delivery ZIP
with the same result (18/18). Tests cover acceptance (first event, Lamport
advance across actors, same-Lamport tie-break in actor order, deterministic
compare, ordered batch, tick past highest seen) and rejection (unknown
identity, duplicate, backwards Lamport, same-Lamport earlier actor,
per-actor regression, empty/blank/duplicate identity registration,
non-atomic batch, internal batch duplicate, tick by unknown actor, clock
exhaustion) with state-unchanged assertions after rejections.

## NOT TESTED

- Integration with the real Majlis Rust tree / actual sync engine
- Persistence of seen-event state and crash recovery
- Concurrency / multi-writer ordering, network reordering beyond the guard
- Windows, production, Leader acceptance, I-00 merge
