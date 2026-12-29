import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from task_number_consistency_guard import check

CLEAN = "Delivery I-504 by Muse 13. Reviewer Muse 20.\nI-505 delivery by Muse 11.\n"
PLANTED = "Delivery I-504 by Muse 13.\nI-504 assigned to Muse 11.\n"


class CheckTests(unittest.TestCase):
    def test_clean(self):
        self.assertEqual(check([CLEAN]), [])

    def test_duplicate_owner(self):
        self.assertIn("DUPLICATE_TASK_OWNER", check([PLANTED]))

    def test_duplicate_owner_arabic(self):
        text = "تسليم I-504 عند Muse 13.\nإعادة تسليم I-504 عند Muse 20.\n"
        self.assertIn("DUPLICATE_TASK_OWNER", check([text]))

    def test_same_owner_repeated_clean(self):
        text = "Delivery I-504 by Muse 13.\nI-504 redelivery by Muse 13.\n"
        self.assertEqual(check([text]), [])

    def test_two_tasks_two_owners_one_line(self):
        text = "Delivery: I-504 Muse 13; I-505 Muse 11.\n"
        self.assertEqual(check([text]), [])

    def test_duplicate_across_files(self):
        self.assertIn("DUPLICATE_TASK_OWNER", check(
            ["Delivery I-504 by Muse 13.\n", "Delivery I-504 by Leader.\n"]))

    def test_double_close_two_clauses(self):
        text = "Delivery I-504 by Muse 13, closed.\nI-504 closed again.\n"
        self.assertIn("DOUBLE_CLOSE", check([text]))

    def test_double_close_arabic(self):
        text = "تسليم I-504 عند Muse 13، أُغلقت.\nI-504 مغلقة.\n"
        self.assertIn("DOUBLE_CLOSE", check([text]))

    def test_explicit_double_close(self):
        text = "Delivery I-504 by Muse 13; double-close recorded.\n"
        self.assertIn("DOUBLE_CLOSE", check([text]))

    def test_negated_double_close_clean(self):
        text = "Delivery I-504 by Muse 13, no double closing, بلا إغلاق مزدوج.\n"
        self.assertEqual(check([text]), [])

    def test_not_closed_clean(self):
        text = "Delivery I-504 by Muse 13, not closed yet.\n"
        self.assertEqual(check([text]), [])

    def test_single_close_clean(self):
        text = "Delivery I-504 by Muse 13, closed after review.\n"
        self.assertEqual(check([text]), [])

    def test_missing_task_number(self):
        self.assertIn("MISSING_TASK_NUMBER", check(["Delivery by Muse 13.\n"]))

    def test_placeholder_task_number(self):
        self.assertIn("INVALID_TASK_NUMBER", check(["Delivery I-XXX by Muse 13.\n"]))

    def test_zero_task_number(self):
        self.assertIn("INVALID_TASK_NUMBER", check(["Delivery I-0 by Muse 13.\n"]))

    def test_gate_i00_exempt(self):
        text = "Delivery I-504 by Muse 13, then gate I-00.\n"
        self.assertEqual(check([text]), [])

    def test_no_delivery(self):
        self.assertEqual(check(["I-504 Muse 13\n"]), ["NO_DELIVERY"])

    def test_negation_does_not_mask_later_close(self):
        text = ("Delivery I-504 by Muse 13, not closed, closed.\n"
                "I-504 closed.\n")
        self.assertIn("DOUBLE_CLOSE", check([text]))

    def test_negation_does_not_mask_later_double_close(self):
        text = ("Delivery I-504 by Muse 13, no double closing, "
                "double closing recorded.\n")
        self.assertIn("DOUBLE_CLOSE", check([text]))

    def test_negation_does_not_mask_later_double_close_arabic(self):
        text = "تسليم I-504 عند Muse 13، بلا إغلاق مزدوج، إغلاق مزدوج مسجل.\n"
        self.assertIn("DOUBLE_CLOSE", check([text]))

    def test_negated_then_single_genuine_close_clean(self):
        text = "Delivery I-504 by Muse 13, not closed, closed.\n"
        self.assertEqual(check([text]), [])

    def test_owner_case_insensitive_leader(self):
        text = "Delivery I-504 by Leader.\nI-504 redelivery by leader.\n"
        self.assertEqual(check([text]), [])

    def test_owner_case_insensitive_dreamscape(self):
        text = ("Delivery I-504 by DreamScape.\n"
                "I-504 redelivery by dreamscape.\n")
        self.assertEqual(check([text]), [])

    def test_owner_case_insensitive_muse(self):
        text = "Delivery I-504 by MUSE 13.\nI-504 redelivery by muse 13.\n"
        self.assertEqual(check([text]), [])

    def test_different_owners_still_duplicate_any_case(self):
        text = "Delivery I-504 by leader.\nI-504 redelivery by Muse 13.\n"
        self.assertIn("DUPLICATE_TASK_OWNER", check([text]))

    def test_arabic_indic_digits(self):
        text = "تسليم I-٥٠٤ عند Muse 13.\nتسليم I-504 عند Muse 11.\n"
        self.assertIn("DUPLICATE_TASK_OWNER", check([text]))


class CliTests(unittest.TestCase):
    def run_guard(self, *args):
        guard = Path(__file__).parent / "task_number_consistency_guard.py"
        return subprocess.run([sys.executable, str(guard), *args],
                              capture_output=True, text=True)

    def write(self, text):
        f = tempfile.NamedTemporaryFile("w", suffix=".md", delete=False,
                                        encoding="utf-8")
        f.write(text)
        f.close()
        return f.name

    def test_cli_clean_exit_0(self):
        self.assertEqual(self.run_guard(self.write(CLEAN)).returncode, 0)

    def test_cli_planted_exit_1(self):
        r = self.run_guard(self.write(PLANTED))
        self.assertEqual(r.returncode, 1)
        self.assertIn("DUPLICATE_TASK_OWNER", r.stdout)

    def test_cli_missing_exit_2_no_traceback(self):
        r = self.run_guard("/nonexistent/report.md")
        self.assertEqual(r.returncode, 2)
        self.assertNotIn("Traceback", r.stderr)

    def test_cli_no_args_exit_2(self):
        self.assertEqual(self.run_guard().returncode, 2)

    def test_cli_empty_exit_2(self):
        self.assertEqual(self.run_guard(self.write("  \n")).returncode, 2)

    def test_cli_bad_utf8_exit_2(self):
        f = tempfile.NamedTemporaryFile("wb", suffix=".md", delete=False)
        f.write(b"\xff\xfe delivery")
        f.close()
        r = self.run_guard(f.name)
        self.assertEqual(r.returncode, 2)
        self.assertNotIn("Traceback", r.stderr)


if __name__ == "__main__":
    unittest.main()
