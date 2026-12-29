#!/usr/bin/env python3
import copy
import json
import pathlib
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from request_timeout_guard import PolicyError, RequestTimeoutGuard

BASE = {
    "connect_timeout_ms": 2000,
    "read_timeout_ms": 5000,
    "total_timeout_ms": 30000,
    "max_retries": 3,
    "retry_backoff_ms": 500,
    "max_backoff_ms": 4000,
    "retryable_statuses": [429, 502, 503, 504],
}


def guard(**overrides):
    policy = copy.deepcopy(BASE)
    policy.update(overrides)
    return RequestTimeoutGuard(policy)


class PolicyValidation(unittest.TestCase):
    def test_valid_policy(self):
        g = guard()
        self.assertEqual(g.total_ms, 30000)
        self.assertIn(503, g.retryable_statuses)

    def test_from_json(self):
        self.assertEqual(RequestTimeoutGuard.from_json(json.dumps(BASE)).max_retries, 3)

    def test_invalid_json_rejected(self):
        with self.assertRaises(PolicyError):
            RequestTimeoutGuard.from_json("{not json")

    def test_unknown_key_rejected(self):
        with self.assertRaises(PolicyError):
            guard(extra=1)

    def test_duplicate_json_key_rejected(self):
        # R1: last-wins would silently accept total 1 then 30000.
        text = json.dumps(BASE).replace(
            '"total_timeout_ms": 30000',
            '"total_timeout_ms": 1, "total_timeout_ms": 30000')
        with self.assertRaises(PolicyError):
            RequestTimeoutGuard.from_json(text)
        # Control: the same policy without duplication is accepted.
        self.assertEqual(RequestTimeoutGuard.from_json(json.dumps(BASE)).total_ms, 30000)

    def test_deeply_nested_json_rejected(self):
        # R2: must surface as PolicyError, never a leaked RecursionError.
        with self.assertRaises(PolicyError):
            RequestTimeoutGuard.from_json("[" * 100000 + "]" * 100000)
        self.assertEqual(RequestTimeoutGuard.from_json(json.dumps(BASE)).max_retries, 3)

    def test_mixed_type_unknown_keys_rejected(self):
        # R3: direct construction must not leak TypeError from sorted().
        policy = copy.deepcopy(BASE)
        policy[1] = "x"
        policy["extra"] = 1
        with self.assertRaises(PolicyError):
            RequestTimeoutGuard(policy)
        self.assertEqual(guard().total_ms, 30000)

    def test_missing_key_rejected(self):
        policy = copy.deepcopy(BASE); del policy["read_timeout_ms"]
        with self.assertRaises(PolicyError):
            RequestTimeoutGuard(policy)

    def test_bool_and_float_rejected(self):
        with self.assertRaises(PolicyError):
            guard(connect_timeout_ms=True)
        with self.assertRaises(PolicyError):
            guard(read_timeout_ms=1.5)

    def test_non_positive_rejected(self):
        with self.assertRaises(PolicyError):
            guard(total_timeout_ms=0)
        with self.assertRaises(PolicyError):
            guard(retry_backoff_ms=-1)

    def test_connect_over_total_rejected(self):
        with self.assertRaises(PolicyError):
            guard(connect_timeout_ms=30001)

    def test_backoff_over_max_rejected(self):
        with self.assertRaises(PolicyError):
            guard(retry_backoff_ms=4001)

    def test_retries_cap(self):
        with self.assertRaises(PolicyError):
            guard(max_retries=11)
        self.assertEqual(guard(max_retries=0).max_retries, 0)

    def test_statuses_validated(self):
        with self.assertRaises(PolicyError):
            guard(retryable_statuses=[])
        with self.assertRaises(PolicyError):
            guard(retryable_statuses=[503, 503])
        with self.assertRaises(PolicyError):
            guard(retryable_statuses=[99])
        with self.assertRaises(PolicyError):
            guard(retryable_statuses=["503"])


class RetryPlanning(unittest.TestCase):
    def test_retryable_status_retries_with_backoff(self):
        plan = guard().plan_retry(0, 1000, 503)
        self.assertEqual(plan, {"retry": True, "delay_ms": 500, "reason": "ok"})

    def test_backoff_doubles_and_caps(self):
        g = guard(max_retries=10, total_timeout_ms=600000, max_backoff_ms=4000)
        self.assertEqual(g.plan_retry(1, 0, 502)["delay_ms"], 1000)
        self.assertEqual(g.plan_retry(3, 0, 502)["delay_ms"], 4000)
        self.assertEqual(g.plan_retry(9, 0, 502)["delay_ms"], 4000)

    def test_non_retryable_status_stops(self):
        plan = guard().plan_retry(0, 0, 400)
        self.assertFalse(plan["retry"])
        self.assertEqual(plan["reason"], "status_not_retryable")

    def test_network_error_none_status_retries(self):
        self.assertTrue(guard().plan_retry(0, 0, None)["retry"])

    def test_retries_exhausted(self):
        plan = guard().plan_retry(3, 0, 503)
        self.assertEqual(plan["reason"], "retries_exhausted")

    def test_total_budget_fail_closed(self):
        # elapsed 28000 + delay 500 + connect 2000 > total 30000
        plan = guard().plan_retry(0, 28000, 503)
        self.assertFalse(plan["retry"])
        self.assertEqual(plan["reason"], "total_budget_exceeded")

    def test_exact_budget_boundary_allowed(self):
        # 27500 + 500 + 2000 == 30000
        self.assertTrue(guard().plan_retry(0, 27500, 503)["retry"])

    def test_attempt_deadline_clamped(self):
        g = guard()
        self.assertEqual(g.attempt_deadline_ms(0), 7000)
        self.assertEqual(g.attempt_deadline_ms(28000), 2000)
        self.assertEqual(g.attempt_deadline_ms(30000), 0)
        self.assertEqual(g.attempt_deadline_ms(99999), 0)

    def test_bad_inputs_rejected(self):
        g = guard()
        with self.assertRaises(PolicyError):
            g.plan_retry(-1, 0, 503)
        with self.assertRaises(PolicyError):
            g.plan_retry(0, -1, 503)
        with self.assertRaises(PolicyError):
            g.plan_retry(0, 0, 99)


class Cli(unittest.TestCase):
    def run_cli(self, policy):
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as fh:
            json.dump(policy, fh); path = fh.name
        return subprocess.run(
            [sys.executable, str(pathlib.Path(__file__).parent / "request_timeout_guard.py"), path],
            capture_output=True, text=True)

    def test_cli_ok(self):
        p = self.run_cli(BASE)
        self.assertEqual(p.returncode, 0)
        self.assertTrue(json.loads(p.stdout)["ok"])

    def test_cli_bad_policy_exit_1(self):
        bad = copy.deepcopy(BASE); bad["total_timeout_ms"] = 1
        p = self.run_cli(bad)
        self.assertEqual(p.returncode, 1)
        self.assertFalse(json.loads(p.stdout)["ok"])

    def test_cli_non_utf8_policy_exit_1_json(self):
        # R2: no traceback, a JSON verdict on stdout, exit 1.
        with tempfile.NamedTemporaryFile("wb", suffix=".json", delete=False) as fh:
            fh.write(b'{"total_timeout_ms": "\xff"}'); path = fh.name
        p = subprocess.run(
            [sys.executable, str(pathlib.Path(__file__).parent / "request_timeout_guard.py"), path],
            capture_output=True, text=True)
        self.assertEqual(p.returncode, 1)
        self.assertFalse(json.loads(p.stdout)["ok"])
        self.assertNotIn("Traceback", p.stderr)

    def test_cli_duplicate_key_exit_1_json(self):
        text = json.dumps(BASE).replace(
            '"total_timeout_ms": 30000',
            '"total_timeout_ms": 1, "total_timeout_ms": 30000')
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as fh:
            fh.write(text); path = fh.name
        p = subprocess.run(
            [sys.executable, str(pathlib.Path(__file__).parent / "request_timeout_guard.py"), path],
            capture_output=True, text=True)
        self.assertEqual(p.returncode, 1)
        self.assertFalse(json.loads(p.stdout)["ok"])


if __name__ == "__main__":
    unittest.main()
