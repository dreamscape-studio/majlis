import copy, json, subprocess, sys, tempfile, unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from poll_vote_guard import check_document, check_file
CLEAN={"poll_id":"poll-1","options":["yes","no"],"closes_at":"2026-12-21T00:00:00+02:00",
 "allow_vote_change":False,"declared_total":2,"declared_counts":{"yes":1,"no":1},
 "votes":[{"voter_id":"u1","option_id":"yes","voted_at":"2026-12-20T10:00:00+02:00"},
          {"voter_id":"u2","option_id":"no","voted_at":"2026-12-20T11:00:00+02:00"}]}
def doc(**kw):
    d=copy.deepcopy(CLEAN); d.update(kw); return d
def codes(d): return check_document(d)
class PollVote(unittest.TestCase):
    def test_clean(self): self.assertEqual(codes(CLEAN),[])
    def test_empty_votes(self): self.assertEqual(codes(doc(votes=[],declared_total=0,declared_counts={})),[])
    def test_no_poll(self):
        d=doc(); del d["poll_id"]; self.assertIn("POLL_WITHOUT_ID",codes(d))
    def test_placeholder_poll(self): self.assertIn("POLL_ID_NOT_EXPLICIT",codes(doc(poll_id="tbd")))
    def test_no_options(self): self.assertIn("POLL_WITHOUT_OPTIONS",codes(doc(options=[])))
    def test_wildcard_option(self): self.assertIn("OPTION_NOT_EXPLICIT",codes(doc(options=["yes","*"])))
    def test_duplicate_option(self): self.assertIn("DUPLICATE_OPTION",codes(doc(options=["yes","yes"])))
    def test_single_option(self): self.assertIn("POLL_WITHOUT_OPTIONS",codes(doc(options=["yes"])))
    def test_missing_votes(self):
        d=doc(); del d["votes"]; self.assertIn("MISSING_VOTES",codes(d))
    def test_no_voter(self): self.assertIn("VOTE_WITHOUT_VOTER",codes(doc(votes=[{"option_id":"yes","voted_at":"2026-12-20T10:00:00+02:00"}],declared_total=1,declared_counts={"yes":1})))
    def test_placeholder_voter(self): self.assertIn("VOTER_NOT_EXPLICIT",codes(doc(votes=[{"voter_id":"tbd","option_id":"yes","voted_at":"2026-12-20T10:00:00+02:00"}],declared_total=1,declared_counts={"yes":1})))
    def test_no_option(self): self.assertIn("VOTE_WITHOUT_OPTION",codes(doc(votes=[{"voter_id":"u1","voted_at":"2026-12-20T10:00:00+02:00"}],declared_total=1,declared_counts={})))
    def test_option_not_found(self): self.assertIn("OPTION_NOT_FOUND",codes(doc(votes=[{"voter_id":"u1","option_id":"maybe","voted_at":"2026-12-20T10:00:00+02:00"}],declared_total=1,declared_counts={"maybe":1})))
    def test_duplicate_voter(self):
        v=CLEAN["votes"]+[{"voter_id":"u1","option_id":"no","voted_at":"2026-12-20T12:00:00+02:00"}]
        self.assertIn("DUPLICATE_VOTER",codes(doc(votes=v,declared_total=3,declared_counts={"yes":1,"no":2})))
    def test_declared_change_ok(self):
        v=[CLEAN["votes"][0],{"voter_id":"u1","option_id":"no","changed":True,"voted_at":"2026-12-20T12:00:00+02:00"}]
        self.assertEqual(codes(doc(votes=v,allow_vote_change=True,declared_total=1,declared_counts={"no":1})),[])
    def test_undeclared_change(self):
        v=[CLEAN["votes"][0],{"voter_id":"u1","option_id":"no","voted_at":"2026-12-20T12:00:00+02:00"}]
        self.assertIn("DUPLICATE_VOTER",codes(doc(votes=v,allow_vote_change=True,declared_total=1,declared_counts={"no":1})))
    def test_no_close(self):
        d=doc(); del d["closes_at"]; self.assertIn("MISSING_CLOSE",codes(d))
    def test_naive_close(self): self.assertIn("INVALID_TIMESTAMP",codes(doc(closes_at="2026-12-21T00:00:00")))
    def test_vote_after_close(self):
        v=[{"voter_id":"u1","option_id":"yes","voted_at":"2026-12-21T00:00:01+02:00"}]
        self.assertIn("VOTE_AFTER_CLOSE",codes(doc(votes=v,declared_total=1,declared_counts={"yes":1})))
    def test_vote_at_close_ok(self):
        v=[{"voter_id":"u1","option_id":"yes","voted_at":"2026-12-21T00:00:00+02:00"}]
        self.assertEqual(codes(doc(votes=v,declared_total=1,declared_counts={"yes":1})),[])
    def test_vote_no_ts(self): self.assertIn("MISSING_TIMESTAMP",codes(doc(votes=[{"voter_id":"u1","option_id":"yes"}],declared_total=1,declared_counts={"yes":1})))
    def test_total_mismatch(self): self.assertIn("POLL_TOTAL_MISMATCH",codes(doc(declared_total=5)))
    def test_counts_mismatch(self): self.assertIn("POLL_COUNTS_MISMATCH",codes(doc(declared_counts={"yes":2})))
    def test_counts_bool_value(self): self.assertIn("POLL_COUNTS_MISMATCH",codes(doc(declared_counts={"yes":True,"no":1})))
    def test_counts_float_value(self): self.assertIn("POLL_COUNTS_MISMATCH",codes(doc(declared_counts={"yes":1.0,"no":1})))
    def test_secret(self): self.assertIn("SECRET_LITERAL",codes(doc(apiKey="live-value-123456")))
    def test_secret_redacted(self): self.assertNotIn("SECRET_LITERAL",codes(doc(apiKey="[redacted]")))
    def test_non_dict(self): self.assertTrue(codes([]))
    def test_missing_file(self): self.assertEqual(check_file("/nonexistent/i467.json"),(2,["UNREADABLE_INPUT"]))
    def test_dup_key(self):
        with tempfile.NamedTemporaryFile("w",suffix=".json",delete=False) as f:
            f.write('{"poll_id":"a","poll_id":"b"}'); p=f.name
        self.assertEqual(check_file(p)[0],2)
    def test_cli(self):
        here=Path(__file__).parent
        r=subprocess.run([sys.executable,str(here/"poll_vote_guard.py"),str(here/"samples/clean.json")],capture_output=True,text=True)
        self.assertEqual(r.returncode,0,r.stdout+r.stderr)
        r=subprocess.run([sys.executable,str(here/"poll_vote_guard.py"),str(here/"samples/planted.json")],capture_output=True,text=True)
        self.assertEqual(r.returncode,1); self.assertEqual(len(json.loads(r.stdout)["codes"]),8,r.stdout)
if __name__=="__main__": unittest.main()
