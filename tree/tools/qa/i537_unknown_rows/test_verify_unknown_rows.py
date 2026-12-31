import copy, json, subprocess, sys, tempfile, unittest
from pathlib import Path
HERE = Path(__file__).parent
def run(data):
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False); name = f.name
    return subprocess.run([sys.executable, str(HERE/"verify_unknown_rows.py"), name], capture_output=True, text=True)
class T(unittest.TestCase):
    @classmethod
    def setUpClass(cls): cls.data = json.loads((HERE/"rows.json").read_text(encoding="utf-8"))
    def test_clean(self):
        r = run(self.data); self.assertEqual(r.returncode, 0, r.stdout); self.assertIn("PASS rows=2", r.stdout)
    def test_planted(self):
        r = subprocess.run([sys.executable, str(HERE/"verify_unknown_rows.py"), str(HERE/"samples/planted.json")], capture_output=True, text=True)
        self.assertEqual(r.returncode, 1)
    def test_flip_229(self):
        d = copy.deepcopy(self.data); d["rows"][0]["classification"]="BLOCKED"; self.assertEqual(run(d).returncode, 1)
    def test_flip_232(self):
        d = copy.deepcopy(self.data); d["rows"][1]["classification"]="NOT_DONE_YET"; self.assertEqual(run(d).returncode, 1)
    def test_missing_row(self):
        d = copy.deepcopy(self.data); d["rows"]=d["rows"][:1]; self.assertEqual(run(d).returncode, 1)
    def test_extra_row(self):
        d = copy.deepcopy(self.data); d["rows"].append(copy.deepcopy(d["rows"][0])); self.assertEqual(run(d).returncode, 1)
    def test_empty_reason(self):
        d = copy.deepcopy(self.data); d["rows"][1]["reason"]=""; self.assertEqual(run(d).returncode, 1)
    def test_source_without_seq(self):
        d = copy.deepcopy(self.data); d["rows"][0]["source"]="مصدر بلا رقم رسالة إطلاقًا هنا"; self.assertEqual(run(d).returncode, 1)
    def test_blocked_list_wrong(self):
        d = copy.deepcopy(self.data); d["not_tested"]["blocked"][0]["id"]="I-229"; self.assertEqual(run(d).returncode, 1)
    def test_no_arg(self):
        r = subprocess.run([sys.executable, str(HERE/"verify_unknown_rows.py")], capture_output=True, text=True); self.assertEqual(r.returncode, 2)
    def test_missing_file(self):
        r = subprocess.run([sys.executable, str(HERE/"verify_unknown_rows.py"), str(HERE/"nope.json")], capture_output=True, text=True); self.assertEqual(r.returncode, 2)
if __name__ == "__main__": unittest.main()
