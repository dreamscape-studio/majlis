#!/usr/bin/env python3
"""Tests for I-512 tldr_length_guard. Run: python3 -m unittest test_tldr_length_guard"""

import json
import os
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tldr_length_guard as guard

HERE = os.path.dirname(os.path.abspath(__file__))


def codes(text):
    return [f["code"] for f in guard.check_text(text)]


class TestBoundaries(unittest.TestCase):
    def test_short_message_passes(self):
        self.assertEqual(codes("رسالة قصيرة بلا ملخص."), [])

    def test_exactly_800_passes_without_tldr(self):
        self.assertEqual(codes("a" * 800), [])

    def test_801_without_tldr_rejected_with_length(self):
        findings = guard.check_text("a" * 801)
        self.assertEqual([f["code"] for f in findings],
                         [guard.CODE_TOO_LONG_WITHOUT_TLDR])
        self.assertEqual(findings[0]["message_length"], 801)
        self.assertEqual(findings[0]["message_limit"], 800)

    def test_long_with_sound_tldr_passes(self):
        text = "TL;DR: ملخص سليم قصير.\n\n" + "a" * 900
        self.assertEqual(codes(text), [])

    def test_tldr_exactly_200_passes(self):
        text = "TL;DR: " + "b" * 200 + "\n\n" + "a" * 900
        self.assertEqual(codes(text), [])

    def test_tldr_201_rejected_with_length(self):
        text = "TL;DR: " + "b" * 201 + "\n\n" + "a" * 900
        findings = guard.check_text(text)
        self.assertIn(guard.CODE_TLDR_TOO_LONG, [f["code"] for f in findings])
        too_long = [f for f in findings if f["code"] == guard.CODE_TLDR_TOO_LONG][0]
        self.assertEqual(too_long["tldr_length"], 201)
        self.assertEqual(too_long["tldr_limit"], 200)

    def test_tldr_too_long_rejected_even_when_message_short(self):
        # 201-char TL;DR alone is under 800 but still violates its cap.
        self.assertEqual(codes("TL;DR: " + "b" * 201),
                         [guard.CODE_TLDR_TOO_LONG])

    def test_empty_tldr_does_not_satisfy_long_message(self):
        found = codes("TL;DR:\n\n" + "a" * 900)
        self.assertIn(guard.CODE_TLDR_EMPTY, found)
        self.assertIn(guard.CODE_TOO_LONG_WITHOUT_TLDR, found)

    def test_placeholder_tldr_does_not_satisfy(self):
        for placeholder in ("TBD", "unknown", "غير معروف", "..."):
            found = codes(f"TL;DR: {placeholder}\n\n" + "a" * 900)
            self.assertIn(guard.CODE_TLDR_EMPTY, found, placeholder)
            self.assertIn(guard.CODE_TOO_LONG_WITHOUT_TLDR, found, placeholder)


class TestHiddenText(unittest.TestCase):
    def test_fenced_tldr_does_not_count(self):
        text = "```\nTL;DR: مخفي\n```\n\n" + "a" * 900
        self.assertEqual(codes(text), [guard.CODE_TOO_LONG_WITHOUT_TLDR])

    def test_fenced_bulk_does_not_make_message_long(self):
        text = "قصير.\n\n```\n" + "a" * 2000 + "\n```"
        self.assertEqual(codes(text), [])

    def test_unclosed_fence_hides_to_eof(self):
        text = "قصير.\n\n```\n" + "a" * 2000
        self.assertEqual(codes(text), [])

    def test_quoted_tldr_does_not_count(self):
        text = "> TL;DR: مقتبس\n\n" + "a" * 900
        self.assertEqual(codes(text), [guard.CODE_TOO_LONG_WITHOUT_TLDR])

    def test_quoted_bulk_does_not_count(self):
        text = "قصير.\n\n> " + "a" * 2000
        self.assertEqual(codes(text), [])

    def test_inline_code_tldr_does_not_count(self):
        text = "`TL;DR: مضمّن`\n\n" + "a" * 900
        self.assertEqual(codes(text), [guard.CODE_TOO_LONG_WITHOUT_TLDR])

    def test_inline_code_bulk_does_not_count(self):
        text = "قصير `" + "a" * 2000 + "`"
        self.assertEqual(codes(text), [])

    def test_html_comment_tldr_does_not_count(self):
        text = "<!-- TL;DR: تعليق -->\n\n" + "a" * 900
        self.assertEqual(codes(text), [guard.CODE_TOO_LONG_WITHOUT_TLDR])

    def test_unclosed_html_comment_hides_to_eof(self):
        text = "قصير.\n<!-- " + "a" * 2000
        self.assertEqual(codes(text), [])


class TestTldrForms(unittest.TestCase):
    def test_bold_and_bullet_labels(self):
        for label in ("**TL;DR:** سليم", "- TL;DR: سليم", "TLDR: سليم",
                      "tl;dr: سليم", "الملخص: سليم", "الملخص التنفيذي: سليم"):
            self.assertEqual(codes(label + "\n\n" + "a" * 900), [], label)

    def test_midline_mention_is_not_a_tldr(self):
        text = "نحتاج TL;DR: هنا في المنتصف\n\n" + "a" * 900
        self.assertEqual(codes(text), [guard.CODE_TOO_LONG_WITHOUT_TLDR])

    def test_prose_about_tldr_is_not_a_tldr(self):
        text = "TL;DR is required for long messages\n\n" + "a" * 900
        self.assertEqual(codes(text), [guard.CODE_TOO_LONG_WITHOUT_TLDR])

    def test_wrapped_tldr_paragraph_counts_in_full(self):
        text = "TL;DR: " + "b" * 150 + "\n" + "c" * 100 + "\n\n" + "a" * 900
        found = guard.check_text(text)
        self.assertIn(guard.CODE_TLDR_TOO_LONG, [f["code"] for f in found])

    def test_bullet_body_after_tldr_is_not_tldr(self):
        text = "TL;DR: سليم\n- " + "a" * 900
        self.assertEqual(codes(text), [])

    def test_second_sound_tldr_satisfies_but_empty_still_flagged(self):
        text = "TL;DR:\n\nTL;DR: سليم\n\n" + "a" * 900
        self.assertEqual(codes(text), [guard.CODE_TLDR_EMPTY])


class TestReviewR1R2R3(unittest.TestCase):
    def test_r1_punctuated_or_formatted_placeholder_does_not_satisfy(self):
        for ph in ("TBD.", "unknown.", "غير معروف.", "**TBD**", "(TBD)",
                   "TBD؟", "TBD؛", "غير معروف؟", "غير معروف؛",
                   "غير معروف،", "~~TBD~~", "~TBD~"):
            label = "الملخص" if "غير" in ph else "TL;DR"
            found = codes(f"{label}: {ph}\n\n" + "a" * 900)
            self.assertIn(guard.CODE_TLDR_EMPTY, found, ph)
            self.assertIn(guard.CODE_TOO_LONG_WITHOUT_TLDR, found, ph)

    def test_r2_glued_mention_starts_body(self):
        text = "TL;DR: " + "b" * 50 + "\n@Leader " + "a" * 900
        self.assertEqual(codes(text), [])

    def test_r2_glued_heading_starts_body(self):
        text = "TL;DR: " + "b" * 50 + "\n#Heading " + "a" * 900
        self.assertEqual(codes(text), [])

    def test_r3_unclosed_inline_code_hides_nothing(self):
        text = "short ` " + "a" * 900
        self.assertEqual(codes(text), [guard.CODE_TOO_LONG_WITHOUT_TLDR])

    def test_r3_indented_tldr_is_not_a_tldr(self):
        for indent in ("    ", "        ", "\t"):
            text = indent + "TL;DR: سليم\n\n" + "a" * 900
            self.assertEqual(codes(text),
                             [guard.CODE_TOO_LONG_WITHOUT_TLDR], repr(indent))


class TestCli(unittest.TestCase):
    def run_cli(self, *args):
        return subprocess.run(
            [sys.executable, os.path.join(HERE, "tldr_length_guard.py"), *args],
            capture_output=True, text=True)

    def test_clean_example_exit_0(self):
        proc = self.run_cli(os.path.join(HERE, "clean.txt"))
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertEqual(json.loads(proc.stdout), [])

    def test_planted_example_exit_1_with_lengths(self):
        proc = self.run_cli(os.path.join(HERE, "planted.txt"))
        self.assertEqual(proc.returncode, 1, proc.stdout + proc.stderr)
        findings = json.loads(proc.stdout)
        found = [f["code"] for f in findings]
        self.assertIn(guard.CODE_TLDR_TOO_LONG, found)
        for f in findings:
            self.assertIn("message_length", f)

    def test_absent_and_no_input_exit_2(self):
        proc = self.run_cli(os.path.join(HERE, "absent.txt"))
        self.assertEqual(proc.returncode, 2)
        self.assertEqual(json.loads(proc.stdout)[0]["code"], "INPUT_UNREADABLE")
        self.assertNotIn("Traceback", proc.stderr)
        proc = self.run_cli()
        self.assertEqual(proc.returncode, 2)

    def test_invalid_utf8_exit_2(self):
        with tempfile.NamedTemporaryFile(delete=False, suffix=".txt") as fh:
            fh.write(b"\xff\xfe invalid")
            path = fh.name
        try:
            proc = self.run_cli(path)
            self.assertEqual(proc.returncode, 2)
            self.assertNotIn("Traceback", proc.stderr)
        finally:
            os.unlink(path)


if __name__ == "__main__":
    unittest.main()
