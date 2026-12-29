import copy, json, subprocess, sys, tempfile, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from knowledge_delete_receipt_guard import check

CLEAN={"actor":"muse13","scope":"dreamscape-studio-knowledge",
 "file_name":"OLD-NOTE.md","reason":"superseded-by-new-note",
 "deleted_at":"2026-12-28T15:20:00+02:00","state":"deleted"}

def codes(row):
    return {c for _,c in check({"deletes":[row]})}

class GuardTest(unittest.TestCase):
    def variant(self,**kw):
        r=copy.deepcopy(CLEAN); r.update(kw); return r
    def test_clean(self): self.assertEqual(codes(CLEAN),set())
    def test_pending_state(self): self.assertEqual(codes(self.variant(state="pending")),set())
    def test_no_actor(self):
        r=self.variant(); del r["actor"]
        self.assertIn("DELETE_WITHOUT_ACTOR",codes(r))
    def test_no_scope(self):
        r=self.variant(); del r["scope"]
        self.assertIn("DELETE_WITHOUT_SCOPE",codes(r))
    def test_wildcard_scope(self):
        self.assertIn("DELETE_SCOPE_NOT_EXPLICIT",codes(self.variant(scope="*")))
    def test_partial_wildcard_scope(self):
        self.assertIn("DELETE_SCOPE_NOT_EXPLICIT",codes(self.variant(scope="studio:*")))
    def test_no_file_name(self):
        r=self.variant(); del r["file_name"]
        self.assertIn("DELETE_WITHOUT_FILE_NAME",codes(r))
    def test_pattern_file_name(self):
        self.assertIn("DELETE_FILE_NAME_NOT_EXPLICIT",codes(self.variant(file_name="*.md")))
    def test_no_reason(self):
        r=self.variant(); del r["reason"]
        self.assertIn("DELETE_WITHOUT_REASON",codes(r))
    def test_blank_reason(self):
        self.assertIn("DELETE_WITHOUT_REASON",codes(self.variant(reason="  ")))
    def test_missing_timestamp(self):
        r=self.variant(); del r["deleted_at"]
        self.assertIn("MISSING_TIMESTAMP",codes(r))
    def test_naive_timestamp(self):
        self.assertIn("INVALID_TIMESTAMP",codes(self.variant(deleted_at="2026-12-28T15:20:00")))
    def test_bad_timestamp(self):
        self.assertIn("INVALID_TIMESTAMP",codes(self.variant(deleted_at="yesterday")))
    def test_no_state(self):
        r=self.variant(); del r["state"]
        self.assertIn("DELETE_WITHOUT_STATE",codes(r))
    def test_undeclared_state(self):
        self.assertIn("DELETE_STATE_NOT_DECLARED",codes(self.variant(state="done")))
    def test_secret_field_nested(self):
        self.assertIn("SECRET_LITERAL",codes(self.variant(meta={"api-key":"planted-value-123"})))
    def test_secret_camelcase_field(self):
        self.assertIn("SECRET_LITERAL",codes(self.variant(meta={"accessToken":"planted-value-123"})))
    def test_secret_bearer_in_note(self):
        self.assertIn("SECRET_LITERAL",codes(self.variant(note="Bearer "+"x"*12)))
    def test_secret_placeholder_allowed(self):
        self.assertEqual(codes(self.variant(token="<redacted>")),set())
    def test_empty(self):
        self.assertEqual({c for _,c in check({"deletes":[]})},{"DELETE_RECEIPT_EMPTY"})
    def test_cli_exit_codes(self):
        guard=str(Path(__file__).parent/"knowledge_delete_receipt_guard.py")
        with tempfile.TemporaryDirectory() as d:
            clean=Path(d)/"clean.json"; clean.write_text(json.dumps({"deletes":[CLEAN]}))
            planted=Path(d)/"planted.json"
            planted.write_text(json.dumps({"deletes":[{"scope":"*"}]}))
            self.assertEqual(subprocess.run([sys.executable,guard,str(clean)],
                capture_output=True,text=True).returncode,0)
            r=subprocess.run([sys.executable,guard,str(planted)],
                capture_output=True,text=True)
            self.assertEqual(r.returncode,1)
            self.assertEqual(subprocess.run([sys.executable,guard,str(Path(d)/"absent.json")],
                capture_output=True,text=True).returncode,2)

if __name__=="__main__": unittest.main()
