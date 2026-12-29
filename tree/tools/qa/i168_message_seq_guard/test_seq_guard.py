#!/usr/bin/env python3
"""Tests for the I-168 message seq guard. Run: python3 -m unittest -v"""
import os
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import seq_guard
from seq_guard import InputError, check_seqs, check_text, parse_seqs

HERE = os.path.dirname(os.path.abspath(__file__))


def codes(issues):
    return [issue.code for issue in issues]


class CheckSeqsTests(unittest.TestCase):
    def test_clean_consecutive(self):
        self.assertEqual(check_seqs([101, 102, 103]), [])

    def test_single_and_zero_start(self):
        self.assertEqual(check_seqs([7]), [])
        self.assertEqual(check_seqs([0, 1, 2]), [])

    def test_regression_reported(self):
        issues = check_seqs([101, 103, 102])
        # 101->103 is a gap, 103->102 is a regression: both reported.
        self.assertEqual(codes(issues), ["SEQ_GAP", "SEQ_REGRESSION"])

    def test_regression_without_gap(self):
        self.assertEqual(codes(check_seqs([5, 6, 4])), ["SEQ_REGRESSION"])

    def test_duplicate_rejected(self):
        issues = check_seqs([101, 102, 102, 103])
        self.assertEqual(codes(issues), ["DUPLICATE_SEQ"])
        self.assertIn("first_seen_index=1", issues[0].detail)

    def test_duplicate_not_also_regression(self):
        self.assertEqual(codes(check_seqs([3, 3])), ["DUPLICATE_SEQ"])

    def test_gap_reported_explicitly(self):
        issues = check_seqs([101, 105])
        self.assertEqual(codes(issues), ["SEQ_GAP"])
        self.assertIn("missing_count=3", issues[0].detail)
        self.assertIn("missing_first=102", issues[0].detail)
        self.assertIn("missing_last=104", issues[0].detail)

    def test_every_issue_reported_not_just_first(self):
        issues = check_seqs([1, 3, 3, 2, 6])
        self.assertEqual(
            codes(issues),
            ["SEQ_GAP", "DUPLICATE_SEQ", "SEQ_REGRESSION", "SEQ_GAP"],
        )

    def test_non_adjacent_duplicate(self):
        self.assertEqual(
            codes(check_seqs([1, 2, 3, 2])),
            ["DUPLICATE_SEQ"],
        )


class ParseTests(unittest.TestCase):
    def test_int_array(self):
        self.assertEqual(parse_seqs("[1, 2, 3]"), [1, 2, 3])

    def test_object_array(self):
        self.assertEqual(
            parse_seqs('[{"seq": 1, "text": "a"}, {"seq": 2}]'), [1, 2])

    def test_messages_wrapper(self):
        self.assertEqual(
            parse_seqs('{"messages": [{"seq": 9}, {"seq": 10}]}'), [9, 10])

    def test_json_lines(self):
        self.assertEqual(parse_seqs('{"seq": 1}\n{"seq": 2}\n'), [1, 2])
        self.assertEqual(parse_seqs("1\n2\n3\n"), [1, 2, 3])

    def test_empty_fails_closed(self):
        for text in ("", "  ", "[]"):
            with self.assertRaises(InputError):
                parse_seqs(text)

    def test_invalid_seq_values_fail_closed(self):
        for text in ('[1, "2"]', "[1, 2.5]", "[1, true]", "[1, -2]",
                     '[{"id": 1}]', "[1, null]"):
            with self.assertRaises(InputError, msg=text):
                parse_seqs(text)

    def test_duplicate_json_key_fails_closed(self):
        with self.assertRaises(InputError):
            parse_seqs('[{"seq": 1, "seq": 2}]')

    def test_non_finite_fails_closed(self):
        with self.assertRaises(InputError):
            parse_seqs("[1, NaN]")

    def test_garbage_fails_closed(self):
        with self.assertRaises(InputError):
            parse_seqs("not json at all")


class CliTests(unittest.TestCase):
    def run_cli(self, *paths):
        return subprocess.run(
            [sys.executable, os.path.join(HERE, "seq_guard.py"), *paths],
            capture_output=True, text=True)

    def write(self, text):
        handle = tempfile.NamedTemporaryFile(
            "w", suffix=".json", delete=False, encoding="utf-8")
        handle.write(text)
        handle.close()
        self.addCleanup(os.unlink, handle.name)
        return handle.name

    def test_clean_example_exit_0(self):
        result = self.run_cli(os.path.join(HERE, "examples", "clean.json"))
        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertIn("OK count=4", result.stdout)

    def test_broken_example_exit_1_all_codes(self):
        result = self.run_cli(os.path.join(HERE, "examples", "broken.json"))
        self.assertEqual(result.returncode, 1, result.stdout)
        for code in ("SEQ_GAP", "DUPLICATE_SEQ", "SEQ_REGRESSION"):
            self.assertIn(code, result.stdout)

    def test_missing_file_exit_2(self):
        result = self.run_cli(os.path.join(HERE, "examples", "nope.json"))
        self.assertEqual(result.returncode, 2)
        self.assertIn("UNREADABLE", result.stdout)

    def test_invalid_input_exit_2(self):
        result = self.run_cli(self.write("[1, 1.5]"))
        self.assertEqual(result.returncode, 2)
        self.assertIn("INVALID_INPUT", result.stdout)

    def test_no_args_exit_2(self):
        self.assertEqual(self.run_cli().returncode, 2)


class RegressionR1R2R3Tests(unittest.TestCase):
    """Muse 19 review R1-R3 regressions."""

    def run_cli_text(self, text):
        handle = tempfile.NamedTemporaryFile(
            "w", suffix=".json", delete=False, encoding="utf-8")
        handle.write(text)
        handle.close()
        self.addCleanup(os.unlink, handle.name)
        return subprocess.run(
            [sys.executable, os.path.join(HERE, "seq_guard.py"), handle.name],
            capture_output=True, text=True, timeout=30)

    # R1: huge gap, arithmetic only, no missing list.
    def test_r1_huge_gap(self):
        issues = check_seqs([1, 10 ** 12])
        self.assertEqual(codes(issues), ["SEQ_GAP"])
        self.assertIn(f"missing_count={10 ** 12 - 2}", issues[0].detail)
        self.assertIn("missing_first=2", issues[0].detail)
        self.assertIn(f"missing_last={10 ** 12 - 1}", issues[0].detail)

    def test_r1_huge_gap_cli_exit_1(self):
        result = self.run_cli_text("[1, 1000000000000]")
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("SEQ_GAP", result.stdout)
        self.assertNotIn("Traceback", result.stderr)

    # R2: input values/keys never echoed.
    def test_r2_string_seq_marker_absent(self):
        marker = "CANARY_SECRET_9f27"
        result = self.run_cli_text('[{"seq": "%s"}]' % marker)
        self.assertEqual(result.returncode, 2)
        self.assertIn("INVALID_INPUT", result.stdout)
        self.assertIn("index 0", result.stdout)
        self.assertIn("type=str", result.stdout)
        self.assertNotIn(marker, result.stdout + result.stderr)

    def test_r2_duplicate_key_marker_absent(self):
        marker = "CANARY_SECRET_9f27"
        result = self.run_cli_text(
            '[{"seq": 1, "%s": 1, "%s": 2}]' % (marker, marker))
        self.assertEqual(result.returncode, 2)
        self.assertIn("INVALID_INPUT", result.stdout)
        self.assertNotIn(marker, result.stdout + result.stderr)

    def test_r2_deep_structure_output_bounded(self):
        nested = "[" * 500 + "]" * 500
        result = self.run_cli_text('[{"seq": %s}]' % nested)
        self.assertEqual(result.returncode, 2)
        self.assertLess(len(result.stdout + result.stderr), 500)

    # R3: deep nesting -> INVALID_INPUT exit 2, no traceback.
    def test_r3_deep_nesting_exit_2(self):
        result = self.run_cli_text("[" * 100000 + "]" * 100000)
        self.assertEqual(result.returncode, 2, result.stdout + result.stderr)
        self.assertIn("INVALID_INPUT", result.stdout)
        self.assertNotIn("Traceback", result.stderr)
        self.assertNotIn("RecursionError", result.stdout + result.stderr)

    def test_r3_deep_nesting_json_lines_exit_2(self):
        # First line valid, second line deeply nested (JSON Lines path).
        result = self.run_cli_text(
            '{"seq": 1}\n' + "[" * 100000 + "]" * 100000 + "\n")
        self.assertEqual(result.returncode, 2, result.stdout + result.stderr)
        self.assertIn("INVALID_INPUT", result.stdout)
        self.assertNotIn("Traceback", result.stderr)

    def test_r3_deep_nested_seq_exit_2(self):
        with self.assertRaises(InputError):
            parse_seqs('[{"seq": ' + "[" * 20000 + "]" * 20000 + "}]")


if __name__ == "__main__":
    unittest.main()
