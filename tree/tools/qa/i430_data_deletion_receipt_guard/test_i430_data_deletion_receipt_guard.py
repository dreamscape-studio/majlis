import json, os, subprocess, sys, tempfile, unittest
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from i430_data_deletion_receipt_guard import check_receipt, receipts_of

CLEAN = {"actor": "retention-job", "scope": "user:42/chat-history",
         "timestamp": "2026-12-28T12:00:00+02:00", "completion_status": "completed"}
HERE = os.path.dirname(os.path.abspath(__file__))
GUARD = os.path.join(HERE, "i430_data_deletion_receipt_guard.py")

def run_cli(path):
    return subprocess.run([sys.executable, GUARD, path], capture_output=True, text=True)

class TestReceipt(unittest.TestCase):
    def test_clean(self): self.assertEqual(check_receipt(dict(CLEAN)), [])
    def test_zulu_ok(self): self.assertEqual(check_receipt({**CLEAN, "timestamp": "2026-12-28T10:00:00Z"}), [])
    def test_aliases_ok(self):
        r = {"performed_by": "job", "deletion_scope": "x", "deleted_at": "2026-12-28T10:00:00+00:00", "status": "done"}
        self.assertEqual(check_receipt(r), [])
    def test_missing_actor(self): self.assertIn("MISSING_ACTOR", check_receipt({k: v for k, v in CLEAN.items() if k != "actor"}))
    def test_blank_actor(self): self.assertIn("MISSING_ACTOR", check_receipt({**CLEAN, "actor": "  "}))
    def test_missing_scope(self): self.assertIn("MISSING_SCOPE", check_receipt({k: v for k, v in CLEAN.items() if k != "scope"}))
    def test_blank_scope(self): self.assertIn("MISSING_SCOPE", check_receipt({**CLEAN, "scope": ""}))
    def test_missing_timestamp(self): self.assertIn("MISSING_TIMESTAMP", check_receipt({k: v for k, v in CLEAN.items() if k != "timestamp"}))
    def test_invalid_timestamp(self): self.assertIn("INVALID_TIMESTAMP", check_receipt({**CLEAN, "timestamp": "yesterday"}))
    def test_naive_timestamp_rejected(self): self.assertIn("MISSING_TIMEZONE", check_receipt({**CLEAN, "timestamp": "2026-12-28T12:00:00"}))
    def test_missing_status(self): self.assertIn("MISSING_COMPLETION_STATUS", check_receipt({k: v for k, v in CLEAN.items() if k != "completion_status"}))
    def test_pending_status_rejected(self): self.assertIn("INCOMPLETE_STATUS", check_receipt({**CLEAN, "completion_status": "pending"}))
    def test_failed_status_rejected(self): self.assertIn("INCOMPLETE_STATUS", check_receipt({**CLEAN, "completion_status": "failed"}))
    def test_non_dict(self): self.assertEqual(check_receipt("x"), ["INVALID_STRUCTURE"])
    def test_secret_literal(self): self.assertIn("SECRET_LITERAL", check_receipt({**CLEAN, "api_key": "live-value-123"}))
    def test_receipts_wrapper(self): self.assertEqual(receipts_of({"receipts": [CLEAN]}), [CLEAN])

class TestCli(unittest.TestCase):
    def test_clean_sample_exit0(self):
        r = run_cli(os.path.join(HERE, "samples", "clean.json")); self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
    def test_planted_sample_exit1(self):
        r = run_cli(os.path.join(HERE, "samples", "planted.json")); self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
    def test_missing_file_exit2(self):
        r = run_cli(os.path.join(HERE, "samples", "nope.json")); self.assertEqual(r.returncode, 2)
    def test_empty_list_exit1(self):
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as f:
            json.dump([], f); path = f.name
        try:
            r = run_cli(path); self.assertEqual(r.returncode, 1); self.assertIn("EMPTY_RECEIPTS", r.stdout)
        finally:
            os.unlink(path)

if __name__ == "__main__":
    unittest.main()
