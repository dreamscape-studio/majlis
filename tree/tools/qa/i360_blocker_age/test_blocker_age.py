import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
TOOL = HERE / "blocker_age.py"


def run(payload, *extra):
    with tempfile.TemporaryDirectory() as td:
        p = Path(td) / "blockers.json"
        if isinstance(payload, str):
            p.write_text(payload, encoding="utf-8")
        else:
            p.write_text(json.dumps(payload), encoding="utf-8")
        proc = subprocess.run(
            [sys.executable, str(TOOL), str(p),
             "--today", "2026-12-28", "--threshold-days", "7", *extra],
            capture_output=True, text=True)
    return proc.returncode, json.loads(proc.stdout)


class BlockerAgeTests(unittest.TestCase):
    def test_empty_list_ok(self):
        code, out = run([])
        self.assertEqual(code, 0)
        self.assertTrue(out["ok"])
        self.assertEqual(out["open_count"], 0)

    def test_young_blocker_ok_with_age(self):
        code, out = run([{"id": "I-1", "first_seen": "2026-12-25"}])
        self.assertEqual(code, 0)
        self.assertEqual(out["blockers"][0]["age_days"], 3)
        self.assertFalse(out["blockers"][0]["over_threshold"])

    def test_exactly_threshold_not_over(self):
        code, out = run([{"id": "I-1", "first_seen": "2026-12-21"}])
        self.assertEqual(code, 0)
        self.assertEqual(out["blockers"][0]["age_days"], 7)

    def test_over_threshold_flagged_exit1(self):
        code, out = run([{"id": "I-112", "first_seen": "2026-12-01",
                          "owner": "DreamScape"}])
        self.assertEqual(code, 1)
        self.assertEqual(out["over_threshold"], ["I-112"])
        self.assertEqual(out["blockers"][0]["age_days"], 27)

    def test_sorted_oldest_first_then_id(self):
        code, out = run([
            {"id": "B", "first_seen": "2026-12-20"},
            {"id": "A", "first_seen": "2026-12-20"},
            {"id": "C", "first_seen": "2026-12-01"},
        ])
        self.assertEqual([r["id"] for r in out["blockers"]],
                         ["C", "A", "B"])

    def test_closed_excluded_but_counted(self):
        code, out = run([
            {"id": "OLD", "first_seen": "2026-01-01", "status": "resolved"},
            {"id": "NEW", "first_seen": "2026-12-27"},
        ])
        self.assertEqual(code, 0)
        self.assertEqual(out["closed_count"], 1)
        self.assertEqual(out["open_count"], 1)

    def test_future_dated_flagged_exit1(self):
        code, out = run([{"id": "F", "first_seen": "2027-01-05"}])
        self.assertEqual(code, 1)
        self.assertEqual(out["future_dated"], ["F"])
        self.assertEqual(out["blockers"][0]["age_days"], -8)

    def test_same_day_age_zero(self):
        code, out = run([{"id": "T", "first_seen": "2026-12-28"}])
        self.assertEqual(code, 0)
        self.assertEqual(out["blockers"][0]["age_days"], 0)

    def test_top_level_object_rejected(self):
        code, out = run({"blockers": []})
        self.assertEqual(code, 2)
        self.assertIn("list", out["error"])

    def test_missing_first_seen_rejected(self):
        code, _ = run([{"id": "X"}])
        self.assertEqual(code, 2)

    def test_bad_calendar_date_rejected(self):
        code, _ = run([{"id": "X", "first_seen": "2026-02-30"}])
        self.assertEqual(code, 2)

    def test_datetime_string_rejected(self):
        code, _ = run([{"id": "X", "first_seen": "2026-12-01T00:00:00Z"}])
        self.assertEqual(code, 2)

    def test_duplicate_id_rejected(self):
        code, _ = run([{"id": "X", "first_seen": "2026-12-01"},
                       {"id": "X", "first_seen": "2026-12-02"}])
        self.assertEqual(code, 2)

    def test_duplicate_json_key_rejected(self):
        code, _ = run('[{"id": "X", "id": "Y", '
                      '"first_seen": "2026-12-01"}]')
        self.assertEqual(code, 2)

    def test_unknown_field_rejected(self):
        code, _ = run([{"id": "X", "first_seen": "2026-12-01",
                        "surprise": 1}])
        self.assertEqual(code, 2)

    def test_unknown_status_rejected(self):
        code, _ = run([{"id": "X", "first_seen": "2026-12-01",
                        "status": "pending"}])
        self.assertEqual(code, 2)

    def test_bool_id_rejected(self):
        code, _ = run([{"id": True, "first_seen": "2026-12-01"}])
        self.assertEqual(code, 2)

    def test_invalid_json_rejected(self):
        code, _ = run("[{")
        self.assertEqual(code, 2)

    def test_missing_file_rejected(self):
        proc = subprocess.run(
            [sys.executable, str(TOOL), "/nonexistent/blockers.json"],
            capture_output=True, text=True)
        self.assertEqual(proc.returncode, 2)

    def test_negative_threshold_rejected(self):
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "b.json"
            p.write_text("[]", encoding="utf-8")
            proc = subprocess.run(
                [sys.executable, str(TOOL), str(p),
                 "--threshold-days", "-1"],
                capture_output=True, text=True)
        self.assertEqual(proc.returncode, 2)


if __name__ == "__main__":
    unittest.main()
