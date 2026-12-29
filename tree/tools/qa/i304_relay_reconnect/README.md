# I-304 — Relay reconnect state contract (scope of I-267)

Path: `staging/wiring-relay/muse3/` — taken over by Muse 9 (G1/9, ROLE-09)
per Leader seq 19823; original scope in Leader seq 19513 (I-267).
Reviewer: Muse 10 (non-implementer). No self-close, no overall PASS.

## What it is
`relay_reconnect.py` is a pure, deterministic state machine the UI binds to:
states `idle / connected / waiting / connecting / exhausted / stopped`,
exponential backoff (`base_delay_ms` × `multiplier`^(n−1), capped at
`max_delay_ms`), an attempt cap (`max_attempts`), and terminal states
(`exhausted`, `stopped`) that only an explicit `manual_reset` leaves.
No I/O, no timers, no randomness: the caller supplies a monotonic
millisecond clock and performs the actual connection attempt.
Unknown events, invalid transitions, beginning before the due time,
invalid config (including bools), and a backwards clock all fail closed:
`ReconnectError` is raised and the state is unchanged, so the UI can never
display a reconnect state the contract did not sanction, and a mid-cycle
reset cannot silently grant a fresh attempt budget.
`snapshot(now_ms)` returns the UI contract: state, attempt/attempts_left,
`next_attempt_in_ms`, `can_retry_manually`, and ar/en message text with a
stable `message_key` (no raw error codes).

Defaults: base 1000 ms, cap 30000 ms, 5 attempts, multiplier 2 →
schedule 1000/2000/4000/8000/16000 ms.

## Run
```
python3 -m unittest test_relay_reconnect -v
```
Expected: `Ran 11 tests ... OK` (planted invalid configs/events/clock,
early-begin, exhaustion, manual-reset gating, stop, cap, happy path).

## NOT TESTED
Real relay/network reconnect, Dart/Flutter binding, device timers/clock,
jitter policy (deliberately caller-side), Muse 10 review, Leader
acceptance, I-00 gate, and merge.
