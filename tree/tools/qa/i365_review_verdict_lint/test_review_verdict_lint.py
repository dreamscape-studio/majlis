#!/usr/bin/env python3
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from review_verdict_lint import BadInput, check  # noqa: E402

GOOD_AR = "الحكم: قبول على الدليل. مانيفست 4/4، اختبارات 9/9.\nNOT TESTED: الدمج.\n"
GOOD_EN = "Verdict: ACCEPT. manifest 6/6, tests 12/12.\nNOT TESTED: merge.\n"


def codes(text):
    return [v["code"] for v in check(text)]


class CheckTests(unittest.TestCase):
    def test_good_arabic(self):
        self.assertEqual(codes(GOOD_AR), [])

    def test_good_english(self):
        self.assertEqual(codes(GOOD_EN), [])

    def test_return_verdict_counts(self):
        self.assertEqual(codes(GOOD_AR.replace("قبول", "إرجاع")), [])

    def test_missing_verdict(self):
        self.assertIn("MISSING_VERDICT", codes(GOOD_AR.replace("الحكم: قبول على الدليل.", "ملاحظة.")))

    def test_missing_manifest_count(self):
        self.assertIn("MISSING_MANIFEST_COUNT", codes(GOOD_AR.replace("مانيفست 4/4، ", "")))

    def test_missing_test_count(self):
        self.assertIn("MISSING_TESTS_COUNT", codes(GOOD_AR.replace("اختبارات 9/9", "اختبارات ناجحة")))

    def test_missing_not_tested(self):
        self.assertIn("MISSING_NOT_TESTED", codes(GOOD_AR.replace("NOT TESTED: الدمج.", "")))

    def test_incomplete_manifest(self):
        self.assertIn("INCOMPLETE_MANIFEST_COUNT", codes(GOOD_AR.replace("4/4", "3/4")))

    def test_incomplete_tests_and_zero_denominator(self):
        self.assertIn("INCOMPLETE_TESTS_COUNT", codes(GOOD_AR.replace("9/9", "9/10")))
        self.assertIn("INCOMPLETE_TESTS_COUNT", codes(GOOD_AR.replace("9/9", "0/0")))

    def test_all_missing_fails_closed(self):
        self.assertEqual(len(codes("تقرير قصير بلا حقول.")), 4)

    def test_empty_is_bad_input(self):
        with self.assertRaises(BadInput):
            check("   \n")

    def test_r1_adjacent_incomplete_tests_not_stolen(self):
        self.assertIn("INCOMPLETE_TESTS_COUNT",
                      codes("قبول مانيفست 4/4 اختبارات 11/12 NOT TESTED"))

    def test_r1_adjacent_missing_tests_not_stolen(self):
        self.assertIn("MISSING_TESTS_COUNT",
                      codes("قبول مانيفست 4/4 اختبارات بلا عدد NOT TESTED"))

    def test_r1_adjacent_missing_manifest_not_stolen(self):
        self.assertIn("MISSING_MANIFEST_COUNT",
                      codes("قبول اختبارات 12/12 مانيفست بلا عدد NOT TESTED"))

    def test_r1_adjacent_incomplete_manifest_not_stolen(self):
        self.assertIn("INCOMPLETE_MANIFEST_COUNT",
                      codes("قبول اختبارات 12/12 مانيفست 3/4 NOT TESTED"))

    def test_legit_count_before_word_both(self):
        self.assertEqual(codes("قبول 4/4 مانيفست 12/12 اختبارات NOT TESTED"), [])
        self.assertEqual(codes("قبول 4/4 مانيفست، 12/12 اختبارات NOT TESTED"), [])

    def test_legit_mixed_forms(self):
        self.assertEqual(codes("قبول مانيفست 4/4، 12/12 اختبارات NOT TESTED"), [])
        self.assertEqual(codes("قبول 4/4 مانيفست، اختبارات 12/12 NOT TESTED"), [])
        self.assertEqual(codes("ACCEPT manifest 4/4 tests 11/12 NOT TESTED")
                         .__contains__("INCOMPLETE_TESTS_COUNT"), True)


    def test_cli_exit_codes(self):
        tool = str(HERE / "review_verdict_lint.py")
        with tempfile.TemporaryDirectory() as tmp:
            good = Path(tmp) / "good.md"; good.write_text(GOOD_AR, encoding="utf-8")
            bad = Path(tmp) / "bad.md"; bad.write_text("قبول فقط.", encoding="utf-8")
            self.assertEqual(subprocess.run([sys.executable, tool, str(good)]).returncode, 0)
            self.assertEqual(subprocess.run([sys.executable, tool, str(bad)]).returncode, 1)
            self.assertEqual(subprocess.run([sys.executable, tool, str(Path(tmp) / "nope.md")]).returncode, 2)
            self.assertEqual(subprocess.run([sys.executable, tool]).returncode, 2)


if __name__ == "__main__":
    unittest.main()
