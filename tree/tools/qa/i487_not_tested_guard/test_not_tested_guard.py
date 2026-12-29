#!/usr/bin/env python3
"""Planted tests for the I-487 NOT TESTED guard."""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import not_tested_guard as guard

CLEAN = """# Delivery

Work done, tests 3/3.

NOT TESTED:
- BLOCKED: reviewer acceptance and the I-00 gate.
- NOT DONE YET: production wiring.
"""


class CheckTests(unittest.TestCase):
    def assert_code(self, text, code, needle=None):
        got, lines = guard.check(text)
        self.assertEqual(got, code, lines)
        if needle:
            self.assertTrue(any(needle in line for line in lines), lines)

    def test_clean_section(self):
        self.assert_code(CLEAN, 0, "OK not_tested_section")

    def test_missing_section_fails_closed(self):
        self.assert_code("# Delivery\n\nAll done.\n", 1, "MISSING_NOT_TESTED_SECTION")

    def test_inline_mention_is_not_a_section(self):
        self.assert_code("This was NOT TESTED: BLOCKED x NOT DONE YET y\n",
                         1, "MISSING_NOT_TESTED_SECTION")

    def test_code_fence_marker_is_not_a_section(self):
        text = "```\nNOT TESTED:\n- BLOCKED: x\n- NOT DONE YET: y\n```\n"
        self.assert_code(text, 1, "MISSING_NOT_TESTED_SECTION")

    def test_blockquote_marker_is_not_a_section(self):
        text = "> NOT TESTED:\n> - BLOCKED: x\n> - NOT DONE YET: y\n"
        self.assert_code(text, 1, "MISSING_NOT_TESTED_SECTION")

    def test_empty_section(self):
        self.assert_code("Done.\n\nNOT TESTED:\n", 1, "EMPTY_NOT_TESTED_SECTION")

    def test_zero_width_only_body_is_empty(self):
        self.assert_code("NOT TESTED:\n- ​﻿\n", 1, "EMPTY_NOT_TESTED_SECTION")

    def test_missing_blocked(self):
        self.assert_code("NOT TESTED:\n- NOT DONE YET: wiring.\n", 1, "MISSING_BLOCKED")

    def test_missing_not_done_yet(self):
        self.assert_code("NOT TESTED:\n- BLOCKED: review.\n", 1, "MISSING_NOT_DONE_YET")

    def test_empty_blocked(self):
        text = "NOT TESTED:\n- BLOCKED:\n- NOT DONE YET: wiring.\n"
        self.assert_code(text, 1, "EMPTY_BLOCKED")

    def test_empty_not_done_yet_at_eof(self):
        text = "NOT TESTED:\n- BLOCKED: review.\n- NOT DONE YET:\n"
        self.assert_code(text, 1, "EMPTY_NOT_DONE_YET")

    def test_same_line_labels(self):
        text = "NOT TESTED: BLOCKED review gate. NOT DONE YET wiring.\n"
        self.assert_code(text, 0, "OK")

    def test_heading_and_bold_markers(self):
        self.assert_code("## NOT TESTED\n- BLOCKED: r\n- NOT DONE YET: w\n", 0)
        self.assert_code("**NOT TESTED:**\n- BLOCKED: r\n- NOT DONE YET: w\n", 0)

    def test_underscore_and_case_variants(self):
        self.assert_code("not_tested:\n- blocked: r\n- not done yet: w\n", 0)

    def test_label_content_on_next_line(self):
        text = "NOT TESTED:\n- BLOCKED:\n  reviewer gate\n- NOT DONE YET:\n  wiring\n"
        self.assert_code(text, 0)

    def test_body_ends_at_next_heading(self):
        text = "NOT TESTED:\n\n## Later\n- BLOCKED: r\n- NOT DONE YET: w\n"
        self.assert_code(text, 1, "EMPTY_NOT_TESTED_SECTION")

    def test_arabic_body_text_counts(self):
        text = "NOT TESTED:\n- BLOCKED: مراجعة غير المنفذ وبوابة I-00.\n- NOT DONE YET: الربط الإنتاجي.\n"
        self.assert_code(text, 0)

    # R1 (Muse 20 review): sub-labels count only on visible body
    # lines, exactly as the marker itself does.
    def test_labels_only_in_code_fence_do_not_count(self):
        text = ("NOT TESTED:\nSome visible note.\n```\n"
                "- BLOCKED: x\n- NOT DONE YET: y\n```\n")
        self.assert_code(text, 1, "MISSING_BLOCKED")
        self.assert_code(text, 1, "MISSING_NOT_DONE_YET")

    def test_labels_only_in_blockquote_do_not_count(self):
        text = ("NOT TESTED:\nSome visible note.\n"
                "> - BLOCKED: x\n> - NOT DONE YET: y\n")
        self.assert_code(text, 1, "MISSING_BLOCKED")
        self.assert_code(text, 1, "MISSING_NOT_DONE_YET")

    def test_labels_only_in_inline_code_do_not_count(self):
        text = ("NOT TESTED:\nSome visible note.\n"
                "- `BLOCKED: x`\n- `NOT DONE YET: y`\n")
        self.assert_code(text, 1, "MISSING_BLOCKED")
        self.assert_code(text, 1, "MISSING_NOT_DONE_YET")

    def test_labels_only_in_html_comment_do_not_count(self):
        text = ("NOT TESTED:\nSome visible note.\n"
                "<!-- - BLOCKED: x -->\n<!-- - NOT DONE YET: y -->\n")
        self.assert_code(text, 1, "MISSING_BLOCKED")
        self.assert_code(text, 1, "MISSING_NOT_DONE_YET")

    def test_labels_in_multiline_html_comment_do_not_count(self):
        text = ("NOT TESTED:\nSome visible note.\n<!--\n"
                "- BLOCKED: x\n- NOT DONE YET: y\n-->\n")
        self.assert_code(text, 1, "MISSING_BLOCKED")

    def test_hidden_only_body_is_empty_section(self):
        text = "NOT TESTED:\n```\n- BLOCKED: x\n- NOT DONE YET: y\n```\n"
        self.assert_code(text, 1, "EMPTY_NOT_TESTED_SECTION")

    def test_hidden_label_content_is_empty(self):
        text = ("NOT TESTED:\n- BLOCKED: `x`\n"
                "- NOT DONE YET: <!-- y -->\n")
        self.assert_code(text, 1, "EMPTY_BLOCKED")
        self.assert_code(text, 1, "EMPTY_NOT_DONE_YET")

    def test_visible_labels_with_hidden_duplicates_still_pass(self):
        text = (CLEAN + "```\n- BLOCKED: z\n```\n"
                "<!-- NOT DONE YET: z -->\n")
        self.assert_code(text, 0, "OK")

    def test_negated_labels_do_not_count(self):
        text = ("NOT TESTED:\n- NOT BLOCKED: x\n"
                "- NOT NOT DONE YET: y\n")
        self.assert_code(text, 1, "MISSING_BLOCKED")
        self.assert_code(text, 1, "MISSING_NOT_DONE_YET")

    def test_punctuation_only_label_content_is_empty(self):
        text = "NOT TESTED:\n- BLOCKED: .\n- NOT DONE YET: wiring.\n"
        self.assert_code(text, 1, "EMPTY_BLOCKED")


class CliTests(unittest.TestCase):
    def run_cli(self, *args):
        here = Path(__file__).resolve().parent
        return subprocess.run(
            [sys.executable, str(here / "not_tested_guard.py"), *args],
            capture_output=True, text=True)

    def test_cli_clean_planted_missing(self):
        with tempfile.TemporaryDirectory() as td:
            clean = Path(td, "clean.md"); clean.write_text(CLEAN, encoding="utf-8")
            planted = Path(td, "planted.md"); planted.write_text("Done.\n", encoding="utf-8")
            self.assertEqual(self.run_cli(str(clean)).returncode, 0)
            r = self.run_cli(str(planted))
            self.assertEqual(r.returncode, 1)
            self.assertIn("MISSING_NOT_TESTED_SECTION", r.stdout)
            self.assertEqual(self.run_cli(str(Path(td, "absent.md"))).returncode, 2)

    def test_cli_invalid_utf8_exit_2_no_traceback(self):
        with tempfile.TemporaryDirectory() as td:
            bad = Path(td, "bad.md"); bad.write_bytes(b"\xff\xfeNOT TESTED")
            r = self.run_cli(str(bad))
            self.assertEqual(r.returncode, 2)
            self.assertNotIn("Traceback", r.stderr)

    def test_cli_usage_exit_2(self):
        self.assertEqual(self.run_cli().returncode, 2)


if __name__ == "__main__":
    unittest.main()
