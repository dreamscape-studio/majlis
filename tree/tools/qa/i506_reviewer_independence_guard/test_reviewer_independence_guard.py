#!/usr/bin/env python3
"""Tests for the I-506 reviewer-independence guard (stdlib only)."""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from reviewer_independence_guard import check_file, check_text

HERE = Path(__file__).resolve().parent


class CheckText(unittest.TestCase):
    def test_clean_arabic(self):
        self.assertEqual(
            check_text("المنفذ: Muse 15؛ المراجع: Muse 19."), [])

    def test_clean_english(self):
        self.assertEqual(
            check_text("Implementer: Muse 15. Reviewer: Muse 19."), [])

    def test_clean_by_phrases(self):
        self.assertEqual(
            check_text("Implemented by Muse 15; reviewed by Muse 19."),
            [])

    def test_clean_recheck_phrase(self):
        self.assertEqual(
            check_text("المنفذ Muse 15، وإعادة فحص Muse 19 كغير منفذ."),
            [])

    def test_clean_non_implementer_descriptor(self):
        self.assertEqual(
            check_text("المنفذ: Muse 15. المراجع غير المنفذ: Muse 19."),
            [])
        self.assertEqual(
            check_text("Implementer: Muse 15. "
                       "Reviewer (non-implementer): Muse 19."), [])

    def test_clean_generic_names(self):
        self.assertEqual(
            check_text("implementer: Alice Smith, reviewer: Bob Jones."),
            [])
        self.assertEqual(
            check_text("المنفذ: أحمد سامي؛ المراجع: سارة علي."), [])

    def test_clean_arabic_indic_digits(self):
        self.assertEqual(
            check_text("المنفذ: Muse ١٥؛ المراجع: Muse ١٩."), [])

    def test_same_person_fails(self):
        self.assertEqual(
            check_text("المنفذ: Muse 15؛ المراجع: Muse 15."),
            ["SAME_IMPLEMENTER_REVIEWER"])
        self.assertEqual(
            check_text("Implementer: Alice Smith. "
                       "Reviewer: Alice Smith."),
            ["SAME_IMPLEMENTER_REVIEWER"])

    def test_leading_zero_same_person_fails(self):
        # R1 (Muse 19 review): the same person in an alternate
        # number form must not pass clean.
        for reviewer in ("Muse 015", "Muse 0015", "Muse ٠١٥",
                         "Muse ۰۱۵"):
            self.assertEqual(
                check_text("Implementer: Muse 15. "
                           f"Reviewer: {reviewer}."),
                ["SAME_IMPLEMENTER_REVIEWER"], reviewer)
        self.assertEqual(
            check_text("المنفذ: Muse ٠١٥؛ المراجع: Muse 15."),
            ["SAME_IMPLEMENTER_REVIEWER"])

    def test_leading_zero_different_person_clean(self):
        self.assertEqual(
            check_text("Implementer: Muse 15. Reviewer: Muse 019."),
            [])
        self.assertEqual(
            check_text("Implementer: Muse 015. Reviewer: Muse 19."),
            [])
        self.assertEqual(
            check_text("المنفذ: Muse 15؛ المراجع: Muse ٠١٩."), [])
        self.assertEqual(
            check_text("المنفذ: Muse 15؛ المراجع: Muse ۰۱۹."), [])

    def test_leading_zero_repeated_declaration_not_conflicting(self):
        self.assertEqual(
            check_text("Implementer: Muse 15; implementer: Muse 015; "
                       "reviewer: Muse 019."), [])

    def test_bare_family_matches_numbered(self):
        self.assertEqual(
            check_text("المنفذ: Muse؛ المراجع: Muse 15."),
            ["SAME_IMPLEMENTER_REVIEWER"])

    def test_missing_both(self):
        self.assertEqual(
            check_text("تسليم بلا إعلان أدوار."),
            ["MISSING_IMPLEMENTER", "MISSING_REVIEWER"])

    def test_missing_reviewer_only(self):
        self.assertEqual(
            check_text("المنفذ: Muse 15."),
            ["MISSING_REVIEWER"])

    def test_missing_implementer_only(self):
        self.assertEqual(
            check_text("المراجع: Muse 19."),
            ["MISSING_IMPLEMENTER"])

    def test_placeholder_declares_nobody(self):
        self.assertEqual(
            check_text("المنفذ: —؛ المراجع: TBD."),
            ["MISSING_IMPLEMENTER", "MISSING_REVIEWER"])
        self.assertEqual(
            check_text("المنفذ: غير محدد؛ المراجع: Muse 19."),
            ["MISSING_IMPLEMENTER"])

    def test_negated_declaration_not_counted(self):
        self.assertEqual(
            check_text("المنفذ ليس Muse 15؛ المراجع: Muse 19."),
            ["MISSING_IMPLEMENTER"])
        self.assertEqual(
            check_text("Implementer is not Muse 15. "
                       "Reviewer: Muse 19."),
            ["MISSING_IMPLEMENTER"])
        self.assertEqual(
            check_text("المنفذ: Muse 15؛ بلا مراجع."),
            ["MISSING_REVIEWER"])
        self.assertEqual(
            check_text("Implementer: Muse 15. No reviewer."),
            ["MISSING_REVIEWER"])

    def test_negated_plus_real_declaration(self):
        self.assertEqual(
            check_text("المنفذ ليس Muse 19؛ المنفذ: Muse 15؛ "
                       "المراجع: Muse 19."), [])

    def test_label_as_subject_declares_nobody(self):
        self.assertEqual(
            check_text("المنفذ والمراجع نفسه يفشل مغلقًا."),
            ["MISSING_IMPLEMENTER", "MISSING_REVIEWER"])
        self.assertEqual(
            check_text("The implementer and reviewer must differ."),
            ["MISSING_IMPLEMENTER", "MISSING_REVIEWER"])

    def test_conflicting_declarations_fail(self):
        self.assertEqual(
            check_text("المنفذ: Muse 15؛ المنفذ: Muse 13؛ "
                       "المراجع: Muse 19."),
            ["CONFLICTING_IMPLEMENTER"])
        self.assertEqual(
            check_text("المنفذ: Muse 15؛ المراجع: Muse 19؛ "
                       "المراجع: Muse 20."),
            ["CONFLICTING_REVIEWER"])

    def test_code_token_after_colon_is_not_a_name(self):
        self.assertEqual(
            check_text("بلا إعلان، المنفذ: `MISSING_IMPLEMENTER`، "
                       "والمراجعة:\nوبلا اسم معلن."),
            ["MISSING_IMPLEMENTER", "MISSING_REVIEWER"])

    def test_agent_name_wrapped_to_next_line(self):
        self.assertEqual(
            check_text("المنفذ:\nMuse 15؛ المراجع:\nClaude 11."), [])

    def test_repeated_same_declaration_clean(self):
        self.assertEqual(
            check_text("المنفذ: Muse 15؛ المراجع: Muse 19. "
                       "إعادة فحص Muse 19 بعد التسليم."), [])


class CheckFileAndCli(unittest.TestCase):
    def test_samples(self):
        self.assertEqual(check_file(HERE / "samples" / "clean.md"),
                         (0, []))
        self.assertEqual(check_file(HERE / "samples" / "planted.md"),
                         (1, ["SAME_IMPLEMENTER_REVIEWER"]))

    def test_absent_and_empty_and_bad_utf8(self):
        self.assertEqual(check_file(HERE / "nope.md"),
                         (2, ["UNREADABLE_INPUT"]))
        with tempfile.TemporaryDirectory() as tmp:
            empty = Path(tmp) / "empty.md"
            empty.write_bytes(b"  \n")
            self.assertEqual(check_file(empty), (2, ["UNREADABLE_INPUT"]))
            bad = Path(tmp) / "bad.md"
            bad.write_bytes(b"\xff\xfe")
            self.assertEqual(check_file(bad), (2, ["UNREADABLE_INPUT"]))

    def test_cli_exit_codes_no_traceback(self):
        guard = str(HERE / "reviewer_independence_guard.py")
        for args, expected in (
                ([str(HERE / "samples" / "clean.md")], 0),
                ([str(HERE / "samples" / "planted.md")], 1),
                ([str(HERE / "nope.md")], 2),
                ([], 2)):
            run = subprocess.run([sys.executable, guard, *args],
                                 capture_output=True, text=True)
            self.assertEqual(run.returncode, expected, run.stdout)
            self.assertNotIn("Traceback", run.stderr)


if __name__ == "__main__":
    unittest.main()
