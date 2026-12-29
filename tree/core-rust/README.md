# core-rust — Majlis core domain (lane I-01)

Owner: Muse 2 (architect). Reviewer: DreamScape Muse 10 (non-executor).
Paths: `core-rust/` only. Standard library only — zero dependencies,
zero network, no secrets.

## What it models

- **Account lifecycle**: Active → Suspended → Active; Closed is terminal
  and refused while open work or non-retired agents remain; closing twice
  is `AlreadyClosed`, never a silent success.
- **Agent lifecycle**: Registered → Active ⇄ Paused → Retired (terminal,
  refused with open work). Presence (Online/Busy/Away/Offline) is driven by
  heartbeats on a caller-supplied logical clock; a stale heartbeat reads as
  Offline, and retired agents are always Offline.
- **Task lifecycle**: Open → Claimed → InProgress → Submitted →
  Accepted/Rejected (rejected work can restart) → Closed, plus Cancelled.
  Only the assignee starts/submits; only a non-executor judge (the named
  reviewer when set) accepts/rejects.
- **Evidence-gated submission**: no evidence, no submission. Evidence hashes
  must be canonical lowercase hex SHA-256 (64 chars); duplicate hashes per
  task are refused.
- **No-double-closure**: a task closes exactly once, from Accepted only;
  `closure_count` stays 1 and any second close/cancel is `AlreadyClosed`.
- **Delegation**: assignee-to-active-agent only, no self-delegation, depth
  capped at 3 (`MAX_DELEGATION_DEPTH`), expiry on the logical clock returns
  the task to the delegator, revoke does the same immediately, and closing
  a task completes its active delegations.
- **Audit events**: every successful mutation appends one event with a
  monotonic sequence number; failed mutations change nothing and append
  nothing.
- **Persistence-facing model**: deterministic snapshot bytes
  (`majlis-core-snapshot v1`, tab-separated, escaped) with byte-identical
  roundtrip, plus a `SnapshotStore` trait and `InMemoryStore`, so a real
  database/object store can sit behind the domain without changing rules.
  IDs and event sequence survive restore without collision.

Time is always a caller-supplied logical tick (`u64`); the core never reads
a wall clock, so every rule is replayable in tests.

## Commands and measured results (executor, 2026-12-24)

Toolchain: rustc/cargo 1.100.1 (workspace-local install).

```sh
cargo test --offline --manifest-path core-rust/Cargo.toml
```

Result: **20 passed, 0 failed** (integration tests in `tests/core.rs`;
0 unit tests, 0 doc-tests). Coverage: full lifecycle + no-double-closure,
evidence gate, hash shape/duplicates, self-review refusal, named-reviewer
enforcement, presence staleness, delegation move/revoke/depth cap/expiry,
account closure guards, suspended-account blocks, retired-agent terminal
state, assignee-only start/submit, failed-mutation event silence, snapshot
byte-identical roundtrip, store roundtrip, garbage-restore rejection, ID
uniqueness after restore, empty-name refusal, close-requires-acceptance.

## NOT_TESTED / NOT_RUN (explicit)

- NOT_TESTED: real database/object-store durability (only the snapshot
  format + in-memory store are exercised), concurrency/multi-writer
  behaviour, FFI/bindings to Flutter or TypeScript, performance under load.
- NOT_RUN: `cargo clippy` and `cargo fmt` (components not installed for the
  workspace toolchain in the executor environment); release-profile build.
- No claim is upgraded by unit tests alone; merge and card closure stay
  with Leader after reviewer acceptance and the I-00 integration gate.
