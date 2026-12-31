import json, os, subprocess, sys, tempfile, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from guard import check, FILE_LIMIT, TOTAL_LIMIT, WARN_TOTAL

MiB = 1024 * 1024
class CheckTests(unittest.TestCase):
    def test_clean(self):
        p, t = check([{"name": "a.md", "bytes": 10}, {"name": "b.md", "bytes": 20}])
        self.assertEqual(p, []); self.assertEqual(t, 30)
    def test_file_exactly_at_limit_ok(self):
        p, _ = check([{"name": "a", "bytes": FILE_LIMIT}]); self.assertEqual(p, [])
    def test_file_over_limit(self):
        p, _ = check([{"name": "a", "bytes": FILE_LIMIT + 1}])
        self.assertTrue(any(x.startswith("FILE_TOO_LARGE") for x in p))
    def test_total_at_90_percent_fails(self):
        files = [{"name": f"f{i}", "bytes": 20 * MiB} for i in range(9)]
        p, t = check(files); self.assertEqual(t, WARN_TOTAL)
        self.assertTrue(any(x.startswith("APPROACHING_TOTAL_LIMIT") for x in p))
    def test_total_just_below_90_ok(self):
        files = [{"name": f"f{i}", "bytes": 20 * MiB} for i in range(8)] + [{"name": "x", "bytes": WARN_TOTAL - 8 * 20 * MiB - 1}]
        p, _ = check(files); self.assertEqual(p, [])
    def test_total_over_limit(self):
        files = [{"name": f"f{i}", "bytes": 20 * MiB} for i in range(11)]
        p, _ = check(files); self.assertTrue(any(x.startswith("TOTAL_OVER_LIMIT") for x in p))
    def test_duplicate_casefold_strip(self):
        p, _ = check([{"name": " Notes.md ", "bytes": 1}, {"name": "notes.MD", "bytes": 1}])
        self.assertTrue(any(x.startswith("DUPLICATE_NAME") for x in p))
    def test_duplicate_nfc(self):
        p, _ = check([{"name": "cafe\u0301.md", "bytes": 1}, {"name": "caf\u00e9.md", "bytes": 1}])
        self.assertTrue(any(x.startswith("DUPLICATE_NAME") for x in p))
    def test_over_200_files_not_a_violation(self):
        p, _ = check([{"name": f"f{i}.md", "bytes": 1} for i in range(500)])
        self.assertEqual(p, [])
    def test_malformed_entries(self):
        for bad in ([{"bytes": 1}], [{"name": " ", "bytes": 1}], [{"name": "a"}],
                    [{"name": "a", "bytes": -1}], [{"name": "a", "bytes": True}],
                    [{"name": "a", "bytes": 1.5}], ["nope"]):
            p, _ = check(bad); self.assertTrue(p, bad)
    def test_empty_inventory(self):
        self.assertEqual(check([]), ([], 0))

class CliTests(unittest.TestCase):
    def run_cli(self, payload):
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as fh:
            fh.write(payload); path = fh.name
        try:
            guard = os.path.join(os.path.dirname(__file__), "..", "guard.py")
            r = subprocess.run([sys.executable, guard, path], capture_output=True, text=True)
            return r.returncode, r.stdout + r.stderr
        finally:
            os.unlink(path)
    def test_cli_pass(self):
        rc, out = self.run_cli(json.dumps({"files": [{"name": "a.md", "bytes": 5}]}))
        self.assertEqual(rc, 0); self.assertIn("PASS", out)
    def test_cli_fail(self):
        rc, out = self.run_cli(json.dumps([{"name": "a", "bytes": FILE_LIMIT + 1}]))
        self.assertEqual(rc, 1); self.assertIn("FILE_TOO_LARGE", out)
    def test_cli_invalid_json(self):
        rc, _ = self.run_cli("{nope"); self.assertEqual(rc, 2)
    def test_cli_wrong_shape(self):
        rc, _ = self.run_cli(json.dumps({"nope": 1})); self.assertEqual(rc, 2)
    def test_cli_deeply_nested_10000(self):
        rc, out = self.run_cli("[" * 10000 + "]" * 10000)
        self.assertEqual(rc, 2); self.assertIn("INVALID_INPUT", out)
        self.assertNotIn("Traceback", out)
    def test_cli_deeply_nested_100000(self):
        rc, out = self.run_cli('{"a":' * 100000 + "1" + "}" * 100000)
        self.assertEqual(rc, 2); self.assertIn("INVALID_INPUT", out)
        self.assertNotIn("Traceback", out)

if __name__ == "__main__":
    unittest.main()
