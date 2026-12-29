import json, math, subprocess, sys, tempfile, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from message_order_guard import check

def msgs(*seqs, conv="g1"): return [{"seq": s, "conversation_id": conv} for s in seqs]

class TestGuard(unittest.TestCase):
    def test_ok(self): self.assertTrue(check(msgs(1,2,3)).ok)
    def test_start_anywhere(self): self.assertTrue(check(msgs(18802,18803)).ok)
    def test_out_of_order(self):
        r=check(msgs(1,3,2)); self.assertFalse(r.ok); self.assertTrue(any("out of order" in v for v in r.violations))
    def test_duplicate_seq(self): self.assertFalse(check(msgs(1,2,2)).ok)
    def test_gap_fails_default(self):
        r=check(msgs(1,3)); self.assertFalse(r.ok); self.assertIn("gap", r.violations[0])
    def test_gap_allowed(self): self.assertTrue(check(msgs(1,3), allow_gaps=True).ok)
    def test_interleaved_conversations(self):
        m=[{"seq":1,"conversation_id":"a"},{"seq":5,"conversation_id":"b"},
           {"seq":2,"conversation_id":"a"},{"seq":6,"conversation_id":"b"}]
        r=check(m); self.assertTrue(r.ok); self.assertEqual(r.conversations,2)
    def test_duplicate_id(self):
        m=[{"seq":1,"id":"x"},{"seq":2,"id":"x"}]; self.assertFalse(check(m).ok)
    def test_ts_backwards(self):
        m=[{"seq":1,"ts":10},{"seq":2,"ts":9}]; self.assertFalse(check(m).ok)
    def test_nonfinite_ts_rejected_api(self):
        for bad in (math.nan, math.inf, -math.inf):
            with self.assertRaises(ValueError):
                check([{"seq":1,"ts":bad},{"seq":2,"ts":0}])
            with self.assertRaises(ValueError):
                check([{"seq":1,"ts":0},{"seq":2,"ts":bad}])
    def test_nan_ts_rejected_cli(self):
        script=str(Path(__file__).resolve().parents[1]/"message_order_guard.py")
        with tempfile.TemporaryDirectory() as d:
            for name,lit in (("nan.json","NaN"),("inf.json","Infinity"),("ninf.json","-Infinity")):
                f=Path(d)/name
                f.write_text('[{"seq":1,"ts":%s},{"seq":2,"ts":0}]' % lit)
                self.assertEqual(subprocess.run([sys.executable,script,str(f)]).returncode,2)
    def test_bool_seq_rejected(self):
        with self.assertRaises(ValueError): check([{"seq":True}])
    def test_zero_and_negative_rejected(self):
        for s in (0,-1):
            with self.assertRaises(ValueError): check([{"seq":s}])
    def test_empty_rejected(self):
        with self.assertRaises(ValueError): check([])
    def test_non_dict_rejected(self):
        with self.assertRaises(ValueError): check([1])
    def test_cli_exit_codes(self):
        script=str(Path(__file__).resolve().parents[1]/"message_order_guard.py")
        with tempfile.TemporaryDirectory() as d:
            good=Path(d)/"g.json"; good.write_text(json.dumps(msgs(1,2)))
            bad=Path(d)/"b.json"; bad.write_text(json.dumps(msgs(2,1)))
            broken=Path(d)/"x.json"; broken.write_text("{nope")
            self.assertEqual(subprocess.run([sys.executable,script,str(good)]).returncode,0)
            self.assertEqual(subprocess.run([sys.executable,script,str(bad)]).returncode,1)
            self.assertEqual(subprocess.run([sys.executable,script,str(broken)]).returncode,2)

if __name__=="__main__": unittest.main()
