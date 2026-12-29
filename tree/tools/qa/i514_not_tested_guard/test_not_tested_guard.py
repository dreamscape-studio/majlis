#!/usr/bin/env python3
"""Tests for the I-514 NOT TESTED completeness guard."""

import os
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import not_tested_guard as guard

HERE = os.path.dirname(os.path.abspath(__file__))

COMPLETE = """تسليم I-514 لمراجعة غير المنفذ.

NOT TESTED:
- BLOCKED: مراجعة غير المنفذ وقبول Leader وبوابة I-00، منذ 2026-12-28.
- NOT DONE YET: ربط إنتاجي وCI؛ owner: Muse 11؛ next: ربطه عند الدمج عبر I-00.
"""


def codes(text):
    return [f["code"] for f in guard.check(text)]


class CheckTests(unittest.TestCase):
    def test_complete_passes(self):
        self.assertEqual(codes(COMPLETE), [])

    def test_missing_section(self):
        self.assertEqual(codes("تسليم بلا قسم.\n"),
                         [guard.CODE_MISSING_SECTION])

    def test_empty_section(self):
        self.assertEqual(codes("NOT TESTED:\n"),
                         [guard.CODE_EMPTY_SECTION])

    def test_placeholder_only_section(self):
        self.assertEqual(codes("NOT TESTED: لا يوجد\n"),
                         [guard.CODE_EMPTY_SECTION])

    def test_blocked_without_date(self):
        text = "NOT TESTED:\n- BLOCKED: مراجعة غير المنفذ.\n"
        self.assertEqual(codes(text), [guard.CODE_BLOCKED_WITHOUT_DATE])

    def test_blocked_invalid_date(self):
        text = "NOT TESTED:\n- BLOCKED: مراجعة، منذ 2026-02-30.\n"
        self.assertEqual(codes(text), [guard.CODE_INVALID_DATE])

    def test_blocked_eastern_digits_date(self):
        text = "NOT TESTED:\n- BLOCKED: مراجعة، منذ ٢٠٢٦-١٢-٢٨.\n"
        self.assertEqual(codes(text), [])

    def test_not_done_missing_owner(self):
        text = "NOT TESTED:\n- NOT DONE YET: ربط CI؛ next: عند الدمج.\n"
        self.assertEqual(codes(text), [guard.CODE_MISSING_OWNER])

    def test_not_done_missing_next(self):
        text = "NOT TESTED:\n- NOT DONE YET: ربط CI؛ owner: Muse 11.\n"
        self.assertEqual(codes(text), [guard.CODE_MISSING_NEXT])

    def test_not_done_placeholder_owner_and_next(self):
        text = ("NOT TESTED:\n- NOT DONE YET: ربط CI؛ "
                "owner: TBD؛ next: لاحقًا.\n")
        self.assertEqual(codes(text),
                         [guard.CODE_MISSING_OWNER, guard.CODE_MISSING_NEXT])

    def test_arabic_owner_and_next_labels(self):
        text = ("NOT TESTED:\n- NOT DONE YET: ربط CI؛ "
                "المالك: Muse 11؛ الخطوة التالية: ربطه عند الدمج.\n")
        self.assertEqual(codes(text), [])

    def test_unclassified_bullet(self):
        text = "NOT TESTED:\n- مراجعة غير المنفذ وبوابة I-00.\n"
        self.assertEqual(codes(text), [guard.CODE_UNCLASSIFIED])

    def test_wrapped_entry_fields_on_continuation(self):
        text = ("NOT TESTED:\n- NOT DONE YET: ربط إنتاجي\n"
                "  وCI؛ owner: Muse 11؛\n"
                "  next: ربطه عند الدمج عبر I-00.\n")
        self.assertEqual(codes(text), [])

    def test_hidden_section_in_fence_does_not_count(self):
        text = "```\n" + COMPLETE + "```\n"
        self.assertEqual(codes(text), [guard.CODE_MISSING_SECTION])

    def test_unclosed_fence_hides_section(self):
        text = "```\n" + COMPLETE
        self.assertEqual(codes(text), [guard.CODE_MISSING_SECTION])

    def test_quoted_section_does_not_count(self):
        text = "\n".join("> " + line for line in COMPLETE.splitlines())
        self.assertEqual(codes(text), [guard.CODE_MISSING_SECTION])

    def test_inline_code_header_does_not_count(self):
        text = "`NOT TESTED:`\n- BLOCKED: مراجعة، منذ 2026-12-28.\n"
        self.assertEqual(codes(text), [guard.CODE_MISSING_SECTION])

    def test_html_comment_section_does_not_count(self):
        text = "<!--\n" + COMPLETE + "-->\n"
        self.assertEqual(codes(text), [guard.CODE_MISSING_SECTION])

    def test_inline_combined_line(self):
        text = ("NOT TESTED: BLOCKED: مراجعة Leader، منذ 2026-12-28؛ "
                "NOT DONE YET: ربط CI؛ owner: Muse 11؛ "
                "next: عند الدمج.\n")
        self.assertEqual(codes(text), [])

    def test_inline_unclassified(self):
        self.assertEqual(codes("NOT TESTED: مراجعة وبوابة.\n"),
                         [guard.CODE_UNCLASSIFIED])

    def test_valid_entry_does_not_mask_bad(self):
        text = COMPLETE + "- BLOCKED: بند آخر بلا تاريخ.\n"
        self.assertEqual(codes(text), [guard.CODE_BLOCKED_WITHOUT_DATE])

    def test_placeholder_entry_beside_valid_is_flagged(self):
        # R1 (Muse 20 review seq 23174): placeholder entries were
        # filtered before checking, so each of these passed beside a
        # valid BLOCKED entry.  Every entry must be classified and
        # carry its fields, placeholder or not.
        base = ("NOT TESTED:\n"
                "- BLOCKED: مراجعة غير المنفذ، منذ 2026-12-28.\n")
        cases = [
            ("- BLOCKED: TBD\n", [guard.CODE_BLOCKED_WITHOUT_DATE]),
            ("- BLOCKED: لا يوجد\n", [guard.CODE_BLOCKED_WITHOUT_DATE]),
            ("- BLOCKED:\n", [guard.CODE_BLOCKED_WITHOUT_DATE]),
            ("- NOT DONE YET: TBD\n",
             [guard.CODE_MISSING_OWNER, guard.CODE_MISSING_NEXT]),
            ("- TBD\n", [guard.CODE_UNCLASSIFIED]),
        ]
        for extra, expected in cases:
            with self.subTest(extra=extra):
                self.assertEqual(codes(base + extra), expected)

    def test_bold_header_and_labels(self):
        text = ("**NOT TESTED:**\n"
                "- **BLOCKED:** مراجعة، منذ 2026-12-28.\n")
        self.assertEqual(codes(text), [])


class CliTests(unittest.TestCase):
    def run_guard(self, *args):
        return subprocess.run(
            [sys.executable, os.path.join(HERE, "not_tested_guard.py"),
             *args], capture_output=True, text=True)

    def test_clean_sample_exit0(self):
        result = self.run_guard(os.path.join(HERE, "samples", "clean.md"))
        self.assertEqual(result.returncode, 0, result.stdout)

    def test_planted_sample_exit1(self):
        result = self.run_guard(
            os.path.join(HERE, "samples", "planted.md"))
        self.assertEqual(result.returncode, 1)
        self.assertIn(guard.CODE_BLOCKED_WITHOUT_DATE, result.stdout)
        self.assertIn(guard.CODE_MISSING_OWNER, result.stdout)
        self.assertIn(guard.CODE_MISSING_NEXT, result.stdout)

    def test_missing_file_exit2_no_traceback(self):
        result = self.run_guard(os.path.join(HERE, "nope.md"))
        self.assertEqual(result.returncode, 2)
        self.assertIn(guard.CODE_INPUT_UNREADABLE, result.stdout)
        self.assertNotIn("Traceback", result.stderr)

    def test_non_utf8_exit2(self):
        with tempfile.NamedTemporaryFile(delete=False) as handle:
            handle.write(b"\xff\xfe\x00bad")
            path = handle.name
        try:
            result = self.run_guard(path)
            self.assertEqual(result.returncode, 2)
            self.assertIn(guard.CODE_INPUT_UNREADABLE, result.stdout)
        finally:
            os.unlink(path)

    def test_bad_usage_exit2(self):
        self.assertEqual(self.run_guard().returncode, 2)


if __name__ == "__main__":
    unittest.main()
