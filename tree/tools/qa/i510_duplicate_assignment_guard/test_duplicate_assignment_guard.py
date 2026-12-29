import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from duplicate_assignment_guard import check, assignments

CLEAN = "I-510 لك يا Muse 13 في staging/muse13/ فقط. المراجع Muse 16.\n"
PLANTED = CLEAN + "I-510 لك يا Muse 16 أيضًا.\n"


class CheckTests(unittest.TestCase):
    def test_clean_single_owner(self):
        self.assertEqual(check([CLEAN]), [])

    def test_duplicate_two_owners(self):
        codes = check([PLANTED])
        self.assertEqual(len(codes), 1)
        self.assertIn("DUPLICATE_ASSIGNMENT I-510", codes[0])
        self.assertIn("Muse 13", codes[0])
        self.assertIn("Muse 16", codes[0])

    def test_same_owner_rementioned(self):
        self.assertEqual(check([CLEAN + "تذكير: I-510 لـ Muse 13.\n"]), [])

    def test_different_tasks_different_owners(self):
        text = "I-510 لك يا Muse 13. I-511 لك يا Muse 15.\n"
        self.assertEqual(check([text]), [])

    def test_negated_historical_arabic(self):
        text = CLEAN + "ليس I-510 لـ Muse 16؛ كان تاريخيًا ولم يعد.\n"
        self.assertEqual(check([text]), [])

    def test_negated_historical_english(self):
        text = ("I-510 assigned to Muse 13. "
                "I-510 is not assigned to Muse 16.\n")
        self.assertEqual(check([text]), [])

    def test_negated_no_longer(self):
        text = CLEAN + "I-510 كان لـ Muse 16 سابقًا ولم يعد كذلك.\n"
        self.assertEqual(check([text]), [])

    def test_negated_then_real_other_owner(self):
        text = "ليس I-510 لـ Muse 16 بل I-510 لـ Muse 13.\n"
        self.assertEqual(check([text]), [])

    def test_hidden_in_fence(self):
        self.assertEqual(check([CLEAN + "```\nI-510 لـ Muse 16\n```\n"]), [])

    def test_hidden_in_unclosed_fence(self):
        self.assertEqual(check([CLEAN + "```\nI-510 لـ Muse 16\n"]), [])

    def test_hidden_in_blockquote(self):
        self.assertEqual(check([CLEAN + "> I-510 لـ Muse 16\n"]), [])

    def test_hidden_in_inline_code(self):
        self.assertEqual(check([CLEAN + "`I-510 لـ Muse 16`\n"]), [])

    def test_hidden_in_html_comment(self):
        self.assertEqual(
            check([CLEAN + "<!-- I-510 لـ Muse 16 -->\n"]), [])

    def test_reviewer_is_not_owner(self):
        text = "I-511 لك يا Muse 15، ومراجعة I-511 لـ Muse 13 بعدها.\n"
        self.assertEqual(check([text]), [])

    def test_review_assignment_not_owner(self):
        text = CLEAN + "@Muse 16 راجع I-510 كغير منفذ.\n"
        self.assertEqual(check([text]), [])

    def test_acceptance_is_not_owner(self):
        text = CLEAN + "I-510 عند Leader لقبول Leader وبوابة I-00.\n"
        self.assertEqual(check([text]), [])

    def test_start_verb_assignment(self):
        text = "@Muse 11 ابدأ I-514 فورًا. I-514 لك يا Muse 15.\n"
        self.assertIn("DUPLICATE_ASSIGNMENT I-514", check([text])[0])

    def test_english_assign(self):
        text = "Assign Muse 13 to I-510. I-510 assigned to Muse 16.\n"
        self.assertIn("DUPLICATE_ASSIGNMENT I-510", check([text])[0])

    def test_assignment_list_line(self):
        text = "- Muse 13: I-510\n- Muse 16: I-510\n"
        self.assertIn("DUPLICATE_ASSIGNMENT I-510", check([text])[0])

    def test_arabic_indic_digits(self):
        text = "I-٥١٠ لك يا Muse 13. I-510 لك يا Muse 16.\n"
        self.assertIn("DUPLICATE_ASSIGNMENT I-510", check([text])[0])

    def test_unrelated_bila_after_assignment(self):
        text = ("I-510 لك يا Muse 13 بلا إغلاق ذاتي. "
                 "I-510 لك يا Muse 16.\n")
        self.assertIn("DUPLICATE_ASSIGNMENT I-510", check([text])[0])

    def test_no_assignments_fails_closed(self):
        self.assertEqual(check(["Weekly notes, nothing assigned.\n"]),
                         ["NO_ASSIGNMENTS"])

    def test_mention_without_assignment(self):
        self.assertEqual(check(["تسليم I-510 مسجل عند Muse 13.\n"]),
                         ["NO_ASSIGNMENTS"])

    def test_across_files_one_message(self):
        self.assertIn("DUPLICATE_ASSIGNMENT I-510",
                      check([CLEAN, "I-510 لـ Muse 16.\n"])[0])

    def test_assignments_map(self):
        self.assertEqual(assignments(PLANTED),
                         {"510": {"Muse 13", "Muse 16"}})

    # R1-R3 from Muse 16 review seq 23149.
    def test_r1_coordinated_and_owner(self):
        text = "Assign I-510 to Muse 13 and Muse 14.\n"
        self.assertIn("DUPLICATE_ASSIGNMENT I-510", check([text])[0])

    def test_r1_coordinated_comma_owner(self):
        for text in ("Assign I-510 to Muse 13, Muse 14.\n",
                     "Assign I-510 to Muse 13, and Muse 14.\n",
                     "I-510 assigned to Muse 13 و Muse 14.\n",
                     "Assign Muse 13 and Muse 14 to I-510.\n"):
            self.assertIn("DUPLICATE_ASSIGNMENT I-510",
                          check([text])[0], text)

    def test_r1_coordinated_same_owner_passes(self):
        text = "Assign I-510 to Muse 13 and Muse 13.\n"
        self.assertEqual(check([text]), [])

    def test_r2_strong_negation_third_owner_does_not_hide(self):
        text = ("I-510 is not assigned to Muse 15 and I-510 is "
                 "assigned to Muse 13 and Muse 14.\n")
        codes = check([text])
        self.assertIn("DUPLICATE_ASSIGNMENT I-510", codes[0])
        self.assertNotIn("Muse 15", codes[0])

    def test_r2_review_prefix_does_not_hide(self):
        for text in ("Review: Muse 16, I-510 assigned to Muse 13 "
                     "and Muse 14.\n",
                     "Review: Muse 16 I-510 assigned to Muse 13. "
                     "I-510 assigned to Muse 14.\n"):
            self.assertIn("DUPLICATE_ASSIGNMENT I-510",
                          check([text])[0], text)

    def test_r3_leading_zero_task_number(self):
        text = ("I-0510 assigned to Muse 13. "
                 "I-510 assigned to Muse 14.\n")
        self.assertIn("DUPLICATE_ASSIGNMENT I-510", check([text])[0])
        self.assertEqual(assignments(text),
                         {"510": {"Muse 13", "Muse 14"}})

    # R1/R2 return, Muse 16 recheck seq 23255, Leader seq 23269.
    def test_r1_coordinated_list_any_length(self):
        for text in (
                "Assign I-510 to Muse 13, Muse 14 and Muse 15.\n",
                "I-510 assigned to Muse 13, Muse 14 and Muse 15.\n",
                "Assign I-510 to Muse 13 and Muse 14 and Muse 15.\n",
                "Assign I-510 to Muse 13, Muse 14, Muse 15.\n",
                "Assign I-510 to Muse 13, Muse 14, and Muse 15.\n",
                "I-510 لـ Muse 13، Muse 14 و Muse 15.\n",
                "Assign Muse 13, Muse 14 and Muse 15 to I-510.\n",
                "Assign Muse 13 and Muse 14 and Muse 15 to I-510.\n"):
            codes = check([text])
            self.assertIn("DUPLICATE_ASSIGNMENT I-510", codes[0], text)
            for owner in ("Muse 13", "Muse 14", "Muse 15"):
                self.assertIn(owner, codes[0], text)

    def test_r1_coordinated_list_same_owner_passes(self):
        text = "Assign I-510 to Muse 13, Muse 13 and Muse 13.\n"
        self.assertEqual(check([text]), [])

    def test_r2_named_review_keeps_explicit_assignment(self):
        for text in (
                "I-510 assigned to Muse 13. "
                "Review: I-510 assigned to Muse 14.\n",
                "Review: I-510 assigned to Muse 14. "
                "I-510 assigned to Muse 13.\n",
                "I-510 assigned to Muse 13. "
                "Review I-510 assigned to Muse 14.\n",
                "I-510 assigned to Muse 13. "
                "مراجعة: I-510 assigned to Muse 14.\n",
                "I-510 assigned to Muse 13. "
                "مراجعة: I-510 لك يا Muse 14.\n",
                "I-510 assigned to Muse 13. "
                "Note: I-510 assigned to Muse 14.\n"):
            codes = check([text])
            self.assertIn("DUPLICATE_ASSIGNMENT I-510", codes[0], text)
            self.assertIn("Muse 14", codes[0], text)

    def test_r2_review_ambiguous_link_still_not_owner(self):
        text = "I-511 لك يا Muse 15، ومراجعة I-511 لـ Muse 13 بعدها.\n"
        self.assertEqual(check([text]), [])
        text = ("I-510 assigned to Muse 13. "
                "Review: I-510 لـ Muse 16.\n")
        self.assertEqual(check([text]), [])


class CliTests(unittest.TestCase):
    def run_guard(self, *args):
        guard = Path(__file__).parent / "duplicate_assignment_guard.py"
        return subprocess.run([sys.executable, str(guard), *args],
                              capture_output=True, text=True)

    def write(self, text):
        f = tempfile.NamedTemporaryFile(
            "w", suffix=".md", delete=False, encoding="utf-8")
        f.write(text)
        f.close()
        return f.name

    def test_cli_clean_exit_0(self):
        self.assertEqual(self.run_guard(self.write(CLEAN)).returncode, 0)

    def test_cli_planted_exit_1_names_task_and_owners(self):
        r = self.run_guard(self.write(PLANTED))
        self.assertEqual(r.returncode, 1)
        self.assertIn("I-510", r.stdout)
        self.assertIn("Muse 16", r.stdout)

    def test_cli_absent_exit_1(self):
        r = self.run_guard(self.write("nothing here\n"))
        self.assertEqual(r.returncode, 1)
        self.assertIn("NO_ASSIGNMENTS", r.stdout)

    def test_cli_missing_exit_2_no_traceback(self):
        r = self.run_guard("/nonexistent/msg.md")
        self.assertEqual(r.returncode, 2)
        self.assertNotIn("Traceback", r.stderr)

    def test_cli_no_args_exit_2(self):
        self.assertEqual(self.run_guard().returncode, 2)

    def test_cli_empty_exit_2(self):
        self.assertEqual(self.run_guard(self.write(" \n")).returncode, 2)

    def test_cli_bad_utf8_exit_2(self):
        f = tempfile.NamedTemporaryFile("wb", suffix=".md", delete=False)
        f.write(b"\xff\xfe I-510")
        f.close()
        r = self.run_guard(f.name)
        self.assertEqual(r.returncode, 2)
        self.assertNotIn("Traceback", r.stderr)


if __name__ == "__main__":
    unittest.main()
