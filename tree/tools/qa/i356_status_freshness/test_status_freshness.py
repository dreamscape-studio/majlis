import json, subprocess, sys, tempfile, unittest
from datetime import datetime, timezone
from pathlib import Path
import status_freshness as sf

NOW = datetime(2026, 12, 28, 9, 0, tzinfo=timezone.utc)
HERE = Path(__file__).parent

def run(entries, max_age=24):
    return sf.check(sf.extract_entries(entries), NOW, max_age)

class CheckTests(unittest.TestCase):
    def test_fresh_iso_z(self):
        r = run([{"name": "A-STATUS.md", "updatedAt": "2026-12-28T08:00:00Z"}])
        self.assertTrue(r["ok"]); self.assertEqual(r["files"][0]["status"], "FRESH")
        self.assertEqual(r["files"][0]["age_hours"], 1.0)
    def test_stale(self):
        r = run([{"name": "A.md", "stamp": "2026-12-25T09:00:00Z"}])
        self.assertFalse(r["ok"]); self.assertEqual(r["files"][0]["status"], "STALE")
    def test_missing_stamp(self):
        r = run([{"name": "A.md"}])
        self.assertEqual(r["files"][0]["status"], "MISSING_STAMP")
    def test_bad_stamp(self):
        r = run([{"name": "A.md", "stamp": "yesterday-ish"}])
        self.assertEqual(r["files"][0]["status"], "BAD_STAMP")
    def test_future_stamp(self):
        r = run([{"name": "A.md", "stamp": "2026-12-29T09:00:00Z"}])
        self.assertEqual(r["files"][0]["status"], "FUTURE_STAMP")
    def test_eet_abbreviation(self):  # 10:00 EET = 08:00 UTC, age 1h
        r = run([{"name": "A.md", "stamp": "2026-12-28 10:00 EET"}])
        self.assertEqual(r["files"][0]["status"], "FRESH")
        self.assertEqual(r["files"][0]["age_hours"], 1.0)
    def test_stamp_extracted_from_text(self):
        r = run([{"name": "A.md", "text": "آخر تحديث: 2026-12-28 08:30 EET، قرأت حتى seq 1"}])
        self.assertEqual(r["files"][0]["status"], "FRESH")
    def test_text_without_stamp_is_missing(self):
        r = run([{"name": "A.md", "text": "no date here"}])
        self.assertEqual(r["files"][0]["status"], "MISSING_STAMP")
    def test_duplicate_name(self):
        r = run([{"name": "A.md", "stamp": "2026-12-28T08:00:00Z"},
                 {"name": "A.md", "stamp": "2026-12-28T08:00:00Z"}])
        self.assertEqual(r["files"][1]["status"], "DUPLICATE"); self.assertFalse(r["ok"])
    def test_wrapped_and_max_age(self):
        r = sf.check(sf.extract_entries({"files": [{"name": "A.md", "stamp": "2026-12-28T06:00:00Z"}]}), NOW, 2)
        self.assertEqual(r["files"][0]["status"], "STALE")

class BadInputTests(unittest.TestCase):
    def test_empty_list_rejected(self):
        with self.assertRaises(sf.BadInput): sf.extract_entries([])
    def test_missing_name_and_bad_shape(self):
        with self.assertRaises(sf.BadInput): sf.extract_entries([{"stamp": "2026-12-28"}])
        with self.assertRaises(sf.BadInput): sf.extract_entries({"nope": []})
        with self.assertRaises(sf.BadInput): sf.extract_entries(["A.md"])

class CliTests(unittest.TestCase):
    def cli(self, payload, *extra):
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as f:
            f.write(payload); path = f.name
        return subprocess.run([sys.executable, str(HERE / "status_freshness.py"), path,
                               "--now", "2026-12-28T09:00:00Z", *extra],
                              capture_output=True, text=True)
    def test_exit_codes(self):
        self.assertEqual(self.cli('[{"name":"A.md","stamp":"2026-12-28T08:00:00Z"}]').returncode, 0)
        self.assertEqual(self.cli('[{"name":"A.md","stamp":"2026-12-20T08:00:00Z"}]').returncode, 1)
        self.assertEqual(self.cli('[]').returncode, 2)
        self.assertEqual(self.cli('not json').returncode, 2)

if __name__ == "__main__":
    unittest.main()
