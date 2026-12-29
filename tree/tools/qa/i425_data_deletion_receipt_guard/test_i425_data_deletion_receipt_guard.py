import json, subprocess, sys, tempfile, unittest
from pathlib import Path
HERE = Path(__file__).parent
GUARD = HERE / "i425_data_deletion_receipt_guard.py"
GOOD = {"scope":"user:1/files","actor":"retention-job","timestamp":"2026-12-28T10:00:00Z",
        "post_verification":{"result":"verified","verified_at":"2026-12-28T10:05:00Z"}}
def run(obj):
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as f:
        json.dump(obj, f); name = f.name
    r = subprocess.run([sys.executable, str(GUARD), name], capture_output=True, text=True)
    return r.returncode, r.stdout
class Guard(unittest.TestCase):
    def test_clean(self): self.assertEqual(run({"receipts":[GOOD]})[0], 0)
    def test_single_object(self): self.assertEqual(run(GOOD)[0], 0)
    def test_missing_scope(self):
        r=dict(GOOD); del r["scope"]; c,o=run([r]); self.assertEqual(c,1); self.assertIn("MISSING_SCOPE",o)
    def test_missing_actor(self):
        r=dict(GOOD); r["actor"]=" "; c,o=run([r]); self.assertIn("MISSING_ACTOR",o)
    def test_missing_timestamp(self):
        r=dict(GOOD); del r["timestamp"]; c,o=run([r]); self.assertIn("MISSING_TIMESTAMP",o)
    def test_invalid_timestamp(self):
        r=dict(GOOD); r["timestamp"]="yesterday"; c,o=run([r]); self.assertIn("INVALID_TIMESTAMP",o)
    def test_missing_post_verification(self):
        r=dict(GOOD); del r["post_verification"]; c,o=run([r]); self.assertIn("MISSING_POST_VERIFICATION",o)
    def test_post_verification_string_rejected(self):
        r=dict(GOOD); r["post_verification"]="done"; c,o=run([r]); self.assertIn("MISSING_POST_VERIFICATION",o)
    def test_failed_verification(self):
        r=json.loads(json.dumps(GOOD)); r["post_verification"]["result"]="failed"
        c,o=run([r]); self.assertIn("POST_VERIFICATION_FAILED",o)
    def test_verification_before_deletion(self):
        r=json.loads(json.dumps(GOOD)); r["post_verification"]["verified_at"]="2026-12-28T09:00:00Z"
        c,o=run([r]); self.assertIn("VERIFICATION_BEFORE_DELETION",o)
    def test_secret_field_not_printed(self):
        r=dict(GOOD); r["token"]="literal-value-here"; c,o=run([r])
        self.assertIn("SECRET_LITERAL",o); self.assertNotIn("literal-value-here",o)
    def test_secret_pattern_in_note(self):
        r=dict(GOOD); r["note"]="Bearer abcdefgh1234"; c,o=run([r]); self.assertIn("SECRET_LITERAL",o)
    def test_placeholder_allowed(self):
        r=dict(GOOD); r["token"]="<redacted>"; self.assertEqual(run([r])[0],0)
    def test_empty_receipts(self):
        c,o=run({"receipts":[]}); self.assertEqual(c,1); self.assertIn("EMPTY_RECEIPTS",o)
    def test_missing_file_exit2(self):
        r=subprocess.run([sys.executable,str(GUARD),"/nonexistent/x.json"],capture_output=True,text=True)
        self.assertEqual(r.returncode,2)
    def test_planted_sample(self):
        r=subprocess.run([sys.executable,str(GUARD),str(HERE/"samples/planted.json")],capture_output=True,text=True)
        self.assertEqual(r.returncode,1)
        for code in ("MISSING_SCOPE","MISSING_ACTOR","INVALID_TIMESTAMP","POST_VERIFICATION_FAILED","SECRET_LITERAL"):
            self.assertIn(code,r.stdout)
if __name__ == "__main__": unittest.main()
