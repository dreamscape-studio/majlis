import unittest

from retry_guard import (
    InvalidRetryConfig, RetryDeadlineExceeded, RetryExhausted, RetryGuard,
    RetryGuardError, RetryPolicy,
)


def policy(**over):
    base = dict(max_attempts=4, base_delay_ms=100, max_delay_ms=1000,
                total_deadline_ms=10000, jitter_cap_ms=50, jitter_seed=7)
    base.update(over)
    return RetryPolicy(**base)


class ConfigValidation(unittest.TestCase):
    def test_valid_policy(self):
        self.assertEqual(policy().max_attempts, 4)

    def test_zero_and_negative_rejected(self):
        for over in (dict(max_attempts=0), dict(base_delay_ms=0),
                     dict(total_deadline_ms=-1), dict(jitter_cap_ms=-1),
                     dict(jitter_seed=-1)):
            with self.assertRaises(InvalidRetryConfig, msg=str(over)):
                policy(**over)

    def test_over_limit_rejected(self):
        for over in (dict(max_attempts=21), dict(base_delay_ms=300001),
                     dict(total_deadline_ms=3600001)):
            with self.assertRaises(InvalidRetryConfig, msg=str(over)):
                policy(**over)

    def test_bool_float_string_rejected(self):
        for bad in (True, 1.5, float("nan"), float("inf"), "4", None):
            with self.assertRaises(InvalidRetryConfig, msg=repr(bad)):
                policy(max_attempts=bad)

    def test_max_delay_below_base_rejected(self):
        with self.assertRaises(InvalidRetryConfig):
            policy(base_delay_ms=500, max_delay_ms=499)

    def test_jitter_cap_above_max_delay_rejected(self):
        with self.assertRaises(InvalidRetryConfig):
            policy(jitter_cap_ms=1001)

    def test_policy_is_frozen(self):
        with self.assertRaises(Exception):
            policy().max_attempts = 99


class Delays(unittest.TestCase):
    def test_exponential_without_jitter(self):
        p = policy(jitter_cap_ms=0, max_attempts=5)
        self.assertEqual([p.delay_for_retry(n) for n in (1, 2, 3, 4)],
                         [100, 200, 400, 800])

    def test_delay_capped_at_max(self):
        p = policy(jitter_cap_ms=0, max_attempts=6, max_delay_ms=250)
        self.assertEqual(p.delay_for_retry(4), 250)

    def test_jitter_deterministic_same_seed(self):
        a, b = policy(), policy()
        self.assertEqual([a.delay_for_retry(n) for n in (1, 2, 3)],
                         [b.delay_for_retry(n) for n in (1, 2, 3)])

    def test_jitter_within_cap_and_delay_within_max(self):
        p = policy(max_attempts=20, total_deadline_ms=3600000)
        for n in range(1, 20):
            self.assertTrue(0 <= p.jitter_ms(n) <= 50)
            self.assertLessEqual(p.delay_for_retry(n), 1000)

    def test_retry_beyond_attempts_exhausted(self):
        with self.assertRaises(RetryExhausted):
            policy().delay_for_retry(4)

    def test_retry_number_validated(self):
        for bad in (0, -1, True, 1.0, "1"):
            with self.assertRaises(InvalidRetryConfig, msg=repr(bad)):
                policy().delay_for_retry(bad)

    def test_plan_sum_over_deadline_refused(self):
        p = policy(jitter_cap_ms=0, total_deadline_ms=650)  # 100+200+400=700
        with self.assertRaises(RetryDeadlineExceeded):
            p.delay_plan()

    def test_plan_within_deadline(self):
        p = policy(jitter_cap_ms=0)
        self.assertEqual(p.delay_plan(), [100, 200, 400])

    def test_single_attempt_plan_empty(self):
        self.assertEqual(policy(max_attempts=1).delay_plan(), [])


class Guard(unittest.TestCase):
    def make(self, **over):
        now = [0.0]
        return RetryGuard(policy(**over), clock_ms=lambda: now[0]), now

    def test_attempt_cap_enforced(self):
        g, _ = self.make(max_attempts=2, jitter_cap_ms=0)
        self.assertEqual(g.before_attempt(), 1)
        self.assertEqual(g.next_delay_ms(), 100)
        self.assertEqual(g.before_attempt(), 2)
        with self.assertRaises(RetryExhausted):
            g.before_attempt()
        with self.assertRaises(RetryExhausted):
            g.next_delay_ms()

    def test_deadline_enforced_before_attempt(self):
        g, now = self.make()
        g.before_attempt()
        now[0] = 10001.0
        with self.assertRaises(RetryDeadlineExceeded):
            g.before_attempt()

    def test_delay_ending_past_deadline_refused_not_truncated(self):
        g, now = self.make(jitter_cap_ms=0, total_deadline_ms=150)
        g.before_attempt()
        now[0] = 100.0  # 100 elapsed + 100 delay > 150 deadline
        with self.assertRaises(RetryDeadlineExceeded):
            g.next_delay_ms()

    def test_delay_ending_exactly_at_deadline_allowed(self):
        g, now = self.make(jitter_cap_ms=0, total_deadline_ms=200)
        g.before_attempt()
        now[0] = 100.0
        self.assertEqual(g.next_delay_ms(), 100)

    def test_next_delay_before_any_attempt_refused(self):
        g, _ = self.make()
        with self.assertRaises(RetryGuardError):
            g.next_delay_ms()

    def test_clock_backwards_refused(self):
        g, now = self.make()
        now[0] = -5.0
        with self.assertRaises(RetryGuardError):
            g.elapsed_ms()

    def test_falsy_non_callable_clock_rejected(self):
        for bad in (0, False, "", []):
            with self.assertRaises(InvalidRetryConfig, msg=repr(bad)):
                RetryGuard(policy(), clock_ms=bad)

    def test_huge_int_clock_raises_guard_error_not_overflow(self):
        with self.assertRaises(RetryGuardError):
            RetryGuard(policy(), clock_ms=lambda: 10**400)

    def test_non_policy_rejected(self):
        with self.assertRaises(InvalidRetryConfig):
            RetryGuard({"max_attempts": 3})


if __name__ == "__main__":
    unittest.main()
