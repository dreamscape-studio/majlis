import json, subprocess, sys, tempfile, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from restore_receipt_guard import validate

CLEAN = {"actor": "ops@majlis", "scope": "majlis/room-42/messages",
         "timestamp": "2026-12-28T15:00:00+02:00", "source": "backup"}

class ValidateTests(unittest.TestCase):
    def test_clean(self): self.assertEqual(validate(dict(CLEAN)), [])
    def test_restored_at_alias_and_z(self):
        r = dict(CLEAN); r.pop("timestamp"); r["restored_at"] = "2026-12-28T13:00:00Z"
        self.assertEqual(validate(r), [])
    def test_missing_actor(self):
        r = dict(CLEAN); r.pop("actor"); self.assertIn("RESTORE_WITHOUT_ACTOR", validate(r))
    def test_blank_actor(self):
        self.assertIn("RESTORE_WITHOUT_ACTOR", validate(dict(CLEAN, actor="  ")))
    def test_missing_scope(self):
        r = dict(CLEAN); r.pop("scope"); self.assertIn("RESTORE_WITHOUT_SCOPE", validate(r))
    def test_wildcard_scope(self):
        self.assertIn("RESTORE_SCOPE_NOT_EXPLICIT", validate(dict(CLEAN, scope="all")))
    def test_missing_timestamp(self):
        r = dict(CLEAN); r.pop("timestamp"); self.assertIn("MISSING_TIMESTAMP", validate(r))
    def test_naive_timestamp(self):
        self.assertIn("TIMESTAMP_WITHOUT_TIMEZONE",
                      validate(dict(CLEAN, timestamp="2026-12-28T15:00:00")))
    def test_invalid_timestamp(self):
        self.assertIn("INVALID_TIMESTAMP", validate(dict(CLEAN, timestamp="yesterday")))
    def test_missing_source(self):
        r = dict(CLEAN); r.pop("source"); self.assertIn("RESTORE_WITHOUT_SOURCE", validate(r))
    def test_undeclared_source(self):
        self.assertIn("RESTORE_SOURCE_NOT_DECLARED", validate(dict(CLEAN, source="usb-stick")))
    def test_declared_sources(self):
        for s in ("backup", "snapshot", "archive", "replica", "export"):
            self.assertEqual(validate(dict(CLEAN, source=s)), [], s)
    def test_named_secret_nested(self):
        r = dict(CLEAN, meta={"token": "live-value-123"})
        self.assertIn("PLAINTEXT_SECRET_IN_RECORD", validate(r))
    def test_secret_placeholder_exempt(self):
        self.assertEqual(validate(dict(CLEAN, token="<redacted>")), [])
    def test_bearer_pattern(self):
        r = dict(CLEAN, note="Authorization: Bearer abcdefgh1234")
        self.assertIn("PLAINTEXT_SECRET_IN_RECORD", validate(r))
    def test_not_object(self): self.assertEqual(validate([1]), ["RECEIPT_NOT_OBJECT"])

class CliTests(unittest.TestCase):
    def run_cli(self, *args):
        return subprocess.run([sys.executable, str(Path(__file__).parent / "restore_receipt_guard.py"), *args],
                              capture_output=True, text=True)
    def test_clean_exit0(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "r.json"; p.write_text(json.dumps(CLEAN))
            self.assertEqual(self.run_cli(str(p)).returncode, 0)
    def test_planted_exit1(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "r.json"; p.write_text(json.dumps({"source": "usb-stick"}))
            out = self.run_cli(str(p))
            self.assertEqual(out.returncode, 1)
            self.assertIn("RESTORE_SOURCE_NOT_DECLARED", out.stdout)
    def test_absent_exit2(self):
        self.assertEqual(self.run_cli("/nonexistent/r.json").returncode, 2)
    def test_malformed_exit2(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "r.json"; p.write_text("{nope")
            self.assertEqual(self.run_cli(str(p)).returncode, 2)

if __name__ == "__main__":
    unittest.main()
