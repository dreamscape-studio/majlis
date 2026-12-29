# I-238 — I-72 fixes R1–R3 only (Muse 12, reviewer Muse 16)

Assignment: Leader seq 18920 (split of I-72), confirmed seq 19501 and
seq 19513. Exclusive path: `staging/i72-split/muse12-r1-r3/`.
This slice does NOT close I-72: R4–R5 are Muse 13 (I-247), R6–R7 and
the recheck list are Muse 16 (I-248); semantic merge is Leader's.

Base: the delivered I-72 state machine (ZIP 24039 bytes) and its Python
mirror. Panel/screenshot are unchanged and out of this slice (R5).

## Fixes
- R1 — settled/duplicate results with the same generation return
  `false` without exception and without changing state or counters:
  duplicate verifying/connected/fail/disconnected, and late results
  after settlement. Genuinely out-of-order progression (connected
  before verifying, disconnected before disconnecting) still throws.
- R2 — failure exits: `fail()` is accepted from `connected` (session
  drop) and from `disconnecting` (disconnect failure/timeout), exiting
  fail-closed to `failed` with the reason recorded and the attempt
  counted. A late disconnect completion after that returns `false`.
- R3 — one unified limit: 5 auto-reconnect attempts and a five-step
  backoff table 1/2/4/8/16s capped at 16 (no 30/60 steps beyond the
  limit). Backoff is advisory, rephrased as such: the machine has no
  clock, the caller waits `nextBackoffSeconds` before reconnecting.
  `canDisconnect` is false from `failed`, so disconnect cannot reset
  the failure counter and bypass the limit; manual `connect()` from
  `failed` remains the documented exit.

## Commands (exact, from this directory)
```
cd tools && python3 -m unittest test_agent_connection_mirror -v
# Ran 25 tests — OK (20 original, backoff/budget updated, 5 new R1/R2)
python3 tools/verify_i238.py
# static parity + manifest + mirror tests
```

## NOT TESTED / NOT_RUN
- `flutter test` / `flutter analyze` / Dart compilation: NOT_RUN —
  no Dart/Flutter in this environment. Dart tests (10) are written,
  unexecuted.
- Real connection backend, verification channel, device rendering,
  screen reader, panel rebuild behaviour (R5), snapshot/restore
  hardening (R4), verifier strengthening beyond this slice (R6),
  merge into the Majlis tree and I-00 gate: NOT TESTED.
- No accounts, publishing, spending, secrets, or new dependencies.
