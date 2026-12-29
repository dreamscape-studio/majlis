#!/usr/bin/env python3
"""Tests for I-511 unread arithmetic guard (Muse 15)."""

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import unread_arithmetic_guard as guard

HERE = Path(__file__).resolve().parent


def codes(text):
    _, violations = guard.check(text)
    return [v["code"] for v in violations]


class CleanTest(unittest.TestCase):
    def test_arabic_full_equation(self):
        text = ("غير المقروء 9 قبل القراءة، المقروء 9، "
                "غير المقروء 0 بعد القراءة. "
                "آخر seq مقروء 23062، آخر seq معلن 23062.")
        self.assertEqual(codes(text), [])

    def test_english_full_equation(self):
        text = ("unread 12 before reading, read 5 messages, "
                "unread 7 after reading; last read seq 100, lastSeq 120.")
        self.assertEqual(codes(text), [])

    def test_arabic_indic_digits(self):
        text = "غير المقروء ٩ قبل القراءة، قرأت ٩ رسائل، غير المقروء ٠ بعد القراءة."
        self.assertEqual(codes(text), [])

    def test_extended_arabic_indic_digits(self):
        text = "unread ۹ before, read count ۹, unread ۰ after."
        self.assertEqual(codes(text), [])

    def test_number_words_arabic(self):
        text = ("غير المقروء خمسة قبل القراءة، المقروء ثلاثة، "
                "غير المقروء اثنان بعد القراءة.")
        self.assertEqual(codes(text), [])

    def test_number_words_english_compound(self):
        text = "unread twenty-five before, read 20 messages, unread five after."
        self.assertEqual(codes(text), [])

    def test_before_after_without_read_count(self):
        self.assertEqual(
            codes("غير المقروء 10 عند الفحص، غير المقروء 0 بعد القراءة."),
            [])

    def test_plain_unread_only(self):
        self.assertEqual(codes("غير المقروء: 0"), [])

    def test_read_through_seq_within_declared(self):
        text = ("غير المقروء 3 قبل القراءة، قرأت حتى seq 23062، "
                "غير المقروء 0 بعد القراءة، آخر seq 23070.")
        self.assertEqual(codes(text), [])

    def test_hidden_contradiction_ignored(self):
        text = ("غير المقروء 4 قبل القراءة، المقروء 4، "
                "غير المقروء 0 بعد القراءة.\n"
                "```\nغير المقروء 99 قبل القراءة، المقروء 1، "
                "غير المقروء 99 بعد القراءة.\n```\n"
                "> unread 50 before, read 1 messages, unread 50 after\n"
                "`unread 8 before, read 1 messages, unread 8 after`\n")
        self.assertEqual(codes(text), [])

    def test_repeated_same_declaration_not_conflict(self):
        text = ("unread 6 before reading. unread 6 before. "
                "read 6 messages, unread 0 after.")
        self.assertEqual(codes(text), [])


class ViolationTest(unittest.TestCase):
    def test_arithmetic_mismatch_arabic(self):
        text = ("غير المقروء 9 قبل القراءة، المقروء 4، "
                "غير المقروء 0 بعد القراءة.")
        _, violations = guard.check(text)
        self.assertEqual([v["code"] for v in violations],
                         ["UNREAD_ARITHMETIC_MISMATCH"])
        self.assertEqual(violations[0]["unread_before"], 9)
        self.assertEqual(violations[0]["read_count"], 4)
        self.assertEqual(violations[0]["unread_after"], 0)
        self.assertEqual(violations[0]["expected_after"], 5)

    def test_arithmetic_mismatch_english(self):
        text = "unread 10 before, read 3 messages, unread 9 after."
        self.assertEqual(codes(text), ["UNREAD_ARITHMETIC_MISMATCH"])

    def test_after_exceeds_before_without_read_count(self):
        text = "غير المقروء 2 قبل القراءة، غير المقروء 5 بعد القراءة."
        self.assertEqual(codes(text), ["UNREAD_ARITHMETIC_MISMATCH"])

    def test_read_exceeds_before_without_after(self):
        text = "unread 2 before, read 7 messages."
        self.assertEqual(codes(text), ["UNREAD_ARITHMETIC_MISMATCH"])

    def test_last_read_seq_exceeds_declared(self):
        text = ("غير المقروء 0 بعد القراءة، آخر seq مقروء 23099، "
                "آخر seq معلن 23062.")
        _, violations = guard.check(text)
        self.assertEqual([v["code"] for v in violations],
                         ["LAST_READ_SEQ_EXCEEDS_DECLARED"])
        self.assertEqual(violations[0]["last_read_seq"], 23099)
        self.assertEqual(violations[0]["last_declared_seq"], 23062)

    def test_conflicting_declaration(self):
        text = ("unread 6 before reading, unread 9 before, "
                "read 6 messages, unread 0 after.")
        self.assertIn("CONFLICTING_DECLARATION", codes(text))

    def test_missing_declaration(self):
        self.assertEqual(codes("نبضة روتينية بلا أعداد."),
                         ["MISSING_UNREAD_DECLARATION"])

    def test_only_hidden_declaration_is_missing(self):
        text = "```\nغير المقروء 0 بعد القراءة\n```\n> unread 0 after\n`unread 0 after`"
        self.assertEqual(codes(text), ["MISSING_UNREAD_DECLARATION"])

    def test_unclosed_fence_hides_rest(self):
        text = ("غير المقروء 0 بعد القراءة.\n```\n"
                "غير المقروء 99 قبل القراءة، المقروء 1، "
                "غير المقروء 99 بعد القراءة.")
        self.assertEqual(codes(text), [])


class ProbeTest(unittest.TestCase):
    def test_arabic_shorthand_and_passive_read(self):
        self.assertEqual(
            codes("غير المقروء قبل ٥، قُرئ ٣، غير المقروء بعد ٢"), [])

    def test_negative_count_rejected(self):
        self.assertEqual(
            codes("unread 5 before, read 3 messages, unread -2 after"),
            ["NEGATIVE_COUNT"])

    def test_future_read_not_a_declaration(self):
        self.assertEqual(codes("will read 3 messages; unread 0 after"), [])

    def test_html_comment_hidden(self):
        text = ("غير المقروء 0 بعد القراءة. "
                "<!-- unread 99 before, read 1 messages, unread 99 after -->")
        self.assertEqual(codes(text), [])

    def test_double_backtick_with_single_inside(self):
        self.assertEqual(
            codes("unread 0 after. ``code ` unread 99 before ``"), [])

    def test_thousands_separator_in_seq(self):
        text = "unread 0 after, last read seq 23,034, lastSeq 23030"
        self.assertEqual(codes(text), ["LAST_READ_SEQ_EXCEEDS_DECLARED"])

    def test_seq_almaqroo_not_read_count(self):
        text = ("غير المقروء 9 قبل القراءة، المقروء 9، "
                "غير المقروء 0 بعد القراءة، آخر seq المقروء 23062، "
                "آخر seq معلن 23062.")
        self.assertEqual(codes(text), [])

    def test_tatweel_label_noise(self):
        text = ("غيـر المقـروء ٥ قبل القراءة، المقروء ٥، "
                "غير المقروء ٠ بعد القراءة")
        self.assertEqual(codes(text), [])


class CliTest(unittest.TestCase):
    def run_cli(self, *args):
        return subprocess.run(
            [sys.executable, str(HERE / "unread_arithmetic_guard.py"), *args],
            capture_output=True, text=True)

    def test_clean_sample_exit_0(self):
        result = self.run_cli(str(HERE / "samples" / "clean.md"))
        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertTrue(json.loads(result.stdout)["ok"])

    def test_planted_sample_exit_1(self):
        result = self.run_cli(str(HERE / "samples" / "planted.md"))
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertFalse(json.loads(result.stdout)["ok"])

    def test_missing_file_exit_2_no_traceback(self):
        result = self.run_cli(str(HERE / "samples" / "nope.md"))
        self.assertEqual(result.returncode, 2)
        self.assertNotIn("Traceback", result.stderr)

    def test_no_args_exit_2(self):
        result = self.run_cli()
        self.assertEqual(result.returncode, 2)
        self.assertNotIn("Traceback", result.stderr)

    def test_empty_file_exit_2(self):
        with tempfile.NamedTemporaryFile(
                "w", suffix=".md", delete=False) as handle:
            handle.write("  \n")
            name = handle.name
        result = self.run_cli(name)
        self.assertEqual(result.returncode, 2)

    def test_invalid_utf8_exit_2(self):
        with tempfile.NamedTemporaryFile(
                "wb", suffix=".md", delete=False) as handle:
            handle.write(b"\xff\xfe unread 0 after")
            name = handle.name
        result = self.run_cli(name)
        self.assertEqual(result.returncode, 2)
        self.assertNotIn("Traceback", result.stderr)


if __name__ == "__main__":
    unittest.main()
