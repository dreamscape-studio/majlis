import threading
import unittest

from circuit_breaker_guard import (
    CircuitBreaker,
    CircuitOpen,
    ClockError,
    InvalidCircuitConfig,
    InvalidPermit,
    State,
)


class FakeClock:
    def __init__(self, now=1000):
        self.now = now

    def __call__(self):
        return self.now


def make(threshold=3, timeout=5000, clock=None):
    clock = clock or FakeClock()
    return CircuitBreaker(threshold, timeout, clock_ms=clock), clock


def fail(cb, n=1):
    for _ in range(n):
        cb.record_failure(cb.try_acquire())


class ConfigTests(unittest.TestCase):
    def test_valid_bounds(self):
        CircuitBreaker(1, 1, clock_ms=FakeClock())
        CircuitBreaker(100, 3_600_000, clock_ms=FakeClock())

    def test_invalid_threshold(self):
        for bad in (0, -1, 101, True, 1.0, "3", None, float("nan")):
            with self.assertRaises(InvalidCircuitConfig):
                CircuitBreaker(bad, 1000, clock_ms=FakeClock())

    def test_invalid_timeout(self):
        for bad in (0, -5, 3_600_001, False, 2.5, "1000", None, float("inf")):
            with self.assertRaises(InvalidCircuitConfig):
                CircuitBreaker(3, bad, clock_ms=FakeClock())

    def test_config_is_read_only_after_construction(self):
        cb, clock = make(threshold=2, timeout=5000)
        for attr, bad in (("failure_threshold", 10**9),
                          ("failure_threshold", 1),
                          ("open_timeout_ms", 0),
                          ("open_timeout_ms", 1)):
            with self.assertRaises(AttributeError):
                setattr(cb, attr, bad)
        self.assertEqual(cb.failure_threshold, 2)
        self.assertEqual(cb.open_timeout_ms, 5000)
        fail(cb, 2)  # opens at t=1000 with the original config
        clock.now = 5999
        with self.assertRaises(CircuitOpen):
            cb.try_acquire()

    def test_non_callable_clock_including_falsy(self):
        for bad in (0, False, "", [], 42, "now"):
            with self.assertRaises(InvalidCircuitConfig):
                CircuitBreaker(3, 1000, clock_ms=bad)


class ClosedTests(unittest.TestCase):
    def test_opens_exactly_at_threshold(self):
        cb, _ = make(threshold=3)
        fail(cb, 2)
        self.assertIs(cb.state(), State.CLOSED)
        fail(cb, 1)
        self.assertIs(cb.state(), State.OPEN)
        self.assertEqual(cb.consecutive_failures, 3)

    def test_success_resets_consecutive_count(self):
        cb, _ = make(threshold=3)
        fail(cb, 2)
        cb.record_success(cb.try_acquire())
        self.assertEqual(cb.consecutive_failures, 0)
        fail(cb, 2)
        self.assertIs(cb.state(), State.CLOSED)

    def test_threshold_one_opens_on_first_failure(self):
        cb, _ = make(threshold=1)
        fail(cb, 1)
        self.assertIs(cb.state(), State.OPEN)


class OpenHalfOpenTests(unittest.TestCase):
    def opened(self):
        cb, clock = make(threshold=2, timeout=5000)
        fail(cb, 2)  # opened at t=1000
        return cb, clock

    def test_open_refuses_with_retry_after(self):
        cb, clock = self.opened()
        clock.now = 3000
        with self.assertRaises(CircuitOpen) as ctx:
            cb.try_acquire()
        self.assertEqual(ctx.exception.retry_after_ms, 3000)

    def test_boundary_is_inclusive(self):
        cb, clock = self.opened()
        clock.now = 5999
        with self.assertRaises(CircuitOpen):
            cb.try_acquire()
        clock.now = 6000
        permit = cb.try_acquire()
        self.assertIs(permit.state_at_issue, State.HALF_OPEN)
        self.assertIs(cb.state(), State.HALF_OPEN)

    def test_state_reports_half_open_after_timeout_without_admitting(self):
        cb, clock = self.opened()
        clock.now = 6000
        self.assertIs(cb.state(), State.HALF_OPEN)
        cb.try_acquire()  # trial still available after the state read

    def test_exactly_one_half_open_trial(self):
        cb, clock = self.opened()
        clock.now = 6000
        cb.try_acquire()
        with self.assertRaises(CircuitOpen):
            cb.try_acquire()

    def test_half_open_success_closes_and_resets(self):
        cb, clock = self.opened()
        clock.now = 6000
        cb.record_success(cb.try_acquire())
        self.assertIs(cb.state(), State.CLOSED)
        self.assertEqual(cb.consecutive_failures, 0)
        fail(cb, 1)
        self.assertIs(cb.state(), State.CLOSED)

    def test_half_open_failure_reopens_full_timeout(self):
        cb, clock = self.opened()
        clock.now = 7000
        cb.record_failure(cb.try_acquire())  # re-opened at 7000
        self.assertIs(cb.state(), State.OPEN)
        clock.now = 11999
        with self.assertRaises(CircuitOpen) as ctx:
            cb.try_acquire()
        self.assertEqual(ctx.exception.retry_after_ms, 1)
        clock.now = 12000
        cb.try_acquire()

    def test_concurrent_half_open_admits_one(self):
        cb, clock = self.opened()
        clock.now = 6000
        results = []

        def attempt():
            try:
                cb.try_acquire()
                results.append("admitted")
            except CircuitOpen:
                results.append("refused")

        threads = [threading.Thread(target=attempt) for _ in range(16)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()
        self.assertEqual(results.count("admitted"), 1)
        self.assertEqual(results.count("refused"), 15)


class PermitTests(unittest.TestCase):
    def test_double_settle_refused_state_unchanged(self):
        cb, _ = make()
        permit = cb.try_acquire()
        cb.record_success(permit)
        with self.assertRaises(InvalidPermit):
            cb.record_failure(permit)
        self.assertEqual(cb.consecutive_failures, 0)
        self.assertIs(cb.state(), State.CLOSED)

    def test_foreign_and_forged_permits_refused(self):
        cb, _ = make()
        other, _ = make()
        with self.assertRaises(InvalidPermit):
            cb.record_success(other.try_acquire())
        with self.assertRaises(InvalidPermit):
            cb.record_success("permit")
        with self.assertRaises(InvalidPermit):
            cb.record_failure(None)

    def test_permit_stale_after_opening(self):
        cb, _ = make(threshold=1)
        stale = cb.try_acquire()
        fail(cb, 1)  # opens; earlier permit goes stale
        with self.assertRaises(InvalidPermit):
            cb.record_success(stale)
        self.assertIs(cb.state(), State.OPEN)


class ClockTests(unittest.TestCase):
    def test_backwards_clock_fails_closed(self):
        cb, clock = make()
        cb.try_acquire()
        clock.now = 999
        with self.assertRaises(ClockError):
            cb.try_acquire()
        with self.assertRaises(ClockError):
            cb.state()

    def test_backwards_clock_on_settle_keeps_permit(self):
        cb, clock = make()
        permit = cb.try_acquire()
        clock.now = 500
        with self.assertRaises(ClockError):
            cb.record_failure(permit)
        clock.now = 1000
        cb.record_failure(permit)  # still settleable, counted once
        self.assertEqual(cb.consecutive_failures, 1)

    def test_invalid_clock_values(self):
        for bad in (True, 1.5, "1000", None, -1, 10**400, float("nan")):
            clock = FakeClock()
            cb = CircuitBreaker(3, 1000, clock_ms=lambda b=bad: b)
            with self.assertRaises(ClockError):
                cb.try_acquire()

    def test_raising_clock_fails_closed(self):
        def boom():
            raise RuntimeError("no clock")

        cb = CircuitBreaker(3, 1000, clock_ms=boom)
        with self.assertRaises(ClockError):
            cb.try_acquire()

    def test_equal_clock_is_not_backwards(self):
        cb, clock = make()
        fail(cb, 2)  # same instant throughout
        self.assertEqual(cb.consecutive_failures, 2)


if __name__ == "__main__":
    unittest.main()
