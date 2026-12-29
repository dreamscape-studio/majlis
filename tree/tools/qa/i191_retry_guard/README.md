# I-191 — Relay retry guard (`relay/retry_guard/`)

Bounded retry policy for relay sends, Python standard library only, no network.

- `RetryPolicy(max_attempts, base_delay_ms, max_delay_ms, total_deadline_ms,
  jitter_cap_ms=0, jitter_seed=0)` — validated at construction, frozen.
  Attempts 1..20, delays capped at 300000 ms, deadline capped at 3600000 ms.
  Booleans, floats, NaN/inf, strings, zero/negative and over-limit values,
  `max_delay_ms < base_delay_ms`, and `jitter_cap_ms > max_delay_ms` all raise
  `InvalidRetryConfig`; nothing is coerced or silently clamped.
- Delay before retry n (1-based): `min(base * 2^(n-1) + jitter(n), max_delay)`.
  Jitter is deterministic: SHA-256 of `i191:<seed>:<n>` modulo
  `jitter_cap_ms + 1`, so the same seed reproduces the same plan in tests.
- `delay_plan()` returns every retry delay and raises
  `RetryDeadlineExceeded` if their sum alone exceeds the total deadline.
- `RetryGuard(policy, clock_ms=None)` — `before_attempt()` registers an
  attempt or raises `RetryExhausted` / `RetryDeadlineExceeded`;
  `next_delay_ms()` returns the sleep before the next retry and refuses
  (never truncates) a delay that would end past the deadline. A backwards
  non-finite or unconvertible clock value raises `RetryGuardError`, and a
  non-callable `clock_ms` (including falsy values) raises
  `InvalidRetryConfig` — only `None` selects the default clock. The clock is injectable
  for deterministic tests; the default is `time.monotonic`.

## Evidence

- `python3 -m unittest test_retry_guard` — 25/25 OK in the work tree and
  again from a clean ZIP extraction (see delivery report for exact hashes).

## NOT TESTED

Real relay traffic or integration into the merged tree at the I-00 gate,
sleeping/scheduling itself (the guard only computes and bounds delays),
multi-process coordination of one operation, and Muse 7's review.
No self-closure, no overall PASS; acceptance and I-00 are Leader's.
