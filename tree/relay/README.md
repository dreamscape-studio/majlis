# Majlis relay — lane I-09 (TypeScript)

Optional, blind relay expansion for Majlis, per `IMPLEMENTATION-LANES.md`
(I-09, owner Muse 10, reviewer Muse 7) and the M-010 optional-relay spec.
It stores opaque (end-to-end encrypted) envelopes until the owner polls and
acks them. It never inspects payloads, holds no real account, secret, or
provider binding, and spends nothing.

Standard library only at runtime. **No runtime dependencies** (TypeScript
and `@types/node` are devDependencies for the type check only). Sources are erasable-syntax
TypeScript (no enums, namespaces, or parameter properties), so Node >= 24
runs them directly via type stripping — no build step.

## Run the tests (exact command, measured result)

From this `relay/` directory:

```sh
node --test tests/*.test.ts
```

Measured on Node v24.22.1, 2026-12-25 (slice 6):

```
tests 70
pass 70
fail 0
cancelled 0
skipped 0
todo 0
```

Exit code 0. Note: `node --test tests/` (directory form) does **not**
discover `.ts` test files on Node v24.22.1 and fails with
`MODULE_NOT_FOUND`; the glob form above is the working command
(`npm test` runs the same command).

Type checking (slice 6): `npm install` (devDependencies only:
`typescript` + `@types/node`), then from this `relay/` directory:

```sh
./node_modules/.bin/tsc --noEmit   # or: npm run typecheck
```

Measured clean (exit 0, no diagnostics) with TypeScript 5.9.3 and
@types/node 24.19.5. `tsconfig.json` is `strict` with
`erasableSyntaxOnly`, `allowImportingTsExtensions`, `noEmit`, and
`types: ["node"]`.

## Layout

| File | Contents |
|---|---|
| `src/types.ts` | Shared types, `RelayError` (classified errors), `Clock`/`ManualClock`, `QueueConfig` + defaults |
| `src/queue.ts` | `StoredQueue`: stored queue, ack/nack, TTL expiry, batching, dedupe, caps, JSON snapshot store interface + in-memory store |
| `src/durable-store.ts` | Slice 2: `DurableStoreAdapter` CAS contract, `DurableQueueSession`, `transactDurable` retry, in-memory reference adapter |
| `src/file-store.ts` | Slices 4-5: local file-backed `DurableStoreAdapter` (Node only): atomic rename write, sha256-checked envelope, corruption refusal, cross-process lock file with stale detection |
| `src/token.ts` | `TokenChecker` interface, constant-time compare, scoped static checker, fail-closed deny-all |
| `src/handler.ts` | Workers-compatible `fetch(request, env, ctx)` handler + env-token default export |
| `src/index.ts` | Public re-exports |
| `tests/queue.test.ts` | Queue semantics (17 tests) |
| `tests/handler.test.ts` | HTTP-shape handler (9 tests) |
| `tests/token.test.ts` | Token checking (3 tests) |
| `tests/durable-store.test.ts` | Slice 2: adapter CAS/conflict, concurrent writers, load (10 tests) |
| `tests/durable-handler.test.ts` | Slice 3: durable handler wiring, restart recovery, CAS conflict (9 tests) |
| `tests/file-store.test.ts` | Slices 4-5: file adapter atomic write, restart/kill recovery, corruption, cross-process lock (17 tests) |
| `tests/handler-file-store.test.ts` | Slice 6: handler + locked file store across real child processes, lock-timeout 503, kill/restart poll/ack (5 tests) |
| `manifest.json` | Path + bytes + sha256 for every other file in this tree |

## Queue semantics

- **Enqueue**: opaque string payload, per-queue monotonic `seq` (transport
  order only, not conversation order). Optional `idempotencyKey` dedupes
  retries — including a retry after the original was acked, until its TTL
  expires — returning the original id with `deduplicated: true`.
- **Poll / batching**: returns up to `maxBatch` ready messages (clamped to
  `maxBatchSize`, default 50), oldest `seq` first, and hides each for
  `visibilityTimeoutMs` (default 30 s).
- **Ack**: deletes the message permanently. Unknown ids are reported in
  `missing`, not an error.
- **Nack / redelivery**: `nack(ids, delayMs)` makes messages visible again;
  an un-acked message also redelivers automatically when its visibility
  timeout passes. `deliveries` counts attempts.
- **Expiry**: each message has a TTL (default 7 days, caller may request up
  to 30 days — the M-010 provisional values). Expired messages are dropped
  on the next queue operation or `sweepAll()`, and counted
  (`expiredDropped` per poll, `expiredDroppedTotal` in stats). Nothing is
  dropped silently before its TTL.
- **Batch enqueue**: atomic — all items are validated and total capacity is
  checked before anything is stored; a rejected batch stores nothing.
  Batches over `maxBatchSize` are rejected (`BATCH_TOO_LARGE`).
- **Backpressure**: per-queue caps on message count (default 1000) and
  payload bytes (default 64 MiB), plus a per-envelope cap (default
  256 KiB). Overflow is a classified, retryable `QUEUE_FULL` error — the
  oldest message is never silently evicted. A deduplicated retry still
  succeeds at the cap because it stores nothing new.
- **Clock**: injected (`Clock` interface); tests use `ManualClock`, so no
  test sleeps.
- **Persistence boundary**: `SnapshotStore` (`load`/`save` of a JSON
  snapshot). `InMemorySnapshotStore` ships here and round-trips queues,
  dedupe memory, and sequence counters; a corrupt snapshot fails loudly
  instead of starting empty.
- **Durable store adapter (slice 2)**: `DurableStoreAdapter` is the async
  contract a real backend must implement: `load()` returns snapshot +
  monotonic version, `compareAndSwap(expectedVersion, snapshotJson)`
  stores only if the version still matches (null = must not exist yet)
  and otherwise throws `StoreConflictError` storing nothing, so concurrent
  isolates cannot silently lose each other's writes. `DurableQueueSession`
  bridges the adapter to the synchronous queue (open / mutate / flush);
  `transactDurable` retries the whole unit on conflict (bounded), so its
  callback may run more than once and must stay a pure queue mutation or
  use idempotency keys. `InMemoryDurableStoreAdapter` is a reference
  implementation with correct CAS semantics for tests and local use; it
  is not itself durable.
- **Durable handler wiring (slice 3)**: `createRelayHandler({ durable:
  { adapter, queueOptions?, maxAttempts? }, tokenChecker })` runs every
  queue route (enqueue, batch, poll, ack, nack, stats) inside
  `transactDurable`, so the response is produced only after the mutation
  has been compare-and-swapped into the durable store — no state change
  is accepted without a durable commit, and a conflicted attempt's
  outcome is discarded and retried on the winning snapshot. Exhausted
  CAS retries answer `409 STORE_CONFLICT` (retryable) and adapter
  failures answer `503 STORE_UNAVAILABLE` (retryable), both with nothing
  stored. Auth and body parsing run before the transaction, so
  unauthorized/malformed/invalid requests never commit a version bump.
  The legacy `{ queue }` wiring is unchanged; exactly one of the two
  must be given. A simulated restart is a fresh handler over the same
  adapter: messages, dedupe memory, in-flight visibility, and ack
  deletions all survive it (tested).

- **Local file store (slice 4)**: `FileDurableStoreAdapter(path)` implements
  the same `DurableStoreAdapter` contract on one local JSON file
  (Node-only; the Workers handler shape is unchanged). The on-disk
  envelope is `{ version, updatedAt, snapshotJson, sha256 }` with the
  checksum over `snapshotJson`. Writes go to a unique temp file in the
  same directory, are fsynced, renamed over the target, and the
  directory is fsynced, so a crash leaves either the old or the new
  snapshot, never a partial one; a stray temp file is ignored on load.
  A truncated/tampered/corrupt file throws `StoreCorruptionError` on
  load and is never overwritten by CAS, so it can be inspected or
  repaired instead of silently starting empty. Writers in one process
  (even via several adapter instances on the same path) are serialized
  and re-check the version inside that lock, so concurrent
  `transactDurable` calls lose nothing; writers in different processes
  are coordinated by the slice 5 lock file (below). Restart
  recovery is tested with a fresh instance/handler and with a child
  process SIGKILLed right after its commit.
- **Cross-process lock (slice 5)**: every `compareAndSwap` on the file
  adapter also holds `<path>.lock`, created exclusively (`O_EXCL`) with
  an owner token, while it re-reads the version and writes, so writers
  in different processes on the same file cannot lose an update. The
  holder heartbeats the lock mtime; a lock older than `lockStaleMs`
  (default 30 s) is presumed abandoned (holder killed) and broken by
  renaming it aside — exactly one breaker wins — while a fresh lock,
  even a corrupt one, is never broken. If the lock is not acquired
  within `lockTimeoutMs` (default 5 s), the write fails safe with a
  classified retryable `StoreLockTimeoutError` (503
  `STORE_UNAVAILABLE`), storing nothing and leaving the holder's lock
  untouched. Release removes only the holder's own token. `load()`
  stays lock-free (atomic rename). Tested with real child processes:
  4 processes x 5 enqueues lose nothing, and a holder SIGKILLed while
  holding the lock blocks briefly, then is recovered after the stale
  window.
- **Handler + locked file store (slice 6)**: the durable handler over
  `FileDurableStoreAdapter` is exercised end to end across real child
  processes: 4 handler processes x 5 enqueues lose nothing (exactly 20
  committed versions), two processes polling concurrently ack each of
  10 messages exactly once, a fresh foreign lock surfaces through the
  handler as a classified retryable 503 `STORE_UNAVAILABLE` with a
  generic client message (adapter internals such as the local file
  path are not leaked), nothing stored, and the same idempotent retry
  succeeds once the holder releases; unauthorized/malformed requests
  still answer 401/400 without waiting on the lock. A consumer
  SIGKILLed after polling redelivers its un-acked messages after the
  visibility window on restart (deliveries incremented, dedupe memory
  intact), acked messages stay deleted across restarts, and a lock
  holder killed mid-hold blocks as 503, then stale recovery serves
  enqueue/poll/ack. `tsc --noEmit` is clean (see above).

## HTTP handler (Workers-compatible shape)

`createRelayHandler({ queue, tokenChecker })` returns
`{ fetch(request, env, ctx) }` using only standard `Request`/`Response`.
The default export builds one from env bindings
(`RELAY_ENQUEUE_TOKEN`, `RELAY_POLL_TOKEN`, `RELAY_ACK_TOKEN`,
`RELAY_ADMIN_TOKEN`); with none configured, every protected route denies
(fail closed). Auth is `Authorization: Bearer <token>` (or
`x-relay-token`), checked per scope with a constant-time compare, so each
scope's token rotates/revokes independently.

| Route | Scope | Body / result |
|---|---|---|
| `GET /health` | public | `{ ok: true }` only — no fill level, no version (M-010 R4) |
| `POST /v1/queues/:q/messages` | enqueue | `{ payload, idempotencyKey?, ttlMs? }` → 201, or 200 if deduplicated |
| `POST /v1/queues/:q/messages/batch` | enqueue | `{ messages: [...] }` → 201 with per-item results |
| `POST /v1/queues/:q/poll` | poll | `{ maxBatch? }` → messages + `expiredDropped` |
| `POST /v1/queues/:q/ack` | ack | `{ ids: [...] }` → `{ acked, missing }` |
| `POST /v1/queues/:q/nack` | ack | `{ ids: [...], delayMs? }` → `{ nacked, missing }` |
| `GET /v1/queues/:q/stats` | admin | ready / in-flight / total / bytes / expired totals |

Every non-health response carries `contractVersion: "1"`. Errors are
classified JSON: `{ error: { code, message, retryable } }` with matching
status — 400 `MALFORMED_JSON` / `INVALID_PAYLOAD` / `INVALID_QUEUE`,
401 `UNAUTHORIZED`, 404 `NOT_FOUND`, 405 `METHOD_NOT_ALLOWED`,
413 `PAYLOAD_TOO_LARGE` / `BATCH_TOO_LARGE`, 429 `QUEUE_FULL` (with
`Retry-After: 1`).

## NOT TESTED / NOT RUN

- NOT TESTED: real Workers (or any provider) deployment, real account,
  free-tier limits, or cost — no account exists and none was created.
- NOT TESTED: persistence durability on a real provider. Slices 2-3 test
  the adapter contract and the handler wiring (commit-before-accept,
  CAS conflict, restart recovery) against the in-memory reference
  adapter; slice 4 adds a local file adapter tested on this machine's
  filesystem (atomic rename, fsync calls, kill-after-commit recovery,
  corruption refusal; slice 5 adds the cross-process lock and slice 6
  the handler over it, both tested with real child processes on this
  filesystem). Power-loss behavior,
  network filesystems (O_EXCL/mtime semantics), a holder paused longer
  than the stale window, and fsync/quorum/replication behavior of any platform
  store remain untested. The default export's queue is still in-memory
  per isolate until a deployment injects a real adapter.
- NOT TESTED: load beyond the local shapes in `tests/durable-store.test.ts`
  (1000 messages / 10 queues, 100 concurrent handler enqueues, 20
  concurrent durable writers, all in one process), concurrency across real
  isolates, long-poll/WebSocket
  delivery, sender-signature verification, invite flow, and rate limiting
  beyond queue caps (M-010 sections 4/8 remain spec for those layers).
- Type check: `tsc --noEmit` clean with TypeScript 5.9.3 +
  @types/node 24.19.5 (slice 6; see above). Runtime behavior is
  covered by the 70 tests under Node type stripping.
