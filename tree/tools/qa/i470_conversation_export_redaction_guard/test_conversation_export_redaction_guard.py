import copy, json, subprocess, sys, tempfile, os, unittest
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from conversation_export_redaction_guard import check
CLEAN=json.load(open(os.path.join(os.path.dirname(__file__),"samples_clean.json")))
PLANTED=json.load(open(os.path.join(os.path.dirname(__file__),"samples_planted.json")))
def mut(fn):
    d=copy.deepcopy(CLEAN); fn(d); return check(d)
class T(unittest.TestCase):
    def test_clean(self): self.assertEqual(check(CLEAN),[])
    def test_planted_codes(self):
        v=check(PLANTED)
        for c in ["duplicate_id","conversation_id_invalid","format_invalid","over_cap","redacted_over_total","secret_scan_not_pass","attachments_excluded_but_counted","expiry_not_after_creation","retention_over_30d","checksum_invalid","literal_secret","fields_invalid"]:
            self.assertIn(c,v)
    def test_empty(self): self.assertIn("exports_empty",check({"max_messages":1,"exports":[]}))
    def test_cap_bool(self): self.assertIn("cap_invalid",mut(lambda d:d.update(max_messages=True)))
    def test_cap_zero(self): self.assertIn("cap_invalid",mut(lambda d:d.update(max_messages=0)))
    def test_cap_missing(self): self.assertIn("cap_invalid",mut(lambda d:d.pop("max_messages")))
    def test_unknown_top(self): self.assertIn("unknown_top_field",mut(lambda d:d.update(extra=1)))
    def test_placeholder_requester(self): self.assertIn("requested_by_invalid",mut(lambda d:d["exports"][0].update(requested_by="todo")))
    def test_id_whitespace(self): self.assertIn("id_invalid",mut(lambda d:d["exports"][0].update(id=" exp-9")))
    def test_bool_count(self): self.assertIn("message_count_invalid",mut(lambda d:d["exports"][0].update(message_count=True)))
    def test_negative_redacted(self): self.assertIn("redacted_count_invalid",mut(lambda d:d["exports"][0].update(redacted_count=-1)))
    def test_scan_missing(self): self.assertIn("secret_scan_not_pass",mut(lambda d:d["exports"][0].pop("secret_scan")))
    def test_includes_not_bool(self): self.assertIn("includes_attachments_invalid",mut(lambda d:d["exports"][0].update(includes_attachments="yes")))
    def test_time_bool(self): self.assertIn("time_invalid",mut(lambda d:d["exports"][0].update(created_at=True)))
    def test_checksum_upper(self): self.assertIn("checksum_invalid",mut(lambda d:d["exports"][0].update(checksum_sha256="A1"*32)))
    def test_secret_password(self): self.assertIn("literal_secret",mut(lambda d:d["exports"][0].update(requested_by="password=hunter2x")))
    def test_secret_nested_key(self): self.assertIn("literal_secret",check({"max_messages":1,"exports":[dict(CLEAN["exports"][0],**{"sk-abcdefgh12345678":1})]}))
    def test_not_object(self): self.assertEqual(check([]),["not_object"])
    def test_receipt_not_object(self): self.assertIn("receipt_not_object",check({"max_messages":1,"exports":[1]}))
    def test_boundary_cap_and_retention_ok(self): self.assertEqual(check(CLEAN),[])  # ==cap, ==30d
    def cli(self,text):
        with tempfile.NamedTemporaryFile("w",suffix=".json",delete=False) as f: f.write(text); p=f.name
        r=subprocess.run([sys.executable,os.path.join(os.path.dirname(__file__),"conversation_export_redaction_guard.py"),p],capture_output=True,text=True); os.unlink(p); return r
    def test_cli_clean(self): self.assertEqual(self.cli(json.dumps(CLEAN)).returncode,0)
    def test_cli_planted_no_secret_echo(self):
        r=self.cli(json.dumps(PLANTED)); self.assertEqual(r.returncode,1); self.assertNotIn("abcdefgh12345678",r.stdout)
    def test_cli_missing(self):
        r=subprocess.run([sys.executable,os.path.join(os.path.dirname(__file__),"conversation_export_redaction_guard.py"),"/nonexistent/x.json"],capture_output=True,text=True); self.assertEqual(r.returncode,2)
    def test_cli_dup_keys(self): self.assertEqual(self.cli('{"max_messages":1,"max_messages":2,"exports":[]}').returncode,2)
    def test_cli_nan(self): self.assertEqual(self.cli('{"max_messages":NaN,"exports":[]}').returncode,2)
if __name__=="__main__": unittest.main()
