import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from seq_claim_guard import check

HERE = Path(__file__).parent


class CheckTests(unittest.TestCase):
    def test_consistent_arabic(self):
        self.assertEqual(check("غير المقروء 8، قرأت حتى seq 23070، lastSeq 23070."), [])

    def test_read_below_last(self):
        self.assertEqual(check("read up to seq 100, last seq 120"), [])

    def test_exceeds_last(self):
        p = check("قرأت حتى seq 23071، lastSeq 23070")
        self.assertEqual(len(p), 1)
        self.assertIn("SEQ_CLAIM_EXCEEDS_LAST read=23071 last=23070", p[0])

    def test_exceeds_declared_after_claim(self):
        p = check("آخر seq مقروء: 23054 (lastSeq 23053 قبل الأحداث)")
        self.assertIn("SEQ_CLAIM_EXCEEDS_LAST read=23054 last=23053", p[0])

    def test_regression(self):
        p = check("قرأت حتى seq 23070 ثم الواصل حتى seq 23065")
        self.assertIn("SEQ_CLAIM_REGRESSION previous=23070 current=23065", p[0])

    def test_equal_then_rising_ok(self):
        self.assertEqual(
            check("حتى seq 10، حتى seq 10، حتى seq 12، lastSeq 12"), [])

    def test_regression_without_declared(self):
        p = check("read through seq 50; lastReadSeq 49")
        self.assertIn("SEQ_CLAIM_REGRESSION previous=50 current=49", p[0])

    def test_no_claim_vacuous(self):
        self.assertEqual(check("نبضة بلا أرقام تسلسل."), [])

    def test_hidden_fence(self):
        self.assertEqual(
            check("```\nقرأت حتى seq 999، lastSeq 1\n```\nقرأت حتى seq 5، lastSeq 5"), [])

    def test_hidden_quote_and_inline(self):
        self.assertEqual(
            check("> قرأت حتى seq 999\n`حتى seq 998` قرأت حتى seq 5، lastSeq 5"), [])

    def test_hidden_html_comment(self):
        self.assertEqual(
            check("<!-- حتى seq 999 -->\nقرأت حتى seq 5، lastSeq 5"), [])

    def test_unclosed_fence_stays_visible(self):
        p = check("```\nقرأت حتى seq 999، lastSeq 1")
        self.assertTrue(any("EXCEEDS_LAST" in x for x in p))

    def test_unclosed_comment_stays_visible(self):
        p = check("<!-- قرأت حتى seq 999، lastSeq 1")
        self.assertTrue(any("EXCEEDS_LAST" in x for x in p))

    def test_negated_claim_skipped(self):
        self.assertEqual(check("لم أقرأ حتى seq 999 بعد، lastSeq 5"), [])
        self.assertEqual(check("not read up to seq 999, lastSeq 5"), [])

    def test_negation_other_clause_does_not_cancel(self):
        p = check("بلا إغلاق ذاتي؛ قرأت حتى seq 999، lastSeq 5")
        self.assertTrue(any("EXCEEDS_LAST" in x for x in p))

    def test_arabic_indic_digits(self):
        self.assertEqual(check("قرأت حتى seq ٢٣٠٧٠، lastSeq ٢٣٠٧٠"), [])
        p = check("قرأت حتى seq ٢٣٠٧١، lastSeq 23070")
        self.assertIn("read=23071 last=23070", p[0])

    def test_thousands_separators(self):
        self.assertEqual(check("read up to seq 23,070, lastSeq 23,070"), [])
        p = check("read up to seq 23,07, lastSeq 23070")
        self.assertTrue(any("SEQ_CLAIM_INVALID" in x for x in p))

    def test_malformed_numbers(self):
        for tok in ("0", "012", "-5", "12.5", "12a"):
            p = check(f"قرأت حتى seq {tok}، lastSeq 100")
            self.assertTrue(any("SEQ_CLAIM_INVALID" in x for x in p), tok)

    def test_sentence_period_not_decimal(self):
        self.assertEqual(check("قرأت حتى seq 23070. lastSeq 23070."), [])

    def test_declared_arabic_forms(self):
        self.assertEqual(check("حتى seq 10، آخر seq 10"), [])
        p = check("حتى seq 11، آخر تسلسل 10")
        self.assertIn("read=11 last=10", p[0])

    def test_ceiling_is_highest_declared(self):
        self.assertEqual(
            check("lastSeq 100، قرأت حتى seq 100، lastSeq 120، قرأت حتى seq 120"),
            [])

    def test_valid_does_not_mask_bad(self):
        p = check("قرأت حتى seq 5، قرأت حتى seq 999، lastSeq 10")
        self.assertTrue(any("EXCEEDS_LAST" in x for x in p))

    def test_both_violations_reported(self):
        p = check("قرأت حتى seq 999، قرأت حتى seq 5، lastSeq 10")
        self.assertEqual(len(p), 2)


class CliTests(unittest.TestCase):
    def run_guard(self, *args):
        return subprocess.run(
            [sys.executable, str(HERE / "seq_claim_guard.py"), *args],
            capture_output=True, text=True)

    def test_clean_sample_exit0(self):
        r = self.run_guard(str(HERE / "samples" / "clean.md"))
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("OK seq_claim", r.stdout)

    def test_planted_sample_exit1_with_numbers(self):
        r = self.run_guard(str(HERE / "samples" / "planted.md"))
        self.assertEqual(r.returncode, 1)
        self.assertIn("read=", r.stdout)
        self.assertIn("last=", r.stdout)

    def test_missing_file_exit2_no_traceback(self):
        r = self.run_guard(str(HERE / "samples" / "absent.md"))
        self.assertEqual(r.returncode, 2)
        self.assertNotIn("Traceback", r.stderr)

    def test_bad_usage_exit2(self):
        self.assertEqual(self.run_guard().returncode, 2)

    def test_non_utf8_exit2(self):
        with tempfile.NamedTemporaryFile(suffix=".md", delete=False) as f:
            f.write(b"\xff\xfe seq 1")
            name = f.name
        r = self.run_guard(name)
        self.assertEqual(r.returncode, 2)
        self.assertNotIn("Traceback", r.stderr)


if __name__ == "__main__":
    unittest.main()
