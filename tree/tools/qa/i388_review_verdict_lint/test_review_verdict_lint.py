#!/usr/bin/env python3
import subprocess, sys, tempfile, unittest
from pathlib import Path
TOOL = Path(__file__).resolve().parent / "review_verdict_lint.py"
GOOD = """# I-999 review
verdict: accepted on the declared evidence
evidence: fresh download, manifest 4/4, tests 20/20 in sandbox
NOT TESTED: production merge and gate I-00
"""
GOOD_AR = """# مراجعة
الحكم: مقبولة على الدليل في نطاقها المعلن
evidence: تنزيل طازج ومانيفست 4/4 واختبارات 20/20
NOT TESTED: الدمج الإنتاجي وبوابة I-00
"""
class T(unittest.TestCase):
    def run_tool(self, *contents):
        with tempfile.TemporaryDirectory() as d:
            args = []
            for i, c in enumerate(contents):
                p = Path(d) / f"r{i}.md"
                p.write_bytes(c if isinstance(c, bytes) else c.encode())
                args.append(str(p))
            r = subprocess.run([sys.executable, str(TOOL), *args], capture_output=True, text=True)
            return r.returncode, r.stdout
    def test_good_en(self):
        rc, out = self.run_tool(GOOD); self.assertEqual(rc, 0, out)
    def test_good_ar_accepted(self):
        rc, out = self.run_tool(GOOD_AR); self.assertEqual(rc, 0, out)
    def test_good_ar_rejected(self):
        rc, out = self.run_tool(GOOD_AR.replace("مقبولة", "مرفوضة")); self.assertEqual(rc, 0, out)
    def test_not_tested_heading(self):
        rc, out = self.run_tool(GOOD.replace("NOT TESTED: production merge and gate I-00", "## NOT TESTED\n- production merge"))
        self.assertEqual(rc, 0, out)
    def test_missing_verdict(self):
        rc, out = self.run_tool(GOOD.replace("verdict: accepted on the declared evidence\n", ""))
        self.assertEqual(rc, 1); self.assertIn("MISSING_VERDICT", out)
    def test_prose_verdict_not_counted(self):
        rc, out = self.run_tool(GOOD.replace("verdict: accepted on the declared evidence", "It looks accepted overall"))
        self.assertEqual(rc, 1); self.assertIn("MISSING_VERDICT", out)
    def test_malformed_verdict(self):
        rc, out = self.run_tool(GOOD.replace("verdict: accepted", "verdict: maybe"))
        self.assertEqual(rc, 1); self.assertIn("MALFORMED_VERDICT", out)
    def test_empty_verdict(self):
        rc, out = self.run_tool(GOOD.replace("verdict: accepted on the declared evidence", "verdict:"))
        self.assertEqual(rc, 1); self.assertIn("MALFORMED_VERDICT", out)
    def test_missing_evidence(self):
        rc, out = self.run_tool(GOOD.replace("evidence: fresh download, manifest 4/4, tests 20/20 in sandbox\n", ""))
        self.assertEqual(rc, 1); self.assertIn("MISSING_EVIDENCE", out)
    def test_empty_evidence(self):
        rc, out = self.run_tool(GOOD.replace("evidence: fresh download, manifest 4/4, tests 20/20 in sandbox", "evidence: TBD"))
        self.assertEqual(rc, 1); self.assertIn("EMPTY_EVIDENCE", out)
    def test_missing_not_tested(self):
        rc, out = self.run_tool(GOOD.replace("NOT TESTED: production merge and gate I-00\n", ""))
        self.assertEqual(rc, 1); self.assertIn("MISSING_NOT_TESTED", out)
    def test_empty_not_tested(self):
        rc, out = self.run_tool(GOOD.replace("NOT TESTED: production merge and gate I-00", "NOT TESTED: none"))
        self.assertEqual(rc, 1); self.assertIn("EMPTY_NOT_TESTED", out)
    def test_empty_file(self):
        rc, out = self.run_tool("  \n"); self.assertEqual(rc, 2)
    def test_binary(self):
        rc, out = self.run_tool(b"verdict: accepted\x00"); self.assertEqual(rc, 2)
    def test_non_utf8(self):
        rc, out = self.run_tool(b"verdict: \xff\xfe"); self.assertEqual(rc, 2)
    def test_absent(self):
        r = subprocess.run([sys.executable, str(TOOL), "/nonexistent/r.md"], capture_output=True, text=True)
        self.assertEqual(r.returncode, 2); self.assertIn("ABSENT", r.stdout)
    def test_no_args(self):
        r = subprocess.run([sys.executable, str(TOOL)], capture_output=True, text=True)
        self.assertEqual(r.returncode, 2)
    def test_input_not_echoed(self):
        rc, out = self.run_tool(GOOD.replace("verdict: accepted on the declared evidence\n", ""))
        self.assertNotIn("fresh download", out)
if __name__ == "__main__":
    unittest.main()
