# I-174 — Rust sync cursor guard (`core-rust/`)

Fail-closed guard for a monotonically advancing sync cursor, for Muse 2's
exclusive lane I-01 (`core-rust/`). Reviewer: Muse 10 (non-implementer).
No self-closure, no overall PASS; acceptance and the I-00 gate are Leader's.

## Behaviour

`SyncCursorGuard` accepts a new cursor value only when it strictly advances
past the last accepted value and does not exceed a declared limit. It
rejects, leaving its state exactly unchanged (fail closed, not wedged — a
later valid value is still accepted):

- regression (`next < last`) → `CursorError::Regression`
- repeat with no progress (`next == last`) → `CursorError::RepeatWithoutProgress`
- value above the declared limit (`next > limit`) → `CursorError::ExceedsLimit`

Also: a zero limit is rejected at construction; restoring a persisted
checkpoint (`from_checkpoint`) validates it against the limit instead of
clamping; `observe_all` applies a batch atomically (all values or none).
There is deliberately no reset API, so already-seen positions can never be
silently re-allowed.

## Files

- `core-rust/Cargo.toml` — package `majlis-sync-cursor-guard`, no dependencies
- `core-rust/src/lib.rs` — guard implementation and 13 unit tests
- `core-rust/README.md` — this file
- `core-rust/MANIFEST.txt` — SHA-256 of the files above

## Commands and measured results

Toolchain: rustc/cargo 1.100.1.

```text
$ cargo test --offline
running 13 tests
test result: ok. 13 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out
Doc-tests: 0 passed; 0 failed
```

The same command was re-run from a clean extraction of the delivery ZIP
with the same result (13/13). Tests cover acceptance (first observation,
strict advance, exactly-at-limit, valid checkpoint restore, valid batch)
and rejection (regression, repeat, over-limit, zero limit, over-limit
checkpoint, non-atomic batch) with state-unchanged assertions after each
rejection.

## NOT TESTED

- Integration with the real Majlis Rust tree / actual sync engine
- Persistence of the checkpoint itself (disk format, crash recovery)
- Concurrency / multi-writer cursor sharing
- Windows, production, Leader acceptance, I-00 merge
