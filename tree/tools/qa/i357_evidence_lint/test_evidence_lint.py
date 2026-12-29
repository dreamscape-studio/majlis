#!/usr/bin/env python3
"""Planted-fixture tests for evidence_lint.py (I-357). Stdlib only."""
import json, subprocess, sys, tempfile, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from evidence_lint import lint_text  # noqa: E402
SCRIPT = Path(__file__).parent / "evidence_lint.py"
GOOD = ("# Delivery\nEvidence: tests 14/14 PASS, MANIFEST.sha256 4/4.\n"
        "Reviewer: Muse 15 (non-implementer).\nNOT TESTED: real tree.\n")

class LintTests(unittest.TestCase):
    def test_good_report_passes(self):
        self.assertEqual(lint_text(GOOD), [])
    def test_arabic_reviewer_and_evidence(self):
        self.assertEqual(lint_text("الدليل: 7/7\nالمراجع: Muse 20\nNOT TESTED: لا شيء\n"), [])
    def test_missing_each(self):
        self.assertEqual(lint_text("Reviewer: Muse 15\nNOT TESTED: x\n"), ["evidence"])
        self.assertEqual(lint_text("14/14 PASS\nReviewer: Muse 15\n"), ["not_tested"])
        self.assertEqual(lint_text("14/14 PASS\nNOT TESTED: x\n"), ["reviewer"])
    def test_empty_report_missing_all(self):
        self.assertEqual(lint_text(""), ["evidence", "not_tested", "reviewer"])
    def test_reviewer_word_without_name_fails(self):
        self.assertIn("reviewer", lint_text("14/14\nNOT TESTED: x\nreviewer: pending\n"))

class CliTests(unittest.TestCase):
    def run_cli(self, *args):
        p = subprocess.run([sys.executable, str(SCRIPT), *args],
                           capture_output=True, text=True)
        return p.returncode, json.loads(p.stdout)
    def test_dir_pass_and_fail(self):
        with tempfile.TemporaryDirectory() as d:
            Path(d, "good.md").write_text(GOOD, encoding="utf-8")
            code, out = self.run_cli(d)
            self.assertEqual((code, out["count"], out["files_scanned"]), (0, 0, 1))
            Path(d, "bad.txt").write_text("done, trust me\n", encoding="utf-8")
            code, out = self.run_cli(d)
            self.assertEqual((code, out["count"]), (1, 1))
            self.assertEqual(out["findings"][0]["missing"],
                             ["evidence", "not_tested", "reviewer"])
    def test_bad_input_exit_2(self):
        self.assertEqual(self.run_cli("/nonexistent/x.md")[0], 2)
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(self.run_cli(d)[0], 2)  # empty: fail-closed
            p = Path(d, "x.py"); p.write_text("hi", encoding="utf-8")
            self.assertEqual(self.run_cli(str(p))[0], 2)

if __name__ == "__main__":
    unittest.main()
