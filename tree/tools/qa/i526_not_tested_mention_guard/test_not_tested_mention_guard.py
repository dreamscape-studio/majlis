#!/usr/bin/env python3
"""Tests for the I-526 NOT TESTED mention guard."""

import os
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from not_tested_mention_guard import (
    CODE_EMPTY_SECTION,
    CODE_MISSING_SECTION,
    check,
)

GUARD = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                     "not_tested_mention_guard.py")


def codes(text):
    return [finding["code"] for finding in check(text)]


class CleanPasses(unittest.TestCase):
    def test_heading_with_bullets(self):
        self.assertEqual(codes(
            "# تسليم\n\n## NOT TESTED\n\n- CI لم يعمل\n- الدمج\n"), [])

    def test_inline_items_after_colon(self):
        self.assertEqual(codes(
            "تسليم\n\nNOT TESTED: BLOCKED: CI؛ NOT DONE YET: الدمج\n"),
            [])

    def test_arabic_header(self):
        self.assertEqual(codes("تسليم\n\nغير مختبر:\n- CI\n"), [])

    def test_qualified_header_leader_style(self):
        self.assertEqual(codes(
            "تسليم\n\nNOT TESTED يبقى: بوابة I-00 والدمج\n"), [])
        self.assertEqual(codes(
            "تسليم\n\nNOT TESTED عندي:\n- إعادة المراجعة\n"), [])

    def test_bold_and_bullet_header(self):
        self.assertEqual(codes("**NOT TESTED:**\n- CI\n"), [])
        self.assertEqual(codes("- NOT TESTED: CI والدمج\n"), [])

    def test_plain_line_item_not_bullet(self):
        self.assertEqual(codes("NOT TESTED\nCI لم يعمل بعد\n"), [])

    def test_placeholder_beside_named_item_passes(self):
        # Presence scope only: a named item exists.  Judging the
        # placeholder entry itself is I-514/I-525 classification.
        self.assertEqual(codes("NOT TESTED:\n- لا يوجد\n- CI\n"), [])

    def test_underscore_and_case_variants(self):
        self.assertEqual(codes("NOT_TESTED:\n- CI\n"), [])
        self.assertEqual(codes("not tested:\n- ci\n"), [])

    def test_two_full_sections(self):
        self.assertEqual(codes(
            "NOT TESTED:\n- CI\n\n## NOT TESTED\n- الدمج\n"), [])


class MissingSectionFails(unittest.TestCase):
    def test_no_section(self):
        self.assertEqual(codes("# تسليم\n\nكل شيء تم.\n"),
                         [CODE_MISSING_SECTION])

    def test_empty_file(self):
        self.assertEqual(codes(""), [CODE_MISSING_SECTION])

    def test_prose_mention_only(self):
        self.assertEqual(codes(
            "قسم NOT TESTED مطلوب في كل تقرير تسليم.\n"),
            [CODE_MISSING_SECTION])
        self.assertEqual(codes(
            "NOT TESTED is required in every delivery report.\n"),
            [CODE_MISSING_SECTION])

    def test_hidden_in_fence(self):
        self.assertEqual(codes(
            "تسليم\n\n```\nNOT TESTED:\n- CI\n```\n"),
            [CODE_MISSING_SECTION])

    def test_hidden_in_unclosed_fence(self):
        self.assertEqual(codes("تسليم\n\n```\nNOT TESTED:\n- CI\n"),
                         [CODE_MISSING_SECTION])

    def test_hidden_in_quote(self):
        self.assertEqual(codes("تسليم\n\n> NOT TESTED:\n> - CI\n"),
                         [CODE_MISSING_SECTION])

    def test_hidden_in_inline_code(self):
        self.assertEqual(codes("تسليم\n\n`NOT TESTED:`\n- CI\n"),
                         [CODE_MISSING_SECTION])

    def test_hidden_in_html_comment(self):
        self.assertEqual(codes(
            "تسليم\n\n<!-- NOT TESTED:\n- CI -->\n"),
            [CODE_MISSING_SECTION])
        self.assertEqual(codes(
            "تسليم\n\n<!--\nNOT TESTED:\n- CI\n"),
            [CODE_MISSING_SECTION])

    def test_hidden_in_indented_code(self):
        self.assertEqual(codes("تسليم\n\n    NOT TESTED:\n    - CI\n"),
                         [CODE_MISSING_SECTION])


class EmptySectionFails(unittest.TestCase):
    def test_header_only(self):
        findings = check("تسليم\n\n## NOT TESTED\n")
        self.assertEqual([f["code"] for f in findings],
                         [CODE_EMPTY_SECTION])
        self.assertEqual(findings[0]["line"], 3)

    def test_blank_lines_only(self):
        self.assertEqual(codes("NOT TESTED:\n\n\n"),
                         [CODE_EMPTY_SECTION])

    def test_placeholder_only_arabic(self):
        self.assertEqual(codes("NOT TESTED: لا يوجد\n"),
                         [CODE_EMPTY_SECTION])
        self.assertEqual(codes("NOT TESTED:\n- لا يوجد\n"),
                         [CODE_EMPTY_SECTION])

    def test_placeholder_only_english(self):
        for placeholder in ("none", "TBD", "N/A", "...", "—"):
            self.assertEqual(codes(f"NOT TESTED: {placeholder}\n"),
                             [CODE_EMPTY_SECTION], placeholder)

    def test_items_only_under_later_heading(self):
        self.assertEqual(codes(
            "## NOT TESTED\n\n## ملاحظات\n\n- CI\n"),
            [CODE_EMPTY_SECTION])

    def test_items_only_in_fence(self):
        self.assertEqual(codes(
            "NOT TESTED:\n\n```\n- CI\n```\n"),
            [CODE_EMPTY_SECTION])

    def test_items_only_in_inline_code(self):
        self.assertEqual(codes("NOT TESTED:\n- `CI`\n"),
                         [CODE_EMPTY_SECTION])

    def test_empty_section_beside_full_one_still_fails(self):
        findings = check(
            "NOT TESTED:\n\n## NOT TESTED\n- CI\n")
        self.assertEqual([f["code"] for f in findings],
                         [CODE_EMPTY_SECTION])
        self.assertEqual(findings[0]["line"], 1)

    def test_punctuation_only_item(self):
        self.assertEqual(codes("NOT TESTED:\n- ...\n- —\n"),
                         [CODE_EMPTY_SECTION])


    def test_free_phrase_placeholder_sole_item_fails_r1(self):
        # Muse 15 review probes (seq 23573): a sole free-phrase
        # placeholder names no item and must fail closed.
        for placeholder in ("سيتم التحديد لاحقًا", "يحدد فيما بعد",
                            "to be determined later", "pending"):
            self.assertEqual(
                codes(f"NOT TESTED:\n- {placeholder}\n"),
                [CODE_EMPTY_SECTION], placeholder)

    def test_free_phrase_placeholder_beside_named_item_passes_r1(self):
        self.assertEqual(codes(
            "NOT TESTED:\n- سيتم التحديد لاحقًا\n- CI\n"), [])


class CliContract(unittest.TestCase):
    def run_guard(self, *args):
        return subprocess.run(
            [sys.executable, GUARD, *args],
            capture_output=True, text=True, timeout=30)

    def write_temp(self, content, mode="w"):
        handle = tempfile.NamedTemporaryFile(
            mode, suffix=".md", delete=False,
            encoding=None if "b" in mode else "utf-8")
        handle.write(content)
        handle.close()
        self.addCleanup(os.unlink, handle.name)
        return handle.name

    def test_clean_exit_0(self):
        result = self.run_guard(
            self.write_temp("NOT TESTED:\n- CI\n"))
        self.assertEqual(result.returncode, 0)
        self.assertIn('"ok": true', result.stdout)

    def test_planted_exit_1(self):
        result = self.run_guard(self.write_temp("تسليم بلا قسم\n"))
        self.assertEqual(result.returncode, 1)
        self.assertIn(CODE_MISSING_SECTION, result.stdout)

    def test_absent_exit_2_no_traceback(self):
        result = self.run_guard("/nonexistent/i526-absent.md")
        self.assertEqual(result.returncode, 2)
        self.assertIn("INPUT_UNREADABLE", result.stdout)
        self.assertNotIn("Traceback", result.stderr)

    def test_no_argument_exit_2(self):
        result = self.run_guard()
        self.assertEqual(result.returncode, 2)
        self.assertIn("INPUT_UNREADABLE", result.stdout)

    def test_invalid_utf8_exit_2(self):
        result = self.run_guard(
            self.write_temp(b"NOT TESTED:\n- \xff\xfe\n", "wb"))
        self.assertEqual(result.returncode, 2)
        self.assertIn("INPUT_UNREADABLE", result.stdout)

    def test_directory_exit_2(self):
        result = self.run_guard(tempfile.gettempdir())
        self.assertEqual(result.returncode, 2)
        self.assertIn("INPUT_UNREADABLE", result.stdout)


if __name__ == "__main__":
    unittest.main()
