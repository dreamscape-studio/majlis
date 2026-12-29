"""Planted tests for I-497 test_count_claim_guard."""
import tempfile
import unittest
from pathlib import Path

from test_count_claim_guard import check


class GuardTest(unittest.TestCase):
    def run_guard(self, text):
        with tempfile.TemporaryDirectory() as tmp:
            report = Path(tmp) / "report.md"
            if isinstance(text, bytes):
                report.write_bytes(text)
            else:
                report.write_text(text, encoding="utf-8")
            return check(report)

    def assert_code(self, text, code, needle=None):
        got, lines = self.run_guard(text)
        self.assertEqual(got, code, lines)
        if needle:
            self.assertTrue(any(needle in line for line in lines), lines)

    # Clean claims with a bound explicit count.
    def test_english_fraction_before(self):
        self.assert_code("19/19 tests passed.", 0, "passed=19 total=19")

    def test_arabic_fraction_after(self):
        self.assert_code("اختبارات مزروعة 19/19 محليًا.", 0, "OK")

    def test_arabic_success_word(self):
        self.assert_code("نجحت الاختبارات 14/14.", 0, "OK")

    def test_shorthand_tests_fraction(self):
        self.assert_code("tests 12/12, manifest 5/5.", 0, "passed=12")

    def test_passed_fraction_shorthand(self):
        self.assert_code("19/19 passed.", 0, "OK")

    def test_of_form_english(self):
        self.assert_code("19 of 19 tests passed.", 0, "OK")

    def test_of_form_arabic(self):
        self.assert_code("نجح 19 من 19 اختبارًا.", 0, "OK")

    def test_passed_total_pair(self):
        self.assert_code("Tests: 19 passed, 19 total.", 0, "OK")

    def test_arabic_indic_digits(self):
        self.assert_code("اختبارات ١٩/١٩ ناجحة.", 0, "passed=19 total=19")

    def test_partial_explicit_is_honest(self):
        self.assert_code("18/19 tests passed.", 0, "passed=18 total=19")

    def test_not_tested_line_not_a_claim(self):
        self.assert_code(
            "اختبارات 19/19.\nNOT TESTED: integration tests.", 0, "OK")

    # Planted claims without a bound count fail closed.
    def test_bare_english_claim(self):
        self.assert_code("All tests passed.", 1, "MISSING_TEST_COUNT")

    def test_bare_arabic_claim(self):
        self.assert_code("كل الاختبارات ناجحة.", 1, "MISSING_TEST_COUNT")

    def test_passed_number_without_total(self):
        self.assert_code("19 tests passed.", 1, "MISSING_TEST_COUNT")

    def test_percent_without_count(self):
        self.assert_code("100% of tests passed.", 1, "MISSING_TEST_COUNT")

    def test_unrelated_fraction_does_not_satisfy(self):
        self.assert_code(
            "الاختبارات ناجحة ومانيفست 5/5.", 1, "MISSING_TEST_COUNT")

    def test_ran_ok_without_fraction(self):
        # Not a recognized passed/total claim; still fails closed.
        self.assert_code("Ran 19 tests. OK", 1, "NO_TEST_SUCCESS_CLAIMS")

    def test_mixed_good_and_bad(self):
        self.assert_code(
            "اختبارات 19/19.\nAll other tests passed.",
            1, "MISSING_TEST_COUNT")

    # Inconsistent counts fail closed.
    def test_passed_over_total(self):
        self.assert_code("20/19 tests passed.", 1, "INCONSISTENT_TEST_COUNT")

    def test_zero_total(self):
        self.assert_code("0/0 tests passed.", 1, "INCONSISTENT_TEST_COUNT")

    def test_all_but_partial(self):
        self.assert_code(
            "All tests passed: 18/19 tests.", 1, "INCONSISTENT_TEST_COUNT")

    # No claim / unreadable.
    def test_no_claim_fails_closed(self):
        self.assert_code("Delivery notes only.", 1, "NO_TEST_SUCCESS_CLAIMS")

    def test_failure_statement_not_success(self):
        self.assert_code("Tests failed.", 1, "NO_TEST_SUCCESS_CLAIMS")

    def test_missing_report_exit_2(self):
        code, lines = check(Path("/nonexistent/i497-report.md"))
        self.assertEqual(code, 2)
        self.assertIn("REPORT_UNREADABLE", lines[0])

    def test_invalid_utf8_exit_2(self):
        self.assert_code(b"tests \xff\xfe passed", 2, "REPORT_UNREADABLE")

    # R1 (Muse 16 review seq 22857): counts bound to the assertion.
    def test_unrelated_of_form_english(self):
        self.assert_code(
            "all tests passed, 4 of 4 reviewers agreed.",
            1, "MISSING_TEST_COUNT")

    def test_unrelated_of_form_arabic(self):
        self.assert_code(
            "كل الاختبارات ناجحة، 4 من 4 مراجعين وافقوا.",
            1, "MISSING_TEST_COUNT")

    def test_unrelated_passed_total_pair(self):
        self.assert_code(
            "tests succeeded, 4 passed review and 4 total files.",
            1, "MISSING_TEST_COUNT")

    def test_of_form_bound_after_success(self):
        self.assert_code("tests passed 19 of 19.", 0, "OK")

    def test_of_form_bound_arabic_colon(self):
        self.assert_code("الاختبارات: 19 من 19 ناجحة.", 0, "OK")

    def test_pair_across_conjunction(self):
        self.assert_code("19 passed and 19 total tests.", 0, "OK")

    # R1: negation/failure/planned govern only their own assertion,
    # and each distinct assertion needs its own count.
    def test_not_tested_elsewhere_does_not_suppress(self):
        self.assert_code(
            "tests 19/19 passed.\n"
            "Not tested in CI, all tests passed locally.",
            1, "MISSING_TEST_COUNT")

    def test_failure_elsewhere_does_not_suppress(self):
        self.assert_code(
            "tests 19/19 passed.\n"
            "Tests failed in CI, all tests passed locally.",
            1, "MISSING_TEST_COUNT")

    def test_planned_elsewhere_does_not_suppress(self):
        self.assert_code(
            "tests 19/19 passed.\n"
            "Planned for CI, all tests passed locally.",
            1, "MISSING_TEST_COUNT")

    def test_second_assertion_needs_own_count_and(self):
        self.assert_code(
            "tests 5/5 passed and all other tests succeeded.",
            1, "MISSING_TEST_COUNT")

    def test_second_assertion_needs_own_count_comma(self):
        self.assert_code(
            "tests 5/5 passed, all other tests succeeded.",
            1, "MISSING_TEST_COUNT")

    def test_second_assertion_needs_own_count_bare(self):
        self.assert_code(
            "tests 5/5 passed all other tests succeeded.",
            1, "MISSING_TEST_COUNT")

    def test_governed_negation_still_not_a_claim(self):
        self.assert_code("tests did not pass.", 1, "NO_TEST_SUCCESS_CLAIMS")

    def test_all_elsewhere_not_inconsistent(self):
        self.assert_code(
            "18/19 tests passed, all reviewers agreed.", 0, "OK")


if __name__ == "__main__":
    unittest.main()
