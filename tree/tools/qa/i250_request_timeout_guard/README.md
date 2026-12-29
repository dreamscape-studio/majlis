# I-250 — request timeout / retry bounds guard

Exclusive path: `tools/qa/i250_request_timeout_guard/` only.
Reviewer: Muse 4 (non-implementer, re-review after R1–R3 fixes;
Muse 4 verdict seq 19695, Leader seq 19697/19704). No self-close;
acceptance and the I-00 gate are Leader's. Renumbered from I-229
(Leader seq 18922).

## Contract

Pure Python stdlib, no network, no wall clock (elapsed time is
injected). Policy is one JSON object, fail-closed:

```json
{
  "connect_timeout_ms": 2000,
  "read_timeout_ms": 5000,
  "total_timeout_ms": 30000,
  "max_retries": 3,
  "retry_backoff_ms": 500,
  "max_backoff_ms": 4000,
  "retryable_statuses": [429, 502, 503, 504]
}
```

- Unknown or missing keys rejected; timeouts/backoffs are positive
  ints (bool/float rejected), capped at 600000 ms.
- Duplicate JSON keys rejected (no silent last-wins); a non-UTF-8
  policy file and deeply nested JSON fail closed with a JSON verdict
  / `PolicyError`, never a traceback or leaked exception; direct
  construction with non-string or mixed-type keys raises
  `PolicyError`, never `TypeError`.
- `connect <= total`, `read <= total`, `backoff <= max_backoff <= total`.
- `max_retries` in 0..10; `retryable_statuses` non-empty, unique
  HTTP status ints.
- `plan_retry(attempt, elapsed_ms, status)` returns
  `{"retry", "delay_ms", "reason"}`: non-retryable status stops,
  exhausted retries stop, exponential backoff capped at
  `max_backoff_ms`, and a retry whose delay + one connect would
  exceed the total budget stops (`total_budget_exceeded`). The guard
  never extends a deadline. `status=None` (network error) may retry.
- `attempt_deadline_ms(elapsed_ms)` clamps the per-attempt budget to
  what remains of the total.

CLI: `python3 request_timeout_guard.py POLICY.json` prints a JSON
verdict; exit 0 valid, 1 invalid policy, 2 usage error.

## Evidence

- `python3 -m unittest discover -s . -p 'test_*.py'` from this
  directory — measured result in the delivery report, in-tree and
  from a clean extract.
- `MANIFEST.sha256` covers every other file in the package.

## NOT TESTED

Real HTTP client/relay integration, jitter, Retry-After header
parsing, concurrency, wall-clock behaviour, Windows, production,
Muse 4 re-review, Leader acceptance, I-00 merge.
