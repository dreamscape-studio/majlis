import json,subprocess,sys,tempfile,unittest,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).parent))
from message_edit_history_guard import check
CLEAN={"edits":[{"message_id":"m1","previous_version":"hello","actor":"u1","edited_at":"2026-12-28T10:00:00Z"},{"message_id":"m1","previous_version":"hello world","actor":"u1","edited_at":"2026-12-28T10:05:00Z"}]}
class T(unittest.TestCase):
    def test_clean(self): self.assertEqual(check(CLEAN),[])
    def test_no_previous(self):
        d={"edits":[{"message_id":"m1","actor":"u1","edited_at":"2026-12-28T10:00:00Z"}]}
        self.assertIn("EDIT_WITHOUT_PREVIOUS_VERSION",check(d))
    def test_empty_previous(self):
        d={"edits":[{"message_id":"m1","previous_version":"  ","actor":"u1","edited_at":1}]}
        self.assertIn("EDIT_WITHOUT_PREVIOUS_VERSION",check(d))
    def test_no_actor(self):
        d={"edits":[{"message_id":"m1","previous_version":"x","edited_at":1}]}
        self.assertIn("EDIT_WITHOUT_ACTOR",check(d))
    def test_no_timestamp(self):
        d={"edits":[{"message_id":"m1","previous_version":"x","actor":"u1"}]}
        self.assertIn("EDIT_WITHOUT_TIMESTAMP",check(d))
    def test_bad_timestamp(self):
        d={"edits":[{"message_id":"m1","previous_version":"x","actor":"u1","edited_at":"soon"}]}
        self.assertIn("EDIT_WITHOUT_TIMESTAMP",check(d))
    def test_regressed(self):
        d={"edits":[{"message_id":"m1","previous_version":"a","actor":"u1","edited_at":"2026-12-28T10:05:00Z"},{"message_id":"m1","previous_version":"b","actor":"u1","edited_at":"2026-12-28T10:00:00Z"}]}
        self.assertIn("EDIT_TIMESTAMP_REGRESSED",check(d))
    def test_other_message_not_regressed(self):
        d={"edits":[{"message_id":"m1","previous_version":"a","actor":"u1","edited_at":200},{"message_id":"m2","previous_version":"b","actor":"u2","edited_at":100}]}
        self.assertEqual(check(d),[])
    def test_empty_log(self): self.assertIn("EDIT_LOG_EMPTY",check({"edits":[]}))
    def test_secret_not_echoed(self):
        d={"edits":[{"message_id":"m1","previous_version":"x","actor":"u1","edited_at":1,"note":"token: PLANTEDVALUE123"}]}
        self.assertIn("SECRET_LITERAL_IN_EDIT_LOG",check(d))
    def test_secret_json_field(self):
        d={"edits":[{"message_id":"m1","previous_version":"x","actor":"u1","edited_at":1,"token":"PLANTEDVALUE123"}]}
        self.assertIn("SECRET_LITERAL_IN_EDIT_LOG",check(d))
    def test_placeholder_ok(self):
        d={"edits":[{"message_id":"m1","previous_version":"x","actor":"u1","edited_at":1,"note":"token: <redacted>"}]}
        self.assertEqual(check(d),[])
    def test_cli_missing(self):
        r=subprocess.run([sys.executable,str(pathlib.Path(__file__).parent/"message_edit_history_guard.py"),"/nonexistent/x.json"],capture_output=True,text=True)
        self.assertEqual(r.returncode,2)
if __name__=="__main__": unittest.main()
