import copy, json, subprocess, sys, tempfile, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from knowledge_rename_receipt_guard import check

CLEAN={"actor":"muse13","scope":"dreamscape-studio-knowledge",
 "old_name":"OLD-NOTE.md","new_name":"NEW-NOTE.md",
 "renamed_at":"2026-12-28T15:10:00+02:00","state":"renamed"}

def codes(row):
    return {c for _,c in check({"renames":[row]})}

class GuardTest(unittest.TestCase):
    def variant(self,**kw):
        r=copy.deepcopy(CLEAN); r.update(kw); return r
    def test_clean(self): self.assertEqual(codes(CLEAN),set())
    def test_pending_state(self): self.assertEqual(codes(self.variant(state="pending")),set())
    def test_no_actor(self):
        r=self.variant(); del r["actor"]
        self.assertIn("RENAME_WITHOUT_ACTOR",codes(r))
    def test_no_scope(self):
        r=self.variant(); del r["scope"]
        self.assertIn("RENAME_WITHOUT_SCOPE",codes(r))
    def test_wildcard_scope(self):
        self.assertIn("RENAME_SCOPE_NOT_EXPLICIT",codes(self.variant(scope="*")))
    def test_partial_wildcard_scope(self):
        self.assertIn("RENAME_SCOPE_NOT_EXPLICIT",codes(self.variant(scope="studio:*")))
    def test_no_old_name(self):
        r=self.variant(); del r["old_name"]
        self.assertIn("RENAME_WITHOUT_OLD_NAME",codes(r))
    def test_pattern_old_name(self):
        self.assertIn("RENAME_OLD_NAME_NOT_EXPLICIT",codes(self.variant(old_name="*.md")))
    def test_no_new_name(self):
        r=self.variant(); del r["new_name"]
        self.assertIn("RENAME_WITHOUT_NEW_NAME",codes(r))
    def test_pattern_new_name(self):
        self.assertIn("RENAME_NEW_NAME_NOT_EXPLICIT",codes(self.variant(new_name="NEW-?.md")))
    def test_old_equals_new(self):
        self.assertIn("RENAME_OLD_EQUALS_NEW",codes(self.variant(new_name="OLD-NOTE.md")))
    def test_missing_timestamp(self):
        r=self.variant(); del r["renamed_at"]
        self.assertIn("MISSING_TIMESTAMP",codes(r))
    def test_naive_timestamp(self):
        self.assertIn("INVALID_TIMESTAMP",codes(self.variant(renamed_at="2026-12-28T15:10:00")))
    def test_bad_timestamp(self):
        self.assertIn("INVALID_TIMESTAMP",codes(self.variant(renamed_at="yesterday")))
    def test_no_state(self):
        r=self.variant(); del r["state"]
        self.assertIn("RENAME_WITHOUT_STATE",codes(r))
    def test_undeclared_state(self):
        self.assertIn("RENAME_STATE_NOT_DECLARED",codes(self.variant(state="done")))
    def test_secret_field_nested(self):
        self.assertIn("SECRET_LITERAL",codes(self.variant(meta={"api-key":"planted-value-123"})))
    def test_secret_bearer_in_note(self):
        self.assertIn("SECRET_LITERAL",codes(self.variant(note="Bearer plantedvalue123")))
    def test_secret_placeholder_allowed(self):
        self.assertEqual(codes(self.variant(token="<redacted>")),set())
    def test_empty(self):
        self.assertEqual({c for _,c in check({"renames":[]})},{"RENAME_RECEIPT_EMPTY"})
    def test_cli_exit_codes(self):
        guard=str(Path(__file__).parent/"knowledge_rename_receipt_guard.py")
        with tempfile.TemporaryDirectory() as d:
            clean=Path(d)/"clean.json"; clean.write_text(json.dumps({"renames":[CLEAN]}))
            planted=Path(d)/"planted.json"
            planted.write_text(json.dumps({"renames":[{"scope":"*"}]}))
            self.assertEqual(subprocess.run([sys.executable,guard,str(clean)],
                capture_output=True,text=True).returncode,0)
            r=subprocess.run([sys.executable,guard,str(planted)],
                capture_output=True,text=True)
            self.assertEqual(r.returncode,1)
            self.assertEqual(subprocess.run([sys.executable,guard,str(Path(d)/"absent.json")],
                capture_output=True,text=True).returncode,2)

if __name__=="__main__": unittest.main()
