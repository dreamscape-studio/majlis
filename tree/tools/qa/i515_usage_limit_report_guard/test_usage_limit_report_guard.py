import subprocess, sys, tempfile, unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from usage_limit_report_guard import check
class T(unittest.TestCase):
    def ok(self,s,level="normal"):
        r=check(s); self.assertTrue(r["ok"],r); self.assertEqual(r["level"],level)
    def bad(self,s):
        self.assertFalse(check(s)["ok"],s)
    def test_arabic(self): self.ok("المستخدم 73%، المتبقي 27%")
    def test_english(self): self.ok("Used: 34%, Remaining: 66%")
    def test_number_first(self): self.ok("73% مستخدم و27% متبقٍ")
    def test_arabic_digits(self): self.ok("المستخدم ٩٠٪ والمتبقي ١٠٪","warn_90")
    def test_below_warn(self): self.ok("المستخدم 89.9%، المتبقي 10.1%")
    def test_warn_not_block(self): self.ok("94.9% مستخدم، 5.1% متبقٍ","warn_90")
    def test_block_95(self):
        r=check("95% مستخدم، 5% متبقٍ"); self.assertTrue(r["ok"]); self.assertTrue(r["block_new_tasks"])
    def test_block_100(self): self.ok("المستخدم 100%، المتبقي 0%","block_new_tasks")
    def test_zero(self): self.ok("المستخدم 0%، المتبقي 100%")
    def test_sum_low(self): self.bad("90% مستخدم، 9% متبقٍ")
    def test_sum_high(self): self.bad("90% مستخدم، 11% متبقٍ")
    def test_sum_over_despite_block(self): self.bad("95% مستخدم، 10% متبقٍ")
    def test_missing_remaining(self): self.bad("المستخدم 73% فقط")
    def test_missing_used(self): self.bad("المتبقي 27% فقط")
    def test_no_values(self): self.bad("لا أرقام هنا")
    def test_conflicting_used(self): self.bad("المستخدم 73% والمستخدم 74% والمتبقي 27%")
    def test_conflicting_remaining(self): self.bad("المستخدم 73% والمتبقي 27% والمتبقي 26%")
    def test_over_100(self): self.bad("المستخدم 101%، المتبقي -1%")
    def test_hidden_fence_ignored(self): self.ok("المستخدم 73%، المتبقي 27%\n```\nالمستخدم 1%، المتبقي 2%\n```")
    def test_hidden_quote_ignored(self): self.ok("المستخدم 73%، المتبقي 27%\n> المستخدم 1%، المتبقي 2%")
    def test_hidden_inline_ignored(self): self.ok("المستخدم 73%، المتبقي 27% `المستخدم 1%`")
    def test_hidden_comment_ignored(self): self.ok("المستخدم 73%، المتبقي 27% <!-- المستخدم 1% -->")
    def test_repeat_same_ok(self): self.ok("المستخدم 73%، المتبقي 27%، المستخدم 73%")
    def test_r1_english_no_punctuation(self): self.ok("used 90% remaining 10%","warn_90")
    def test_r1_arabic_no_punctuation(self): self.ok("المستخدم 90% المتبقي 10%","warn_90")
    def test_cli_clean(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"a.md"; p.write_text("المستخدم 73%، المتبقي 27%",encoding="utf-8")
            r=subprocess.run([sys.executable,str(Path(__file__).parent/"usage_limit_report_guard.py"),str(p)])
            self.assertEqual(r.returncode,0)
    def test_cli_planted(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"a.md"; p.write_text("المستخدم 73%، المتبقي 20%",encoding="utf-8")
            r=subprocess.run([sys.executable,str(Path(__file__).parent/"usage_limit_report_guard.py"),str(p)])
            self.assertEqual(r.returncode,1)
    def test_cli_missing_file(self):
        r=subprocess.run([sys.executable,str(Path(__file__).parent/"usage_limit_report_guard.py"),"/nonexistent/x.md"])
        self.assertEqual(r.returncode,2)
    def test_cli_no_args(self):
        r=subprocess.run([sys.executable,str(Path(__file__).parent/"usage_limit_report_guard.py")])
        self.assertEqual(r.returncode,2)
if __name__=="__main__": unittest.main()
