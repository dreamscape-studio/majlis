#!/usr/bin/env python3
import os
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
GUARD = os.path.join(HERE, "reviewer_executor_guard.py")
sys.path.insert(0, HERE)
from reviewer_executor_guard import check  # noqa: E402


def codes(text):
    return [code for code, _detail in check(text)]


CLEAN = "Delivery I-502. Executor: Muse 19; Reviewer: Muse 18.\n"
CLEAN_ARABIC = "تسليم I-502. المنفذ: Muse 19؛ المراجع: Muse 18.\n"


class CheckTests(unittest.TestCase):
    def test_clean_labelled(self):
        self.assertEqual(codes(CLEAN), [])

    def test_clean_arabic(self):
        self.assertEqual(codes(CLEAN_ARABIC), [])

    def test_clean_by_phrases(self):
        self.assertEqual(
            codes("implemented by Muse 19, reviewed by Muse 18"), [])

    def test_clean_reverse_parenthetical(self):
        self.assertEqual(
            codes("Muse 19 (executor); Muse 18 (reviewer)"), [])

    def test_clean_non_executor_reviewer_label(self):
        self.assertEqual(
            codes("Executor: Muse 19; non-executor reviewer: Muse 18"),
            [])

    def test_clean_arabic_non_executor_reviewer(self):
        self.assertEqual(
            codes("المنفذ: Muse 19؛ المراجع غير المنفذ: Muse 18"), [])

    def test_clean_generic_names(self):
        self.assertEqual(
            codes("Executor: Ada Lovelace; Reviewer: Grace Hopper"), [])

    def test_same_person_fails(self):
        self.assertEqual(
            codes("Executor: Muse 19; Reviewer: Muse 19"),
            ["SAME_PERSON_REVIEWER_EXECUTOR"])

    def test_same_person_spacing_and_case_fails(self):
        self.assertIn(
            "SAME_PERSON_REVIEWER_EXECUTOR",
            codes("executor: Muse19; reviewer: MUSE 19"))

    def test_same_person_arabic_labels_fails(self):
        self.assertEqual(
            codes("المنفذ: Muse 19؛ المراجع: Muse 19"),
            ["SAME_PERSON_REVIEWER_EXECUTOR"])

    def test_missing_reviewer_fails(self):
        self.assertEqual(codes("Executor: Muse 19."),
                         ["MISSING_REVIEWER"])

    def test_missing_executor_fails(self):
        self.assertEqual(codes("Reviewer: Muse 18."),
                         ["MISSING_EXECUTOR"])

    def test_missing_both_fails(self):
        self.assertEqual(codes("Delivery ready, trust me."),
                         ["MISSING_EXECUTOR", "MISSING_REVIEWER"])

    def test_placeholder_reviewer_names_nobody(self):
        self.assertEqual(codes("Executor: Muse 19; Reviewer: TBD"),
                         ["MISSING_REVIEWER"])

    def test_placeholder_executor_names_nobody(self):
        self.assertEqual(codes("Executor: ?; Reviewer: Muse 18"),
                         ["MISSING_EXECUTOR"])

    def test_arabic_placeholder_names_nobody(self):
        self.assertEqual(codes("المنفذ: Muse 19؛ المراجع: غير محدد"),
                         ["MISSING_REVIEWER"])

    def test_second_declaration_same_person_fails(self):
        text = CLEAN + "Executor: Muse 18; Reviewer: Muse 17\n"
        self.assertIn("SAME_PERSON_REVIEWER_EXECUTOR", codes(text))

    def test_task_number_is_not_a_name(self):
        self.assertEqual(
            codes("تنفيذ I-502 ثم مراجعة I-493"),
            ["MISSING_EXECUTOR", "MISSING_REVIEWER"])

    def test_path_and_code_names_are_not_declarations(self):
        text = ("Path tree/tools/qa/i502_reviewer_executor_guard/ only. "
                + CLEAN)
        self.assertEqual(codes(text), [])

    # R1 (Muse 18 review): digit-script / leading-zero identity and
    # negated declarations must not slip past the guard.
    def test_same_person_eastern_arabic_digits_fails(self):
        self.assertEqual(
            codes("Executor: Muse 19; Reviewer: Muse ١٩"),
            ["SAME_PERSON_REVIEWER_EXECUTOR"])

    def test_same_person_leading_zeros_fails(self):
        self.assertEqual(
            codes("Executor: Muse 19; Reviewer: Muse 019"),
            ["SAME_PERSON_REVIEWER_EXECUTOR"])

    def test_same_person_extended_arabic_digits_fails(self):
        self.assertEqual(
            codes("Executor: Muse ۰۱۹; Reviewer: Muse 19"),
            ["SAME_PERSON_REVIEWER_EXECUTOR"])

    def test_different_eastern_arabic_digits_clean(self):
        self.assertEqual(
            codes("Executor: Muse 19; Reviewer: Muse ١٨"), [])

    def test_negated_executor_names_nobody(self):
        self.assertEqual(
            codes("Not executor: Muse 19; Reviewer: Muse 18"),
            ["MISSING_EXECUTOR"])

    def test_negated_reviewer_names_nobody(self):
        self.assertEqual(
            codes("Executor: Muse 19; not the reviewer: Muse 18"),
            ["MISSING_REVIEWER"])

    def test_negated_arabic_executor_names_nobody(self):
        self.assertEqual(
            codes("ليس المنفذ: Muse 19؛ المراجع: Muse 18"),
            ["MISSING_EXECUTOR"])

    def test_negation_in_earlier_clause_keeps_declaration(self):
        self.assertEqual(
            codes("Not reviewed yet; Executor: Muse 19; "
                  "Reviewer: Muse 18"), [])

    def test_prose_review_mention_is_not_declaration(self):
        self.assertEqual(
            codes("Executor: Muse 19. Awaiting review at gate I-00."),
            ["MISSING_REVIEWER"])


class CliTests(unittest.TestCase):
    def run_guard(self, *args):
        return subprocess.run([sys.executable, GUARD, *args],
                              capture_output=True, text=True)

    def tmp(self, data, mode="w"):
        fd, path = tempfile.mkstemp()
        with os.fdopen(fd, mode) as fh:
            fh.write(data)
        self.addCleanup(os.unlink, path)
        return path

    def test_cli_clean_exit0(self):
        r = self.run_guard(self.tmp(CLEAN))
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_cli_planted_exit1(self):
        r = self.run_guard(
            self.tmp("Executor: Muse 19; Reviewer: Muse 19\n"))
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("SAME_PERSON_REVIEWER_EXECUTOR", r.stdout)
        self.assertNotIn("Traceback", r.stdout + r.stderr)

    def test_cli_samples(self):
        clean = self.run_guard(os.path.join(HERE, "samples", "clean.txt"))
        planted = self.run_guard(
            os.path.join(HERE, "samples", "planted.txt"))
        self.assertEqual(clean.returncode, 0, clean.stdout + clean.stderr)
        self.assertEqual(planted.returncode, 1,
                         planted.stdout + planted.stderr)

    def test_cli_missing_exit2(self):
        r = self.run_guard(os.path.join(HERE, "no-such-file.txt"))
        self.assertEqual(r.returncode, 2)
        self.assertNotIn("Traceback", r.stdout + r.stderr)

    def test_cli_empty_exit2(self):
        self.assertEqual(self.run_guard(self.tmp("")).returncode, 2)

    def test_cli_non_utf8_exit2(self):
        r = self.run_guard(self.tmp(b"\xff\xfeExecutor", "wb"))
        self.assertEqual(r.returncode, 2)
        self.assertNotIn("Traceback", r.stdout + r.stderr)

    def test_cli_no_arg_exit2(self):
        self.assertEqual(self.run_guard().returncode, 2)


if __name__ == "__main__":
    unittest.main(verbosity=2)
