import json, os, subprocess, sys, tempfile, unittest
HERE = os.path.dirname(os.path.abspath(__file__))
GUARD = os.path.join(HERE, "guard.py")
MB = 1024 * 1024

def run(content, binary=False):
    with tempfile.TemporaryDirectory() as d:
        p = os.path.join(d, "inv.json")
        with open(p, "wb" if binary else "w") as f:
            f.write(content)
        r = subprocess.run([sys.executable, GUARD, p], capture_output=True, text=True)
        return r.returncode, [json.loads(x) for x in r.stdout.splitlines() if x], r.stdout

def inv(entries):
    return json.dumps({"files": entries})

class Guard(unittest.TestCase):
    def test_clean_and_bare_list(self):
        self.assertEqual(run(inv([{"name": "A.md", "size": 1}]))[0], 0)
        self.assertEqual(run(json.dumps([{"name": "A.md", "size": 1}]))[0], 0)
    def test_exact_limits_pass(self):
        self.assertEqual(run(inv([{"name": "A.bin", "size": 20 * MB}]))[0], 0)
        self.assertEqual(run(inv([{"name": f"f{i}", "size": 20 * MB} for i in range(10)]))[0], 0)
    def test_file_over_fails_no_echo(self):
        code, rows, out = run(inv([{"name": "secret.bin", "size": 20 * MB + 1}]))
        self.assertEqual(code, 1)
        self.assertEqual(rows[0]["violations"][0]["code"], "FILE_TOO_LARGE")
        self.assertNotIn("secret", out)
    def test_total_over_fails(self):
        entries = [{"name": f"f{i}", "size": 20 * MB} for i in range(10)] + [{"name": "x", "size": 1}]
        code, rows, _ = run(inv(entries))
        self.assertEqual([v["code"] for v in rows[0]["violations"]], ["TOTAL_TOO_LARGE"])
        self.assertEqual(code, 1)
    def test_duplicate_case_insensitive(self):
        code, rows, _ = run(inv([{"name": "A.md", "size": 1}, {"name": "a.MD", "size": 2}]))
        self.assertEqual(code, 1)
        self.assertEqual(rows[0]["violations"][0]["code"], "DUPLICATE_NAME")
    def test_over_200_files_never_violation(self):
        code, rows, _ = run(inv([{"name": f"f{i}.md", "size": 10} for i in range(201)]))
        self.assertEqual((code, rows[0]["files"]), (0, 201))
    def test_fail_closed(self):
        for content, binary, err in [("", False, "EMPTY_FILE"), ("{bad", False, "INVALID_JSON"),
                                     (b"\xff\xfe", True, "NON_UTF8"),
                                     (inv([{"name": "A", "size": -1}]), False, "INVALID_SCHEMA"),
                                     (inv([{"name": "A", "size": True}]), False, "INVALID_SCHEMA")]:
            code, rows, _ = run(content, binary)
            self.assertEqual((code, rows[0]["error"]), (2, err))
    def test_missing_no_args_batch(self):
        r = subprocess.run([sys.executable, GUARD, "/nonexistent/x.json"], capture_output=True, text=True)
        self.assertEqual(r.returncode, 2)
        r = subprocess.run([sys.executable, GUARD], capture_output=True, text=True)
        self.assertEqual(r.returncode, 2)
        with tempfile.TemporaryDirectory() as d:
            bad = os.path.join(d, "bad.json")
            open(bad, "w").write(inv([{"name": "A", "size": 20 * MB + 1}]))
            r = subprocess.run([sys.executable, GUARD, bad, os.path.join(d, "missing.json")],
                               capture_output=True, text=True)
            self.assertEqual(r.returncode, 2)

if __name__ == "__main__":
    unittest.main()
