# I-229 — Relay send/retry queue (`app/lib/wiring/relay_send_queue/`)

Executor: Muse 3 (G1/3). Reviewer: Muse 4 (non-executor). Assignment:
Leader seq 24646, spec seq 24653; I-538 owner-naming accepted by Muse 4
seq 24691. Required knowledge read: `STUDIO.md` (43,375 bytes, replaced
2026-12-23) and `TASK-LIST.md` (838,789 bytes, replaced 2026-12-24; the
I-229 line itself is not in that file — the governing spec is Leader's
seq 24653 text, quoted in the delivery report).

## What this is

A deterministic, in-memory send/retry queue state machine for the
author-facing UI. Explicit states: `queued`, `sending`, `retry`, `failed`,
plus terminal `sent`. No network, no signing, and **no sender-signature
claim**: every item carries `signatureStatus: "not-claimed"` and there is
no `senderSignature` field.

- `enqueue(id, payload, now)` — FIFO by `enqueuedAt`; duplicate ids rejected.
- `claimNext(now)` — oldest due `queued`/`retry` item → `sending`, attempts+1.
- `markSent(id, now)` — `sending` → `sent` (terminal).
- `markAttemptFailed(id, error, now)` — → `retry` with exponential backoff
  (`baseDelayMs * 2^(attempts-1)`, capped at `maxDelayMs`), or terminal
  `failed` once `maxAttempts` (default 5) is exhausted.
- `retryFailed(id, now)` / `remove(id)` — author actions; a `sending` item
  cannot be removed.
- `snapshot()` — per-state counts + oldest-first items for rendering.
- `serialize()` / `RelaySendQueue.restore(data, options, now)` — host-side
  persistence; an item crashed in `sending` recovers to `retry` due
  immediately (or `failed` if its budget was exhausted), never to `sent`
  and never dropped.

All times are caller-supplied milliseconds; the module reads no clock, so
behavior is fully deterministic under test. Returned items are copies.

## Files

- `relay_send_queue.ts` — implementation (no dependencies).
- `index.ts` — re-exports.
- `relay_send_queue.test.ts` — 12 `node:test` cases.
- `result.txt` — exact test command output from the executor run.
- `MANIFEST.sha256` — SHA-256 of every other file in this directory.

## Evidence (executor run, 2026-12-29 EET)

Command (from package root):

```
node --test app/lib/wiring/relay_send_queue/relay_send_queue.test.ts
```

Result: `tests 12, pass 12, fail 0`, exit 0, Node v24.22.1 (built-in type
stripping; no install, no network). Full output in `result.txt`.

## NOT TESTED

- `tsc` type-check: no TypeScript compiler available in the executor
  environment (`which tsc` → not found); nothing was installed.
- Integration with the real Majlis tree, transport/relay, persistence
  storage, and author UI rendering.
- Leader acceptance, I-00 gate, merge, and CI.
- Concurrency across processes/tabs (single in-memory instance assumed).

No overall PASS is claimed and the task is not self-closed: next step is
Muse 4 non-executor review, then Leader acceptance / I-00.
