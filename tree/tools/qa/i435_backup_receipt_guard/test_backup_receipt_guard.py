import copy, json, subprocess, sys, unittest
from pathlib import Path
import backup_receipt_guard as g
HERE=Path(__file__).parent
CLEAN=json.loads((HERE/"samples/clean.json").read_text())
PLANTED=json.loads((HERE/"samples/planted.json").read_text())
def codes(data): return {c for _,c in g.check(data)}
def mut(fn):
    d=copy.deepcopy(CLEAN); fn(d["backups"][0]); return d
class Guard(unittest.TestCase):
    def test_clean(self): self.assertEqual(codes(CLEAN),set())
    def test_planted_codes(self): self.assertEqual(codes(PLANTED),
        {"BACKUP_WITHOUT_ACTOR","BACKUP_SCOPE_NOT_EXPLICIT",
         "BACKUP_TIMESTAMP_WITHOUT_TIMEZONE","BACKUP_WITHOUT_VALID_FINGERPRINT",
         "SECRET_LITERAL_IN_BACKUP_RECEIPT"})
    def test_no_actor(self): self.assertIn("BACKUP_WITHOUT_ACTOR",codes(mut(lambda r:r.pop("actor"))))
    def test_blank_actor(self): self.assertIn("BACKUP_WITHOUT_ACTOR",codes(mut(lambda r:r.update(actor=" "))))
    def test_no_scope(self): self.assertIn("BACKUP_WITHOUT_SCOPE",codes(mut(lambda r:r.pop("scope"))))
    def test_wildcard_scope(self):
        for s in ("*","all","everything"):
            self.assertIn("BACKUP_SCOPE_NOT_EXPLICIT",codes(mut(lambda r,s=s:r.update(scope=s))))
    def test_no_ts(self): self.assertIn("BACKUP_WITHOUT_TIMESTAMP",codes(mut(lambda r:r.pop("backed_up_at"))))
    def test_bad_ts(self): self.assertIn("BACKUP_WITHOUT_TIMESTAMP",codes(mut(lambda r:r.update(backed_up_at="soon"))))
    def test_naive_ts(self): self.assertIn("BACKUP_TIMESTAMP_WITHOUT_TIMEZONE",codes(mut(lambda r:r.update(backed_up_at="2026-12-28T12:00:00"))))
    def test_no_fp(self): self.assertIn("BACKUP_WITHOUT_VALID_FINGERPRINT",codes(mut(lambda r:r.pop("sha256"))))
    def test_short_fp(self): self.assertIn("BACKUP_WITHOUT_VALID_FINGERPRINT",codes(mut(lambda r:r.update(sha256="abc123"))))
    def test_prefixed_fp_ok(self): self.assertEqual(codes(mut(lambda r:r.update(sha256="sha256:"+r["sha256"]))),set())
    def test_bearer_note(self): self.assertIn("SECRET_LITERAL_IN_BACKUP_RECEIPT",codes(mut(lambda r:r.update(note="Bearer abcdefgh12345678"))))
    def test_bearer_placeholder_ok(self): self.assertEqual(codes(mut(lambda r:r.update(note="Bearer <redacted>"))),set())
    def test_sk_note(self): self.assertIn("SECRET_LITERAL_IN_BACKUP_RECEIPT",codes(mut(lambda r:r.update(note="sk-abcdefgh12345678"))))
    def test_nested_secret(self): self.assertIn("SECRET_LITERAL_IN_BACKUP_RECEIPT",codes(mut(lambda r:r.update(meta={"api_key":"hunter2hunter2"}))))
    def test_placeholder_field_ok(self): self.assertEqual(codes(mut(lambda r:r.update(token="<redacted>"))),set())
    def test_empty(self): self.assertEqual(codes({"backups":[]}),{"BACKUP_RECEIPT_EMPTY"})
    def test_cli_exits_and_no_leak(self):
        for name,want in (("clean.json",0),("planted.json",1),("missing.json",2)):
            p=subprocess.run([sys.executable,str(HERE/"backup_receipt_guard.py"),str(HERE/"samples"/name)],capture_output=True,text=True)
            self.assertEqual(p.returncode,want,name)
            self.assertNotIn("plantedsecretvalue",p.stdout+p.stderr)
if __name__=="__main__": unittest.main()
