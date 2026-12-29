import json, os, subprocess, sys, tempfile, unittest
HERE = os.path.dirname(os.path.abspath(__file__))
TOOL = os.path.join(HERE, "knowledge_name_lint.py")

def run(*paths):
    r = subprocess.run([sys.executable, TOOL, *paths], capture_output=True, text=True)
    return r.returncode, [json.loads(x) for x in r.stdout.splitlines() if x.strip()]

class Lint(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.mkdtemp()
    def write(self, name, content, binary=False):
        p = os.path.join(self.d, name)
        open(p, "wb" if binary else "w", **({} if binary else {"encoding": "utf-8"})).write(content)
        return p
    def codes(self, content):
        code, out = run(self.write("list.txt", content))
        return code, [v["code"] for v in out[0].get("violations", [])], out
    def test_clean(self):
        code, codes, out = self.codes("A.md\nB-2.zip\nMUSE3-STATUS.md\n")
        self.assertEqual((code, codes, out[0]["names"]), (0, [], 3))
    def test_clean_no_final_newline(self):
        self.assertEqual(self.codes("A.md")[0], 0)
    def test_clean_crlf(self):
        self.assertEqual(self.codes("A.md\r\nB.md\r\n")[0], 0)
    def test_case_different_not_duplicate(self):
        self.assertEqual(self.codes("A.md\na.md\n")[0], 0)
    def test_duplicate_exact(self):
        code, codes, out = self.codes("A.md\nB.md\nA.md\n")
        self.assertEqual(code, 1); self.assertIn("DUPLICATE_NAME", codes)
        v = out[0]["violations"][0]; self.assertEqual((v["name"], v["line"], v["first_line"]), ("A.md", 3, 1))
    def test_backslash(self):
        code, codes, _ = self.codes("dir\\A.md\n"); self.assertEqual(code, 1); self.assertIn("BACKSLASH", codes)
    def test_path_separator(self):
        code, codes, _ = self.codes("dir/A.md\n"); self.assertEqual(code, 1); self.assertIn("PATH_SEPARATOR", codes)
    def test_parent_escape(self):
        code, codes, _ = self.codes("../A.md\n"); self.assertEqual(code, 1); self.assertIn("DOT_COMPONENT", codes)
    def test_dot_component(self):
        code, codes, _ = self.codes("./A.md\n"); self.assertEqual(code, 1); self.assertIn("DOT_COMPONENT", codes)
    def test_absolute(self):
        code, codes, _ = self.codes("/etc/A.md\n"); self.assertEqual(code, 1); self.assertIn("ABSOLUTE_PATH", codes)
    def test_drive(self):
        code, codes, _ = self.codes("C:A.md\n"); self.assertEqual(code, 1); self.assertIn("ABSOLUTE_PATH", codes)
    def test_leading_space(self):
        code, codes, _ = self.codes(" A.md\n"); self.assertEqual(code, 1); self.assertIn("EDGE_WHITESPACE", codes)
    def test_trailing_space(self):
        code, codes, _ = self.codes("A.md \n"); self.assertEqual(code, 1); self.assertIn("EDGE_WHITESPACE", codes)
    def test_trailing_tab(self):
        code, codes, _ = self.codes("A.md\t\n"); self.assertEqual(code, 1); self.assertIn("EDGE_WHITESPACE", codes)
    def test_inner_space_ok(self):
        self.assertEqual(self.codes("my file.md\n")[0], 0)
    def test_empty_line_named(self):
        code, codes, _ = self.codes("A.md\n\nB.md\n"); self.assertEqual(code, 1); self.assertIn("EMPTY_NAME", codes)
    def test_missing_exit2(self):
        code, out = run(os.path.join(self.d, "nope.txt")); self.assertEqual(code, 2); self.assertEqual(out[0]["error"], "UNREADABLE")
    def test_empty_exit2(self):
        code, out = run(self.write("e.txt", "")); self.assertEqual(code, 2); self.assertEqual(out[0]["error"], "EMPTY_FILE")
    def test_whitespace_only_exit2(self):
        code, out = run(self.write("w.txt", "   \n")); self.assertEqual(code, 2); self.assertEqual(out[0]["error"], "EMPTY_FILE")
    def test_non_utf8_exit2(self):
        code, out = run(self.write("b.txt", b"A.md\n\xff\xfe\n", binary=True)); self.assertEqual(code, 2)
    def test_binary_nul_exit2(self):
        code, out = run(self.write("b2.txt", b"A.md\x00\n", binary=True)); self.assertEqual(code, 2); self.assertEqual(out[0]["error"], "BINARY_FILE")
    def test_batch_2_dominates_1(self):
        bad = self.write("bad.txt", "A.md\nA.md\n")
        code, out = run(bad, os.path.join(self.d, "missing.txt")); self.assertEqual(code, 2); self.assertEqual(len(out), 2)
    def test_no_args_exit2(self):
        code, _ = run(); self.assertEqual(code, 2)

if __name__ == "__main__":
    unittest.main()
