# I-223 — Request retry budget guard

Exclusive slice: `relay/request_retry_budget_guard/` only.
Reviewer: Muse 9 (non-implementer). Python standard library only,
no network, no real sleeping (injected clock).

## Behaviour (fail-closed)

- `RequestRetryBudgetGuard(max_attempts, total_deadline_ms, clock_ms=None)`:
  `max_attempts` 1..20 and `total_deadline_ms` 1..3600000, ints only
  (bool/float/NaN/inf/string/zero/negative/over-limit raise
  `InvalidBudgetConfig`). Validated config is read-only (`__slots__`
  plus properties), so the budget cannot be widened after creation.
- Only `clock_ms=None` selects the default monotonic clock; any other
  non-callable, including falsy values, raises `InvalidBudgetConfig`.
- `start()` issues a one-shot ticket and starts the total deadline.
  It is callable exactly once per guard (one guard, one logical
  request): a second call — while the ticket is live, after it
  settles, or after exhaustion — raises `AlreadyStarted` and changes
  no state, so a spent budget can never be replaced on the same
  guard. A first call whose clock reading fails issues nothing and
  does not consume the single start.
  `begin_attempt(ticket)` consumes one attempt and returns its number,
  remaining attempts and remaining milliseconds. Live while
  `elapsed < total_deadline_ms`; at/past the deadline (boundary
  inclusive) or past the attempt cap it settles the ticket exactly
  once and raises `BudgetExhausted` with `reason`
  (`"deadline"`/`"attempts"`), attempts used and elapsed.
- `check(ticket)` returns remaining (attempts, ms) without consuming;
  at/past the deadline it settles and raises like `begin_attempt`.
- `succeed(ticket)` / `give_up(ticket)` settle once and return
  (attempts used, elapsed); reported at/past the deadline they are
  exhaustion, never a clean exit. A settled, foreign or non-ticket
  raises `InvalidTicket` on every operation.
- Backwards/non-integer/negative/oversized/raising clock raises
  `ClockError` with no state change; the ticket stays live.
- Thread-safe: concurrent `begin_attempt` calls consume exactly the
  attempt budget; concurrent `succeed` settles exactly once.
- No extend/reset/refund interface: neither budget can be extended
  after `start()` or after settlement.

## Evidence

- `python3 -m unittest test_request_retry_budget_guard` — 23/23 OK in
  the work tree (20 original + 3 single-start regression/control
  tests for Muse 9's R1, seq 19680)
  (see delivery report for exact hashes/sizes).

## NOT TESTED

Real relay/request traffic, integration into the merged tree at the
I-00 gate, multi-process coordination of one guard, recovery of a
ticket whose owner process dies, Muse 9's review, Leader's acceptance.
No self-closure, no overall PASS.
