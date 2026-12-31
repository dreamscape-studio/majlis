#!/usr/bin/env python3
"""Tests for the I-529 reviewer-named guard."""

import os
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import reviewer_named_guard as guard

HERE = os.path.dirname(os.path.abspath(__file__))


def codes(text):
    return [f["code"] for f in guard.check(text)]


class CleanForms(unittest.TestCase):
    def test_arabic_fields(self):
        text = "المنفذ: Muse 11\nالمراجع غير المنفذ: Muse 15\n"
        self.assertEqual(codes(text), [])

    def test_english_fields(self):
        text = "executor: Muse 11\nreviewer: Muse 15\n"
        self.assertEqual(codes(text), [])

    def test_delivery_title_and_review_phrase(self):
        text = "# I-529 — تسليم Muse 11\nلمراجعة Muse 15 كغير منفذ.\n"
        self.assertEqual(codes(text), [])

    def test_rereview_phrase(self):
        text = "تسليم Muse 11، إعادة مراجعة Muse 15.\n"
        self.assertEqual(codes(text), [])

    def test_review_for_non_executor_phrase(self):
        text = "المنفذ: Muse 11\nالمراجعة لغير المنفذ Muse 15.\n"
        self.assertEqual(codes(text), [])

    def test_leader_as_reviewer(self):
        text = "المنفذ: Muse 11\nالمراجع غير المنفذ: Leader\n"
        self.assertEqual(codes(text), [])

    def test_plain_name_reviewer_field(self):
        text = "executor: Muse 11\nreviewer: Sara\n"
        self.assertEqual(codes(text), [])

    def test_negated_self_closure_passes(self):
        text = ("المنفذ: Muse 11\nالمراجع غير المنفذ: Muse 15\n"
                "بلا إغلاق ذاتي وبلا مراجعة ذاتية، لا أراجع عملي.\n")
        self.assertEqual(codes(text), [])


class PlantedForms(unittest.TestCase):
    def test_no_reviewer_at_all(self):
        self.assertIn(guard.CODE_REVIEWER_NOT_NAMED,
                      codes("المنفذ: Muse 11\nتم التسليم.\n"))

    def test_unnamed_non_executor(self):
        text = "المنفذ: Muse 11\nالمراجعة لغير المنفذ الذي يسميه Leader.\n"
        self.assertIn(guard.CODE_REVIEWER_NOT_NAMED, codes(text))

    def test_reviewer_placeholder(self):
        text = "المنفذ: Muse 11\nالمراجع غير المنفذ: TBD\n"
        self.assertIn(guard.CODE_REVIEWER_NOT_NAMED, codes(text))

    def test_reviewer_to_be_named_by_leader(self):
        text = "المنفذ: Muse 11\nالمراجع: يسميه Leader لاحقًا\n"
        self.assertIn(guard.CODE_REVIEWER_NOT_NAMED, codes(text))

    def test_bare_mention_is_not_naming(self):
        text = "المنفذ: Muse 11\n@Muse 15 انظر التسليم.\n"
        self.assertIn(guard.CODE_REVIEWER_NOT_NAMED, codes(text))

    def test_reviewer_hidden_in_fence(self):
        text = ("المنفذ: Muse 11\n```\nالمراجع غير المنفذ: Muse 15\n```\n")
        self.assertIn(guard.CODE_REVIEWER_NOT_NAMED, codes(text))

    def test_reviewer_hidden_in_unclosed_fence(self):
        text = "المنفذ: Muse 11\n```\nالمراجع غير المنفذ: Muse 15\n"
        self.assertIn(guard.CODE_REVIEWER_NOT_NAMED, codes(text))

    def test_reviewer_hidden_in_inline_code(self):
        text = "المنفذ: Muse 11\n`المراجع غير المنفذ: Muse 15`\n"
        self.assertIn(guard.CODE_REVIEWER_NOT_NAMED, codes(text))

    def test_reviewer_hidden_in_quote(self):
        text = "المنفذ: Muse 11\n> المراجع غير المنفذ: Muse 15\n"
        self.assertIn(guard.CODE_REVIEWER_NOT_NAMED, codes(text))

    def test_reviewer_hidden_in_html_comment(self):
        text = ("المنفذ: Muse 11\n"
                "<!-- المراجع غير المنفذ: Muse 15 -->\n")
        self.assertIn(guard.CODE_REVIEWER_NOT_NAMED, codes(text))

    def test_no_executor_named(self):
        self.assertIn(guard.CODE_EXECUTOR_NOT_NAMED,
                      codes("المراجع غير المنفذ: Muse 15\n"))

    def test_reviewer_is_executor(self):
        text = "المنفذ: Muse 11\nالمراجع غير المنفذ: Muse 11\n"
        self.assertIn(guard.CODE_REVIEWER_IS_EXECUTOR, codes(text))

    def test_reviewer_is_executor_badge_spelling(self):
        text = "المنفذ: Muse11\nالمراجع غير المنفذ: G1/11\n"
        self.assertIn(guard.CODE_REVIEWER_IS_EXECUTOR, codes(text))

    def test_self_reviewer_beside_real_reviewer(self):
        text = ("المنفذ: Muse 11\nالمراجع غير المنفذ: Muse 15\n"
                "إعادة مراجعة Muse 11 أيضًا.\n")
        self.assertIn(guard.CODE_REVIEWER_IS_EXECUTOR, codes(text))

    def test_self_review_claim_arabic(self):
        text = ("المنفذ: Muse 11\nالمراجع غير المنفذ: Muse 15\n"
                "راجعت عملي وأغلقت المهمة بنفسي.\n")
        self.assertIn(guard.CODE_SELF_REVIEW, codes(text))

    def test_self_review_claim_english(self):
        text = ("executor: Muse 11\nreviewer: Muse 15\n"
                "I self-reviewed and closed my own task.\n")
        self.assertIn(guard.CODE_SELF_REVIEW, codes(text))

    def test_empty_report(self):
        found = codes("")
        self.assertIn(guard.CODE_REVIEWER_NOT_NAMED, found)
        self.assertIn(guard.CODE_EXECUTOR_NOT_NAMED, found)


    def test_two_reviewers_one_is_executor_fails_r1(self):
        # Muse 15 probe (seq 23573): "Muse 15 وMuse 11" passed.
        text = ("المنفذ: Muse 11\n"
                "المراجع غير المنفذ: Muse 15 وMuse 11\n")
        self.assertIn(guard.CODE_REVIEWER_IS_EXECUTOR, codes(text))

    def test_two_reviewers_phrase_one_is_executor_fails_r1(self):
        text = ("المنفذ: Muse 11\n"
                "التسليم لمراجعة Muse 15 وMuse 11 كغير منفذ.\n")
        self.assertIn(guard.CODE_REVIEWER_IS_EXECUTOR, codes(text))

    def test_unnamed_reviewer_free_phrase_fails_r1(self):
        # Muse 15 probe: "سيتم تحديده فيما بعد" named nobody.
        text = ("المنفذ: Muse 11\n"
                "المراجع غير المنفذ: سيتم تحديده فيما بعد\n")
        self.assertIn(guard.CODE_REVIEWER_NOT_NAMED, codes(text))

    def test_arabic_negation_lan_passes_r1(self):
        # Muse 15 probe: "لن أراجع عملي بنفسي وبلا إغلاق ذاتي"
        # wrongly failed as SELF_REVIEW_CLAIM.
        text = ("المنفذ: Muse 11\nالمراجع غير المنفذ: Muse 15\n"
                "لن أراجع عملي بنفسي وبلا إغلاق ذاتي.\n")
        self.assertEqual(codes(text), [])


class CliContract(unittest.TestCase):
    def run_guard(self, *args):
        return subprocess.run(
            [sys.executable,
             os.path.join(HERE, "reviewer_named_guard.py"), *args],
            capture_output=True, text=True)

    def test_clean_sample_exit_0(self):
        result = self.run_guard(os.path.join(HERE, "samples",
                                             "clean.md"))
        self.assertEqual(result.returncode, 0, result.stdout)

    def test_planted_sample_exit_1(self):
        result = self.run_guard(os.path.join(HERE, "samples",
                                             "planted.md"))
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertIn(guard.CODE_REVIEWER_IS_EXECUTOR, result.stdout)

    def test_absent_input_exit_2(self):
        result = self.run_guard(os.path.join(HERE, "absent.md"))
        self.assertEqual(result.returncode, 2, result.stdout)
        self.assertIn(guard.CODE_INPUT_UNREADABLE, result.stdout)

    def test_no_argument_exit_2(self):
        result = self.run_guard()
        self.assertEqual(result.returncode, 2, result.stdout)

    def test_directory_exit_2(self):
        result = self.run_guard(HERE)
        self.assertEqual(result.returncode, 2, result.stdout)

    def test_invalid_utf8_exit_2(self):
        with tempfile.NamedTemporaryFile(delete=False) as handle:
            handle.write(b"\xff\xfe\x00bad")
            path = handle.name
        try:
            result = self.run_guard(path)
        finally:
            os.unlink(path)
        self.assertEqual(result.returncode, 2, result.stdout)
        self.assertNotIn("Traceback", result.stderr)


if __name__ == "__main__":
    unittest.main()
