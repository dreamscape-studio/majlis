import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).parent
MIB = 1024 * 1024
sys.path.insert(0, str(HERE))
from knowledge_inventory import BadInput, check, extract_items, parse_items


def run_cli(manifest_text, *extra):
    with tempfile.TemporaryDirectory() as d:
        p = Path(d) / "manifest.json"
        p.write_text(manifest_text, encoding="utf-8")
        r = subprocess.run(
            [sys.executable, str(HERE / "knowledge_inventory.py"), str(p), *extra],
            capture_output=True, text=True)
        return r.returncode, json.loads(r.stdout)


class CheckTests(unittest.TestCase):
    def test_clean(self):
        r = check([{"name": "a.md", "bytes": 10}, {"name": "b.md", "bytes": 20}])
        self.assertTrue(r["ok"])
        self.assertEqual(r["total_bytes"], 30)
        self.assertEqual(r["total_remaining_bytes"], 200 * MIB - 30)

    def test_duplicates(self):
        r = check([{"name": "a.md", "bytes": 1}] * 3 + [{"name": "b.md", "bytes": 1}])
        self.assertEqual(r["duplicates"], [{"name": "a.md", "count": 3}])
        self.assertIn("duplicate_names", r["violations"])

    def test_oversize_boundary(self):
        at = check([{"name": "a.bin", "bytes": 20 * MIB}])
        over = check([{"name": "a.bin", "bytes": 20 * MIB + 1}])
        self.assertTrue(at["ok"])
        self.assertEqual(len(over["oversize"]), 1)

    def test_total_over_limit(self):
        items = [{"name": f"f{i}.bin", "bytes": 20 * MIB} for i in range(11)]
        r = check(items)
        self.assertIn("total_over_limit", r["violations"])
        self.assertEqual(r["total_remaining_bytes"], -20 * MIB)

    def test_shapes(self):
        self.assertEqual(len(extract_items([{"name": "a", "bytes": 1}])), 1)
        self.assertEqual(len(extract_items({"items": []})), 0)
        self.assertEqual(len(extract_items({"files": []})), 0)
        self.assertEqual(len(extract_items({"knowledge": {"items": []}})), 0)

    def test_bad_items_fail_closed(self):
        for bad in ([{"bytes": 1}], [{"name": "", "bytes": 1}],
                    [{"name": "a"}], [{"name": "a", "bytes": -1}],
                    [{"name": "a", "bytes": 1.5}], [{"name": "a", "bytes": True}],
                    ["x"]):
            with self.assertRaises(BadInput):
                parse_items(bad)
        with self.assertRaises(BadInput):
            extract_items({"nope": []})
        with self.assertRaises(BadInput):
            extract_items(42)

    def test_size_alias(self):
        self.assertEqual(parse_items([{"name": "a", "size": 5}]),
                         [{"name": "a", "bytes": 5}])


class CliTests(unittest.TestCase):
    def test_cli_clean_exit0(self):
        rc, out = run_cli('[{"name": "a.md", "bytes": 10}]')
        self.assertEqual(rc, 0)
        self.assertTrue(out["ok"])

    def test_cli_violations_exit1(self):
        rc, out = run_cli(json.dumps({"items": [
            {"name": "a.bin", "bytes": 21 * MIB},
            {"name": "a.bin", "bytes": 1}]}))
        self.assertEqual(rc, 1)
        self.assertIn("duplicate_names", out["violations"])
        self.assertIn("oversize_files", out["violations"])

    def test_cli_bad_json_exit2(self):
        rc, out = run_cli("{not json")
        self.assertEqual(rc, 2)
        self.assertIn("error", out)

    def test_cli_custom_limits(self):
        rc, out = run_cli('[{"name": "a.bin", "bytes": 2048}]',
                          "--per-file-mib", "0.001", "--total-mib", "0.001")
        self.assertEqual(rc, 1)
        self.assertIn("oversize_files", out["violations"])


if __name__ == "__main__":
    unittest.main()
