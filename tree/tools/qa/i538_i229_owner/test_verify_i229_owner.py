import copy, json, pathlib, subprocess, sys, unittest
HERE=pathlib.Path(__file__).parent
sys.path.insert(0,str(HERE))
from verify_i229_owner import check
GOOD=json.loads((HERE/"owner.json").read_text())
class T(unittest.TestCase):
    def run_cli(self,*a): return subprocess.run([sys.executable,str(HERE/"verify_i229_owner.py"),*a],capture_output=True,text=True)
    def test_good_passes(self): self.assertEqual(check(GOOD),[])
    def test_cli_good_exit0(self):
        r=self.run_cli(str(HERE/"owner.json")); self.assertEqual(r.returncode,0,r.stdout)
    def test_planted_wrong_owner_fails(self):
        r=self.run_cli(str(HERE/"samples"/"planted.json")); self.assertEqual(r.returncode,1)
    def test_missing_exit2(self): self.assertEqual(self.run_cli(str(HERE/"nope.json")).returncode,2)
    def test_no_arg_exit2(self): self.assertEqual(self.run_cli().returncode,2)
    def test_wrong_reviewer(self):
        d=copy.deepcopy(GOOD); d["reviewer"]="Muse 5"; self.assertTrue(check(d))
    def test_missing_original_seq(self):
        d=copy.deepcopy(GOOD); d["evidence"]=[e for e in d["evidence"] if e["seq"]!=18920]; self.assertTrue(check(d))
    def test_missing_renumber(self):
        d=copy.deepcopy(GOOD); d["competing_candidates"]=[]; self.assertTrue(check(d))
    def test_wrong_path(self):
        d=copy.deepcopy(GOOD); d["path"]="tools/qa/i250_request_timeout_guard/"; self.assertTrue(check(d))
    def test_delivery_not_claimed_done(self):
        d=copy.deepcopy(GOOD); d["delivery_status"]="DONE"; self.assertTrue(check(d))
if __name__=="__main__": unittest.main()
