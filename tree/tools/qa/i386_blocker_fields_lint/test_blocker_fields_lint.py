#!/usr/bin/env python3
import subprocess, sys, tempfile, unittest
from pathlib import Path
HERE = Path(__file__).resolve().parent
TOOL = HERE / "blocker_fields_lint.py"
GOOD = """# I-999 blocker
BLOCKED: source file absent from Knowledge
reason: the named input was never uploaded
owner: Leader
next step: Leader uploads the input, then executor reruns
NOT TESTED: conversion and comparison on the real input
"""
GOOD_AR = """# عائق
الحالة: BLOCKED
السبب: ملف المصدر غائب عن Knowledge
المالك: Leader
الخطوة التالية: رفع المصدر ثم إعادة التشغيل
NOT TESTED: التحويل والمقارنة على المصدر الحقيقي
"""
class T(unittest.TestCase):
    def run_tool(self, *contents):
        with tempfile.TemporaryDirectory() as d:
            args = []
            for i, c in enumerate(contents):
                p = Path(d) / f"r{i}.md"
                p.write_bytes(c if isinstance(c, bytes) else c.encode())
                args.append(str(p))
            r = subprocess.run([sys.executable, str(TOOL), *args],
                               capture_output=True, text=True)
            return r.returncode, r.stdout
    def test_good_en(self):
        rc, out = self.run_tool(GOOD); self.assertEqual(rc, 0, out)
    def test_good_ar(self):
        rc, out = self.run_tool(GOOD_AR); self.assertEqual(rc, 0, out)
    def test_blocked_line_names_reason(self):
        rc, out = self.run_tool(GOOD.replace("reason: the named input was never uploaded\n", ""))
        self.assertEqual(rc, 0, out)
    def test_not_tested_heading(self):
        body = GOOD.replace("NOT TESTED: conversion and comparison on the real input",
                            "## NOT TESTED\n- conversion on the real input")
        rc, out = self.run_tool(body); self.assertEqual(rc, 0, out)
    def test_missing_blocked(self):
        rc, out = self.run_tool(GOOD.replace("BLOCKED: source file absent from Knowledge\n", ""))
        self.assertEqual(rc, 1); self.assertIn("MISSING_BLOCKED", out)
    def test_prose_blocked_not_counted(self):
        body = GOOD.replace("BLOCKED: source file absent from Knowledge",
                            "We are BLOCKED somehow, reason: x is missing here")
        rc, out = self.run_tool(body); self.assertEqual(rc, 1); self.assertIn("MISSING_BLOCKED", out)
    def test_missing_reason(self):
        body = GOOD.replace("BLOCKED: source file absent from Knowledge", "status: BLOCKED")
        body = body.replace("reason: the named input was never uploaded\n", "")
        rc, out = self.run_tool(body); self.assertEqual(rc, 1); self.assertIn("MISSING_REASON", out)
    def test_missing_owner(self):
        rc, out = self.run_tool(GOOD.replace("owner: Leader\n", ""))
        self.assertEqual(rc, 1); self.assertIn("MISSING_OWNER", out)
    def test_missing_next_step(self):
        rc, out = self.run_tool(GOOD.replace("next step: Leader uploads the input, then executor reruns\n", ""))
        self.assertEqual(rc, 1); self.assertIn("MISSING_NEXT_STEP", out)
    def test_missing_not_tested(self):
        rc, out = self.run_tool(GOOD.replace("NOT TESTED: conversion and comparison on the real input\n", ""))
        self.assertEqual(rc, 1); self.assertIn("MISSING_NOT_TESTED", out)
    def test_empty_owner(self):
        rc, out = self.run_tool(GOOD.replace("owner: Leader", "owner:"))
        self.assertEqual(rc, 1); self.assertIn("EMPTY_OWNER", out)
    def test_placeholder_next_step(self):
        rc, out = self.run_tool(GOOD.replace("next step: Leader uploads the input, then executor reruns", "next step: TBD"))
        self.assertEqual(rc, 1); self.assertIn("EMPTY_NEXT_STEP", out)
    def test_unknown_owner_placeholder(self):
        rc, out = self.run_tool(GOOD_AR.replace("المالك: Leader", "المالك: غير معروف"))
        self.assertEqual(rc, 1); self.assertIn("EMPTY_OWNER", out)
    def test_empty_file(self):
        rc, out = self.run_tool("   \n"); self.assertEqual(rc, 2)
    def test_binary(self):
        rc, out = self.run_tool(b"BLOCKED: x\x00y"); self.assertEqual(rc, 2)
    def test_non_utf8(self):
        rc, out = self.run_tool(b"BLOCKED: \xff\xfe reason"); self.assertEqual(rc, 2)
    def test_absent(self):
        r = subprocess.run([sys.executable, str(TOOL), "/nonexistent/r.md"],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 2); self.assertIn("ABSENT", r.stdout)
    def test_no_args(self):
        r = subprocess.run([sys.executable, str(TOOL)], capture_output=True, text=True)
        self.assertEqual(r.returncode, 2)
    def test_multi_file_worst_wins(self):
        rc, out = self.run_tool(GOOD, GOOD.replace("owner: Leader\n", ""))
        self.assertEqual(rc, 1)
    def test_input_not_echoed(self):
        rc, out = self.run_tool(GOOD.replace("owner: Leader\n", ""))
        self.assertNotIn("never uploaded", out)
if __name__ == "__main__":
    unittest.main()
