import json, os, subprocess, sys, tempfile, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from guard import FILE_LIMIT, TOTAL_LIMIT, WARN_TOTAL, check, extract

ROOT = os.path.join(os.path.dirname(__file__), "..")

def run_cli(raw):
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as fh:
        fh.write(raw); path = fh.name
    try:
        r = subprocess.run([sys.executable, os.path.join(ROOT, "guard.py"), path],
                           capture_output=True, text=True)
        return r.returncode, r.stdout + r.stderr
    finally:
        os.unlink(path)

class CheckTests(unittest.TestCase):
    def test_clean(self):
        p, t = check([{"name": "a.md", "bytes": 10}]); self.assertEqual((p, t), ([], 10))
    def test_file_exact_limit_passes(self):
        p, _ = check([{"name": "a.md", "bytes": FILE_LIMIT}]); self.assertEqual(p, [])
    def test_file_over_limit(self):
        p, _ = check([{"name": "a.md", "bytes": FILE_LIMIT + 1}])
        self.assertTrue(any(x.startswith("FILE_TOO_LARGE") for x in p))
    def test_total_approaching_at_90pct(self):
        files = [{"name": f"f{i}.md", "bytes": FILE_LIMIT} for i in range(9)]
        p, t = check(files); self.assertEqual(t, WARN_TOTAL)
        self.assertTrue(any(x.startswith("APPROACHING_TOTAL_LIMIT") for x in p))
    def test_total_over_limit(self):
        files = [{"name": f"f{i}.md", "bytes": FILE_LIMIT} for i in range(11)]
        p, _ = check(files); self.assertTrue(any(x.startswith("TOTAL_OVER_LIMIT") for x in p))
    def test_over_200_files_never_violation(self):
        p, _ = check([{"name": f"f{i}.md", "bytes": 1} for i in range(500)])
        self.assertEqual(p, [])
    def test_duplicate_casefold_strip(self):
        p, _ = check([{"name": "Notes.md", "bytes": 1}, {"name": " notes.MD ", "bytes": 1}])
        self.assertTrue(any(x.startswith("DUPLICATE_NAME") for x in p))
    def test_bool_bytes(self):
        p, _ = check([{"name": "a.md", "bytes": True}])
        self.assertTrue(any(x.startswith("MALFORMED_BYTES") for x in p))
    def test_negative_and_float_bytes(self):
        for bad in (-1, 1.5, "10", None):
            p, _ = check([{"name": "a.md", "bytes": bad}])
            self.assertTrue(any(x.startswith("MALFORMED_BYTES") for x in p), bad)
    def test_path_and_control_names(self):
        for bad in ("a/b.md", "a\\b.md", "a\x00b.md", "a\x7fb.md", "", "  ", "x" * 256):
            p, _ = check([{"name": bad, "bytes": 1}])
            self.assertTrue(any(x.startswith("MALFORMED_NAME") for x in p), repr(bad))
    def test_malformed_entry(self):
        p, _ = check(["nope", 42, None]); self.assertEqual(len(p), 3)

class ExtractTests(unittest.TestCase):
    def test_bare_list(self): self.assertEqual(extract([1]), [1])
    def test_files_and_entries_merged(self):
        self.assertEqual(extract({"files": [1], "entries": [2, 3]}), [1, 2, 3])
    def test_bad_shapes(self):
        for bad in ({"files": {}}, {"other": []}, 42, "x", None):
            self.assertIsNone(extract(bad), bad)

class CliTests(unittest.TestCase):
    def test_clean_example(self):
        r = subprocess.run([sys.executable, os.path.join(ROOT, "guard.py"),
                            os.path.join(ROOT, "examples/clean.json")],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 0); self.assertIn("PASS files=2 total_bytes=850789", r.stdout)
    def test_broken_example(self):
        r = subprocess.run([sys.executable, os.path.join(ROOT, "guard.py"),
                            os.path.join(ROOT, "examples/broken.json")],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 1); self.assertIn("DUPLICATE_NAME", r.stdout)
        self.assertIn("FILE_TOO_LARGE", r.stdout)
    def test_both_lists_checked(self):
        code, out = run_cli('{"files":[{"name":"a.md","bytes":1}],'
                            '"entries":[{"name":"b.md","bytes":1},{"name":"b.md","bytes":1}]}')
        self.assertEqual(code, 1); self.assertIn("DUPLICATE_NAME", out); self.assertIn("files=3", out)
    def test_duplicate_top_key(self):
        code, out = run_cli('{"files":[],"files":[{"name":"a.md","bytes":99999999}]}')
        self.assertEqual(code, 2); self.assertIn("duplicate JSON key", out); self.assertNotIn("Traceback", out)
    def test_duplicate_entry_key(self):
        code, out = run_cli('{"files":[{"name":"a.md","name":"b.md","bytes":1}]}')
        self.assertEqual(code, 2); self.assertIn("INVALID_INPUT", out); self.assertNotIn("Traceback", out)
    def test_deeply_nested(self):
        for raw in ("[" * 10000 + "]" * 10000, '{"a":' * 10000 + "1" + "}" * 10000):
            code, out = run_cli(raw)
            self.assertEqual(code, 2); self.assertIn("INVALID_INPUT", out); self.assertNotIn("Traceback", out)
    def test_invalid_json_and_missing_file(self):
        code, out = run_cli("{not json"); self.assertEqual(code, 2); self.assertIn("INVALID_INPUT", out)
        r = subprocess.run([sys.executable, os.path.join(ROOT, "guard.py"), "/nonexistent/x.json"],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 2); self.assertIn("INVALID_INPUT", r.stdout)

if __name__ == "__main__":
    unittest.main()
