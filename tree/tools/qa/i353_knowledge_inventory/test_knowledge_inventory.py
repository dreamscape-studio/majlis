import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from knowledge_inventory import InvalidInput, audit

MB = 1024 * 1024
HERE = Path(__file__).parent


class AuditTests(unittest.TestCase):
    def test_clean(self):
        r = audit([{"name": "a.md", "size": 10}, {"name": "b.md", "size": 20}])
        self.assertTrue(r["ok"])
        self.assertEqual(r["count"], 2)
        self.assertEqual(r["total_bytes"], 30)

    def test_duplicates(self):
        r = audit([{"name": "a.md", "size": 1}, {"name": "a.md", "size": 2}])
        self.assertFalse(r["ok"])
        self.assertEqual(r["duplicates"], [{"name": "a.md", "count": 2}])

    def test_oversized_file(self):
        r = audit([{"name": "big.zip", "size": 20 * MB + 1}])
        self.assertFalse(r["ok"])
        self.assertEqual(r["oversized_count"], 1)

    def test_exactly_at_file_limit_is_ok(self):
        r = audit([{"name": "edge.zip", "size": 20 * MB}])
        self.assertTrue(r["ok"])

    def test_over_total(self):
        items = [{"name": f"f{i}.bin", "size": 20 * MB} for i in range(11)]
        r = audit(items)
        self.assertFalse(r["ok"])
        self.assertTrue(r["over_total"])
        self.assertEqual(r["oversized_count"], 0)

    def test_exactly_at_total_limit_is_ok(self):
        items = [{"name": f"f{i}.bin", "size": 20 * MB} for i in range(10)]
        self.assertTrue(audit(items)["ok"])

    def test_wrapped_shapes(self):
        item = {"name": "a.md", "sizeBytes": 5}
        for data in ({"items": [item]}, {"files": [item]},
                     {"knowledge": {"items": [item]}}):
            self.assertTrue(audit(data)["ok"])

    def test_alternate_keys(self):
        self.assertTrue(audit([{"filename": "a.md", "bytes": 5}])["ok"])

    def test_empty_rejected(self):
        with self.assertRaises(InvalidInput):
            audit([])

    def test_bad_items_rejected(self):
        bad = [
            [{"size": 1}],
            [{"name": " ", "size": 1}],
            [{"name": "a.md"}],
            [{"name": "a.md", "size": True}],
            [{"name": "a.md", "size": 1.5}],
            [{"name": "a.md", "size": "10"}],
            [{"name": "a.md", "size": -1}],
            ["a.md"],
            {"nope": []},
        ]
        for data in bad:
            with self.assertRaises(InvalidInput, msg=str(data)):
                audit(data)

    def test_custom_limits(self):
        r = audit([{"name": "a", "size": 11}], max_file=10, max_total=100)
        self.assertFalse(r["ok"])
        with self.assertRaises(InvalidInput):
            audit([{"name": "a", "size": 1}], max_file=0)

    def test_cli_exit_codes(self):
        cases = [
            ([{"name": "a", "size": 1}], 0),
            ([{"name": "a", "size": 1}, {"name": "a", "size": 1}], 1),
            ([{"name": "a", "size": "x"}], 2),
        ]
        for data, expected in cases:
            with tempfile.NamedTemporaryFile(
                    "w", suffix=".json", delete=False) as fh:
                json.dump(data, fh)
                path = fh.name
            proc = subprocess.run(
                [sys.executable, str(HERE / "knowledge_inventory.py"), path],
                capture_output=True, text=True)
            self.assertEqual(proc.returncode, expected, proc.stdout + proc.stderr)
            self.assertIn("ok", json.loads(proc.stdout))


if __name__ == "__main__":
    unittest.main()
