import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
from percent_claim_guard import check_file, check_text  # noqa: E402


class PercentClaimGuardTests(unittest.TestCase):
    def codes(self, text):
        return check_text(text)

    def test_clean_used_remaining_arabic(self):
        self.assertEqual([], self.codes("الاستخدام 71% مستخدم/29% متبقٍ من الحد الأسبوعي"))

    def test_clean_used_remaining_english(self):
        self.assertEqual([], self.codes("used: 71%, remaining: 29% of the weekly limit"))

    def test_clean_role_before_number(self):
        self.assertEqual([], self.codes("مستخدم 71% ومتبقٍ 29%"))

    def test_clean_boundaries_zero_and_hundred(self):
        self.assertEqual([], self.codes("0% مستخدم و100% متبقٍ"))

    def test_clean_decimals_sum_100(self):
        self.assertEqual([], self.codes("71.5% used, 28.5% remaining"))

    def test_clean_arabic_indic_digits_restatement(self):
        self.assertEqual([], self.codes("71% مستخدم/29% متبقٍ، أي ٧١٪ مستخدم"))

    def test_clean_additional_limit_not_contradiction(self):
        self.assertEqual([], self.codes(
            "71% مستخدم من الحد الأسبوعي، إضافي 0% مستخدم، و29% متبقٍ أسبوعي"))

    def test_clean_thresholds_not_claims(self):
        self.assertEqual([], self.codes(
            "71% مستخدم/29% متبقٍ، دون عتبتي 90% و95%"))

    def test_clean_range(self):
        self.assertEqual([], self.codes("النطاق 90-95% مقبول"))

    def test_clean_no_percent(self):
        self.assertEqual([], self.codes("تقرير بلا نسب مئوية"))

    def test_over_100(self):
        self.assertIn("PERCENT_OVER_100", self.codes("وصل الاستخدام إلى 101%"))

    def test_over_100_decimal(self):
        self.assertIn("PERCENT_OVER_100", self.codes("100.1% used"))

    def test_negative(self):
        self.assertIn("PERCENT_NEGATIVE", self.codes("المتبقي -5%"))

    def test_negative_unicode_minus(self):
        self.assertIn("PERCENT_NEGATIVE", self.codes("remaining −5%"))

    def test_sum_mismatch(self):
        self.assertIn("USED_REMAINING_SUM_MISMATCH",
                      self.codes("71% مستخدم/28% متبقٍ"))

    def test_sum_mismatch_english(self):
        self.assertIn("USED_REMAINING_SUM_MISMATCH",
                      self.codes("used 60%, remaining 30%"))

    def test_contradictory_used_same_limit(self):
        self.assertIn("CONTRADICTORY_PERCENT_CLAIMS", self.codes(
            "الحد الأسبوعي 71% مستخدم، ثم الحد الأسبوعي 70% مستخدم"))

    def test_contradictory_remaining_unlabeled(self):
        self.assertIn("CONTRADICTORY_PERCENT_CLAIMS", self.codes(
            "29% متبقٍ من الحد الأسبوعي، والمتبقي 28%"))

    def test_contradictory_limit_claims(self):
        self.assertIn("CONTRADICTORY_PERCENT_CLAIMS", self.codes(
            "الحد الأسبوعي عند 71%، والحد الأسبوعي عند 70%"))

    def test_not_numeric_placeholder(self):
        self.assertIn("PERCENT_NOT_NUMERIC", self.codes("الاستخدام tbd%"))

    def test_not_numeric_nan_inf(self):
        self.assertIn("PERCENT_NOT_NUMERIC", self.codes("used NaN%"))
        self.assertIn("PERCENT_NOT_NUMERIC", self.codes("used inf%"))

    def test_malformed_number(self):
        self.assertIn("PERCENT_NOT_NUMERIC", self.codes("used 1.2.3%"))

    def test_planted_all_codes(self):
        text = ("101% مستخدم من الحد الأسبوعي، و-5% متبقٍ، "
                "ثم 71% مستخدم و28% متبقٍ من الحد الأسبوعي")
        got = set(self.codes(text))
        self.assertTrue({"PERCENT_OVER_100", "PERCENT_NEGATIVE",
                         "USED_REMAINING_SUM_MISMATCH",
                         "CONTRADICTORY_PERCENT_CLAIMS"} <= got)

    def test_absent_file_exit_2(self):
        code, codes = check_file(str(HERE / "samples" / "absent-xyz.md"))
        self.assertEqual(2, code)
        self.assertEqual(["UNREADABLE_INPUT"], codes)

    def test_invalid_utf8_exit_2_no_traceback(self):
        with tempfile.TemporaryDirectory() as tmp:
            bad = Path(tmp) / "bad.md"
            bad.write_bytes(b"\xff\xfe 71% used")
            proc = subprocess.run(
                [sys.executable, str(HERE / "percent_claim_guard.py"), str(bad)],
                capture_output=True, text=True)
            self.assertEqual(2, proc.returncode)
            self.assertIn("UNREADABLE_INPUT", proc.stdout)
            self.assertNotIn("Traceback", proc.stderr)

    def test_empty_file_exit_2(self):
        with tempfile.TemporaryDirectory() as tmp:
            empty = Path(tmp) / "empty.md"
            empty.write_text("  \n", encoding="utf-8")
            self.assertEqual(2, check_file(str(empty))[0])

    def test_cli_clean_and_planted_samples(self):
        for name, expected in (("clean.md", 0), ("planted.md", 1)):
            proc = subprocess.run(
                [sys.executable, str(HERE / "percent_claim_guard.py"),
                 str(HERE / "samples" / name)],
                capture_output=True, text=True)
            self.assertEqual(expected, proc.returncode, name)
            self.assertNotIn("Traceback", proc.stderr)


if __name__ == "__main__":
    unittest.main()
