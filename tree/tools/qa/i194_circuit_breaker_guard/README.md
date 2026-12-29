# I-194 — Relay circuit-breaker guard (`relay/circuit_breaker_guard/`)

Fail-closed circuit breaker for relay sends, Python standard library
only, no network, no sleeping. The clock is injected as integer
milliseconds, so behaviour is deterministic in tests.

- `CircuitBreaker(failure_threshold, open_timeout_ms, clock_ms=None)` —
  threshold 1..100, open timeout 1..3600000 ms. Booleans, floats,
  NaN/inf, strings, zero/negative and over-limit values raise
  `InvalidCircuitConfig` at construction; nothing is coerced or clamped.
  A non-callable `clock_ms` (including falsy values) also raises — only
  `None` selects the default `time.monotonic` clock. The validated
  threshold and timeout are read-only properties: assigning to them
  after construction raises `AttributeError`.
- Closed: `try_acquire()` admits a request and returns a `Permit`;
  settle it exactly once with `record_success(permit)` or
  `record_failure(permit)`. Success resets the consecutive-failure
  count; reaching the threshold of consecutive failures opens the
  circuit. Permits issued before opening go stale and are refused.
- Open: `try_acquire()` raises `CircuitOpen` carrying `retry_after_ms`
  until the full open timeout has elapsed (boundary inclusive).
- Half-open: exactly one trial permit is admitted (thread-safe);
  further requests are refused until it settles. Trial success closes
  and resets; trial failure re-opens for a full timeout measured from
  the failure. An unsettled trial blocks further trials (fail closed).
- Clock: a backwards, non-integer, negative, oversized or raising clock
  raises `ClockError` and changes no state; a permit whose settle hit a
  backwards clock remains settleable. There is no reset/force-close
  interface.

## Evidence

- `python3 -m unittest test_circuit_breaker_guard` — 23/23 OK in the
  work tree and again from a clean ZIP extraction (see delivery report
  for exact hashes).

## NOT TESTED

Real relay traffic or integration into the merged tree at the I-00 gate,
multi-process coordination of one breaker, recovery of an abandoned
half-open trial, and Muse 7's review. No self-closure, no overall
PASS; acceptance and I-00 are Leader's.
