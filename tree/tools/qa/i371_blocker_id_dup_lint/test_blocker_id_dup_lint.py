import json
import subprocess
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
TOOL = HERE / "blocker_id_dup_lint.py"


def run(payload):
    raw = payload if isinstance(payload, str) else json.dumps(payload)
    p = subprocess.run([sys.executable, str(TOOL), "-"], input=raw,
                       capture_output=True, text=True)
    return p.returncode, json.loads(p.stdout)


class TestBlockerIdDupLint(unittest.TestCase):
    def test_clean_list_passes(self):
        code, out = run([{"id": "B-1"}, {"id": "B-2"}])
        self.assertEqual(code, 0)
        self.assertEqual(out["verdict"], "PASS")
        self.assertEqual(out["unique_id_count"], 2)

    def test_blockers_object_passes(self):
        code, out = run({"blockers": [{"id": "B-1"}]})
        self.assertEqual((code, out["verdict"]), (0, "PASS"))

    def test_duplicate_id_fails_with_indexes(self):
        code, out = run([{"id": "B-1"}, {"id": "B-2"}, {"id": "B-1"}])
        self.assertEqual(code, 1)
        self.assertEqual(out["violations"],
                         [{"code": "DUPLICATE_ID", "count": 2,
                           "id": "B-1", "indexes": [0, 2]}])

    def test_duplicate_after_strip(self):
        code, out = run([{"id": " B-1 "}, {"id": "B-1"}])
        self.assertEqual(code, 1)
        self.assertEqual(out["violations"][0]["code"], "DUPLICATE_ID")

    def test_case_sensitive_ids_pass(self):
        code, out = run([{"id": "B-1"}, {"id": "b-1"}])
        self.assertEqual((code, out["verdict"]), (0, "PASS"))

    def test_missing_id_fails(self):
        code, out = run([{"id": "B-1"}, {"owner": "Leader"}])
        self.assertEqual(code, 1)
        self.assertEqual(out["violations"],
                         [{"code": "MISSING_ID", "index": 1}])

    def test_blank_and_nonstring_id_fail(self):
        code, out = run([{"id": "  "}, {"id": 7}, {"id": None}])
        self.assertEqual(code, 1)
        self.assertEqual([v["code"] for v in out["violations"]],
                         ["MISSING_ID"] * 3)

    def test_missing_and_duplicate_together(self):
        code, out = run([{"id": "B-1"}, {}, {"id": "B-1"}])
        self.assertEqual(code, 1)
        self.assertEqual([v["code"] for v in out["violations"]],
                         ["MISSING_ID", "DUPLICATE_ID"])

    def test_empty_list_is_error(self):
        code, out = run([])
        self.assertEqual((code, out["verdict"]), (2, "ERROR"))

    def test_malformed_json_is_error(self):
        code, out = run("{not json")
        self.assertEqual((code, out["verdict"]), (2, "ERROR"))

    def test_non_object_entry_is_error(self):
        code, out = run([{"id": "B-1"}, "B-2"])
        self.assertEqual((code, out["verdict"]), (2, "ERROR"))

    def test_top_level_scalar_is_error(self):
        code, out = run("42")
        self.assertEqual((code, out["verdict"]), (2, "ERROR"))


if __name__ == "__main__":
    unittest.main()
