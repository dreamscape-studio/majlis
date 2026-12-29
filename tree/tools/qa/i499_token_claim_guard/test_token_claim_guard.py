import subprocess, sys, tempfile, unittest
from pathlib import Path

HERE = Path(__file__).parent
GUARD = HERE / "token_claim_guard.py"

def run(text=None, path=None):
    if path is None:
        f = tempfile.NamedTemporaryFile("w", suffix=".md", delete=False,
                                        encoding="utf-8")
        f.write(text); f.close(); path = f.name
    r = subprocess.run([sys.executable, str(GUARD), str(path)],
                       capture_output=True, text=True)
    return r.returncode, r.stdout + r.stderr

class TokenClaimGuard(unittest.TestCase):
    def test_clean_percent_with_dated_evidence(self):
        code, out = run("Usage 42% remaining; usage check 2026-12-28.\n")
        self.assertEqual(code, 0, out)
    def test_labelled_next_line_evidence(self):
        code, out = run("Usage 42% used.\nevidence: usage search 2026-12-28\n")
        self.assertEqual(code, 0, out)
    def test_planted_percent_no_evidence(self):
        code, out = run("Usage 87% used, resets 2026-12-29.\n")
        self.assertEqual(code, 1, out)
        self.assertIn("USAGE_CLAIM_WITHOUT_DATED_EVIDENCE", out)
    def test_evidence_phrase_without_date_fails(self):
        code, _ = run("Usage 87% used; usage check done.\n")
        self.assertEqual(code, 1)
    def test_date_without_usage_check_fails(self):
        code, _ = run("Usage 87% used on 2026-12-28.\n")
        self.assertEqual(code, 1)
    def test_invalid_calendar_date_fails(self):
        code, out = run("Usage 42% used; usage check 2026-13-45.\n")
        self.assertEqual(code, 1, out)
        self.assertIn("INVALID_EVIDENCE_DATE", out)
    def test_not_known_declared_passes(self):
        code, out = run("Usage limit and reset time: NOT KNOWN.\n")
        self.assertEqual(code, 0, out)
        self.assertIn("USAGE_NOT_KNOWN_DECLARED", out)
    def test_arabic_not_known_passes(self):
        code, _ = run("حد الاستخدام والتجديد غير معروفين بقياس موثوق.\n")
        self.assertEqual(code, 0)
    def test_not_known_does_not_mask_numeric_claim(self):
        code, _ = run("Usage 87% used. NOT KNOWN. NOT TESTED: CI.\n")
        self.assertEqual(code, 1)
    def test_blocked_does_not_mask_claim_beside_clean(self):
        code, _ = run("Usage 42% used; usage check 2026-12-28.\n"
                      "Remaining 500 tokens; BLOCKED: CI.\n")
        self.assertEqual(code, 1)
    def test_no_usage_mention_passes(self):
        code, out = run("Tests 20/20, delivery complete.\n")
        self.assertEqual(code, 0, out)
        self.assertIn("NO_USAGE_CLAIM", out)
    def test_unrelated_percent_passes(self):
        code, _ = run("Coverage 100% and tests 20/20.\n")
        self.assertEqual(code, 0)
    def test_usage_mention_without_evidence_or_not_known_fails(self):
        code, out = run("The usage limit was discussed.\n")
        self.assertEqual(code, 1, out)
        self.assertIn("USAGE_WITHOUT_EVIDENCE_OR_NOT_KNOWN", out)
    def test_arabic_percent_claim_needs_evidence(self):
        code, _ = run("نسبة الاستخدام ٨٧٪ والمتبقي قليل.\n")
        self.assertEqual(code, 1)
    def test_arabic_claim_with_dated_evidence(self):
        code, out = run("نسبة الاستخدام ٤٢٪؛ فحص الاستخدام 2026-12-28.\n")
        self.assertEqual(code, 0, out)
    def test_reset_time_claim_needs_evidence(self):
        code, _ = run("The limit resets at 19:00.\n")
        self.assertEqual(code, 1)
    def test_evidence_two_lines_away_fails(self):
        code, _ = run("Usage 42% used.\nmore text\nevidence: usage check 2026-12-28\n")
        self.assertEqual(code, 1)
    def test_heading_and_code_span_claims_fail_closed(self):
        # R1 (Muse 18 seq 22889): heading/code claims no longer vanish.
        self.assertEqual(run("# 50% usage used\n")[0], 1)
        self.assertEqual(run("`50% usage used`\n")[0], 1)
        self.assertEqual(run("# Usage 87% example\n")[0], 1)
    def test_title_identifier_is_not_a_token_count(self):
        code, out = run("# I-499 token-claim guard\nUsage limit: NOT KNOWN.\n")
        self.assertEqual(code, 0, out)
        self.assertEqual(run("Remaining 500 tokens.\n")[0], 1)
    def test_negated_evidence_does_not_support_claim(self):
        code, out = run("50% usage used; no usage check was done on 2026-12-28.\n")
        self.assertEqual(code, 1, out)
        self.assertEqual(run("50% usage used; usage check was not done 2026-12-28.\n")[0], 1)
        self.assertEqual(run("50% usage used without a usage check on 2026-12-28.\n")[0], 1)
    def test_future_evidence_date_fails(self):
        code, out = run("50% usage used; usage check 2999-01-01.\n")
        self.assertEqual(code, 1, out)
        self.assertIn("FUTURE_EVIDENCE_DATE", out)
    def test_real_evidence_beside_negated_clause_passes(self):
        code, out = run("50% usage used; usage check 2026-12-28. No other claim.\n")
        self.assertEqual(code, 0, out)
    def test_arabic_evidence_same_clause_passes(self):
        code, out = run("نسبة الاستخدام ٤٢٪ فحص الاستخدام 2026-12-28.\n")
        self.assertEqual(code, 0, out)
    def test_missing_file_exit_2(self):
        code, out = run(path=HERE / "nope.md")
        self.assertEqual(code, 2, out)
        self.assertNotIn("Traceback", out)
    def test_empty_and_bad_utf8_exit_2(self):
        with tempfile.NamedTemporaryFile("wb", suffix=".md", delete=False) as f:
            f.write(b""); empty = f.name
        with tempfile.NamedTemporaryFile("wb", suffix=".md", delete=False) as f:
            f.write(b"\xff\xfe usage"); bad = f.name
        for p in (empty, bad):
            code, out = run(path=p)
            self.assertEqual(code, 2, out)
            self.assertNotIn("Traceback", out)
    def test_examples(self):
        self.assertEqual(run(path=HERE / "examples/clean/REPORT.md")[0], 0)
        self.assertEqual(run(path=HERE / "examples/planted/REPORT.md")[0], 1)
        self.assertEqual(run(path=HERE / "examples/absent/REPORT.md")[0], 0)

if __name__ == "__main__":
    unittest.main()
