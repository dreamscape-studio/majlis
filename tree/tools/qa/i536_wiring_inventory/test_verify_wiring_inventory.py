import copy, json, subprocess, sys, unittest
from pathlib import Path
HERE=Path(__file__).parent
sys.path.insert(0,str(HERE))
from verify_wiring_inventory import verify
DATA=json.loads((HERE/"inventory.json").read_text(encoding="utf-8"))
class T(unittest.TestCase):
    def test_real_inventory_passes(self): self.assertEqual(verify(DATA),[])
    def test_missing_row_fails(self):
        d=copy.deepcopy(DATA); d["rows"]=d["rows"][:-1]; self.assertTrue(verify(d))
    def test_duplicate_row_fails(self):
        d=copy.deepcopy(DATA); d["rows"][1]=copy.deepcopy(d["rows"][0]); self.assertTrue(verify(d))
    def test_bad_status_fails(self):
        d=copy.deepcopy(DATA); d["rows"][0]["status"]="done"; self.assertTrue(verify(d))
    def test_empty_source_fails(self):
        d=copy.deepcopy(DATA); d["rows"][0]["source"]="  "; self.assertTrue(verify(d))
    def test_source_without_seq_fails(self):
        d=copy.deepcopy(DATA); d["rows"][0]["source"]="بلا دليل"; self.assertTrue(verify(d))
    def test_blocked_without_reason_fails(self):
        d=copy.deepcopy(DATA); d["not_tested"]["blocked"][0]["reason"]=""; self.assertTrue(verify(d))
    def test_not_done_without_owner_fails(self):
        d=copy.deepcopy(DATA); d["not_tested"]["not_done_yet"][0]["owner"]=""; self.assertTrue(verify(d))
    def test_empty_not_tested_split_fails(self):
        d=copy.deepcopy(DATA); d["not_tested"]["blocked"]=[]; self.assertTrue(verify(d))
    def test_cli_clean_exit0(self):
        r=subprocess.run([sys.executable,str(HERE/"verify_wiring_inventory.py"),str(HERE/"inventory.json")],capture_output=True,text=True)
        self.assertEqual(r.returncode,0,r.stdout+r.stderr)
    def test_cli_planted_exit1(self):
        r=subprocess.run([sys.executable,str(HERE/"verify_wiring_inventory.py"),str(HERE/"samples/planted.json")],capture_output=True,text=True)
        self.assertEqual(r.returncode,1)
    def test_cli_missing_exit2(self):
        r=subprocess.run([sys.executable,str(HERE/"verify_wiring_inventory.py"),str(HERE/"samples/nope.json")],capture_output=True,text=True)
        self.assertEqual(r.returncode,2)
    def test_cli_no_args_exit2(self):
        r=subprocess.run([sys.executable,str(HERE/"verify_wiring_inventory.py")],capture_output=True,text=True)
        self.assertEqual(r.returncode,2)
if __name__=="__main__": unittest.main()
