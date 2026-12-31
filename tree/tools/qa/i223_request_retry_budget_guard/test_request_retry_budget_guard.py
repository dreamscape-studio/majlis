import threading
import unittest

from request_retry_budget_guard import (
    AlreadyStarted,
    BudgetExhausted,
    ClockError,
    InvalidBudgetConfig,
    InvalidTicket,
    RequestRetryBudgetGuard,
)


class FakeClock:
    def __init__(self, now=1000):
        self.now = now

    def __call__(self):
        return self.now


def make(clock=None, attempts=3, deadline=1000):
    clock = clock or FakeClock()
    return RequestRetryBudgetGuard(attempts, deadline, clock_ms=clock), clock


class ConfigTests(unittest.TestCase):
    def test_valid_bounds(self):
        RequestRetryBudgetGuard(1, 1, clock_ms=FakeClock())
        RequestRetryBudgetGuard(20, 3_600_000, clock_ms=FakeClock())

    def test_invalid_attempts(self):
        for bad in (0, -1, 21, True, 1.0, "3", None):
            with self.assertRaises(InvalidBudgetConfig):
                RequestRetryBudgetGuard(bad, 1000, clock_ms=FakeClock())

    def test_invalid_deadline(self):
        for bad in (0, -5, 3_600_001, False, 99.5, float("nan"),
                    float("inf"), "1000", None):
            with self.assertRaises(InvalidBudgetConfig):
                RequestRetryBudgetGuard(3, bad, clock_ms=FakeClock())

    def test_only_none_selects_default_clock(self):
        RequestRetryBudgetGuard(3, 1000)  # default monotonic clock
        for bad in (0, False, "", 42):
            with self.assertRaises(InvalidBudgetConfig):
                RequestRetryBudgetGuard(3, 1000, clock_ms=bad)

    def test_config_read_only(self):
        guard, _ = make()
        with self.assertRaises(AttributeError):
            guard.max_attempts = 99
        with self.assertRaises(AttributeError):
            guard.total_deadline_ms = 99
        with self.assertRaises(AttributeError):
            guard.new_attr = 1


class BudgetTests(unittest.TestCase):
    def test_attempts_consumed_in_order(self):
        guard, clock = make()
        ticket = guard.start()
        a1 = guard.begin_attempt(ticket)
        self.assertEqual((a1.number, a1.remaining_attempts, a1.remaining_ms),
                         (1, 2, 1000))
        clock.now += 400
        a2 = guard.begin_attempt(ticket)
        self.assertEqual((a2.number, a2.remaining_attempts, a2.remaining_ms),
                         (2, 1, 600))
        with self.assertRaises(AttributeError):
            a2.number = 9

    def test_attempt_exhaustion_settles(self):
        guard, _ = make(attempts=2)
        ticket = guard.start()
        guard.begin_attempt(ticket)
        guard.begin_attempt(ticket)
        with self.assertRaises(BudgetExhausted) as ctx:
            guard.begin_attempt(ticket)
        self.assertEqual(ctx.exception.reason, "attempts")
        self.assertEqual(ctx.exception.attempts_used, 2)
        with self.assertRaises(InvalidTicket):
            guard.begin_attempt(ticket)

    def test_deadline_boundary_inclusive(self):
        guard, clock = make(deadline=1000)
        ticket = guard.start()
        clock.now += 999
        guard.begin_attempt(ticket)  # still in budget
        clock.now += 1  # elapsed == deadline
        with self.assertRaises(BudgetExhausted) as ctx:
            guard.begin_attempt(ticket)
        self.assertEqual(ctx.exception.reason, "deadline")
        self.assertEqual(ctx.exception.elapsed_ms, 1000)

    def test_check_does_not_consume(self):
        guard, clock = make()
        ticket = guard.start()
        guard.begin_attempt(ticket)
        clock.now += 250
        self.assertEqual(guard.check(ticket), (2, 750))
        self.assertEqual(guard.check(ticket), (2, 750))

    def test_check_at_deadline_settles(self):
        guard, clock = make(deadline=500)
        ticket = guard.start()
        clock.now += 500
        with self.assertRaises(BudgetExhausted):
            guard.check(ticket)
        with self.assertRaises(InvalidTicket):
            guard.check(ticket)

    def test_succeed_settles_once(self):
        guard, clock = make()
        ticket = guard.start()
        guard.begin_attempt(ticket)
        clock.now += 10
        self.assertEqual(guard.succeed(ticket), (1, 10))
        for op in (guard.begin_attempt, guard.check,
                   guard.succeed, guard.give_up):
            with self.assertRaises(InvalidTicket):
                op(ticket)

    def test_late_success_is_exhaustion(self):
        guard, clock = make(deadline=100)
        ticket = guard.start()
        guard.begin_attempt(ticket)
        clock.now += 100
        with self.assertRaises(BudgetExhausted) as ctx:
            guard.succeed(ticket)
        self.assertEqual(ctx.exception.reason, "deadline")

    def test_give_up_settles_and_late_give_up_exhausts(self):
        guard, clock = make(deadline=100)
        ticket = guard.start()
        self.assertEqual(guard.give_up(ticket), (0, 0))
        # One guard, one request: the late-give-up case needs a fresh guard.
        guard2, _ = make(clock=clock, deadline=100)
        ticket2 = guard2.start()
        clock.now += 101
        with self.assertRaises(BudgetExhausted):
            guard2.give_up(ticket2)

    def test_no_extension_after_settle(self):
        guard, _ = make()
        ticket = guard.start()
        guard.succeed(ticket)
        self.assertFalse(hasattr(guard, "extend"))
        self.assertFalse(hasattr(guard, "reset"))
        self.assertFalse(hasattr(guard, "refund"))
        with self.assertRaises(InvalidTicket):
            guard.begin_attempt(ticket)

    def test_foreign_and_non_tickets(self):
        guard, _ = make()
        other, _ = make()
        foreign = other.start()
        for bad in (foreign, None, object(), "ticket", 42):
            with self.assertRaises(InvalidTicket):
                guard.begin_attempt(bad)


class ClockTests(unittest.TestCase):
    def test_backwards_clock_no_state_change(self):
        guard, clock = make()
        ticket = guard.start()
        guard.begin_attempt(ticket)
        clock.now -= 1
        with self.assertRaises(ClockError):
            guard.begin_attempt(ticket)
        clock.now += 1  # back to last seen: still live, attempt intact
        self.assertEqual(guard.check(ticket), (2, 1000))
        self.assertEqual(guard.begin_attempt(ticket).number, 2)

    def test_invalid_clock_values(self):
        for bad in (-1, True, 1.5, "now", None, 10**16):
            clock = FakeClock()
            guard = RequestRetryBudgetGuard(3, 1000, clock_ms=clock)
            ticket = guard.start()
            clock.now = bad
            with self.assertRaises(ClockError):
                guard.begin_attempt(ticket)

    def test_raising_clock(self):
        clock = FakeClock()
        guard = RequestRetryBudgetGuard(3, 1000, clock_ms=clock)
        ticket = guard.start()

        def boom():
            raise RuntimeError("boom")

        guard._clock_ms = boom
        with self.assertRaises(ClockError):
            guard.check(ticket)


class ConcurrencyTests(unittest.TestCase):
    def test_concurrent_attempts_consume_exactly_budget(self):
        guard, _ = make(attempts=5, deadline=60_000)
        ticket = guard.start()
        results = []

        def worker():
            try:
                results.append(("ok", guard.begin_attempt(ticket).number))
            except BudgetExhausted:
                results.append(("exhausted", None))
            except InvalidTicket:
                results.append(("settled", None))

        threads = [threading.Thread(target=worker) for _ in range(32)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()
        oks = sorted(n for kind, n in results if kind == "ok")
        self.assertEqual(oks, [1, 2, 3, 4, 5])
        self.assertEqual(len(results), 32)

    def test_concurrent_succeed_exactly_once(self):
        guard, _ = make(deadline=60_000)
        ticket = guard.start()
        outcomes = []

        def worker():
            try:
                guard.succeed(ticket)
                outcomes.append("ok")
            except InvalidTicket:
                outcomes.append("settled")

        threads = [threading.Thread(target=worker) for _ in range(16)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()
        self.assertEqual(outcomes.count("ok"), 1)


class SingleStartTests(unittest.TestCase):
    """R1 (Muse 9 recheck seq 19680): one guard, one logical request."""

    def test_second_start_after_settlement_rejected(self):
        guard, _ = make()
        ticket = guard.start()
        guard.begin_attempt(ticket)
        guard.succeed(ticket)
        with self.assertRaises(AlreadyStarted):
            guard.start()
        # No state change: the settled ticket stays settled.
        with self.assertRaises(InvalidTicket):
            guard.check(ticket)

    def test_second_start_after_exhaustion_rejected(self):
        guard, clock = make(attempts=1)
        ticket = guard.start()
        guard.begin_attempt(ticket)
        with self.assertRaises(BudgetExhausted):
            guard.begin_attempt(ticket)
        with self.assertRaises(AlreadyStarted):
            guard.start()

    def test_second_start_while_live_rejected_and_fresh_guard_ok(self):
        guard, _ = make()
        ticket = guard.start()
        with self.assertRaises(AlreadyStarted):
            guard.start()
        # The live ticket is untouched by the rejected second start.
        self.assertEqual(guard.begin_attempt(ticket).number, 1)
        # Clean control: a fresh guard starts normally.
        fresh, _ = make()
        self.assertEqual(fresh.check(fresh.start()), (3, 1000))


if __name__ == "__main__":
    unittest.main()
