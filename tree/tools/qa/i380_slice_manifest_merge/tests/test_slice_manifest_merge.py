import json, subprocess, sys, tempfile, unittest
from pathlib import Path

TOOL = Path(__file__).resolve().parent.parent / "slice_manifest_merge.py"
A, B, C = "a" * 64, "b" * 64, "c" * 64

class Merge(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.root = Path(self.dir.name)
    def tearDown(self):
        self.dir.cleanup()
    def manifest(self, name, text):
        p = self.root / name
        if isinstance(text, bytes): p.write_bytes(text)
        else: p.write_text(text, encoding="utf-8")
        return str(p)
    def run_tool(self, *args):
        return subprocess.run([sys.executable, str(TOOL), *args],
                              capture_output=True, text=True)

    def test_disjoint_merge_sorted_exit0(self):
        m1 = self.manifest("s1", f"{B}  z/last.txt\n{A}  a/first.txt\n")
        m2 = self.manifest("s2", f"{C}  m/mid.txt\n")
        r = self.run_tool(m1, m2)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(r.stdout.splitlines(),
                         [f"{A}  a/first.txt", f"{C}  m/mid.txt", f"{B}  z/last.txt"])
    def test_identical_overlap_dedupes(self):
        m1 = self.manifest("s1", f"{A}  x.txt\n")
        m2 = self.manifest("s2", f"{A} *./x.txt\n")
        r = self.run_tool(m1, m2)
        self.assertEqual((r.returncode, r.stdout.strip()), (0, f"{A}  x.txt"))
    def test_conflict_exit1_no_stdout(self):
        m1 = self.manifest("s1", f"{A}  x.txt\n")
        m2 = self.manifest("s2", f"{B}  x.txt\n")
        r = self.run_tool(m1, m2)
        self.assertEqual(r.returncode, 1)
        self.assertEqual(r.stdout, "")
        self.assertIn("CONFLICT x.txt", r.stderr)
    def test_normalized_path_conflict(self):
        m1 = self.manifest("s1", f"{A}  a//b.txt\n")
        m2 = self.manifest("s2", f"{B}  ./a/./b.txt\n")
        self.assertEqual(self.run_tool(m1, m2).returncode, 1)
    def test_conflict_within_one_manifest(self):
        m1 = self.manifest("s1", f"{A}  x.txt\n{B}  x.txt\n")
        self.assertEqual(self.run_tool(m1).returncode, 1)
    def test_same_hash_different_paths_ok(self):
        m1 = self.manifest("s1", f"{A}  x.txt\n{A}  y.txt\n")
        self.assertEqual(self.run_tool(m1).returncode, 0)
    def test_uppercase_hash_normalized(self):
        m1 = self.manifest("s1", f"{'A'*64}  x.txt\n")
        r = self.run_tool(m1)
        self.assertEqual((r.returncode, r.stdout.strip()), (0, f"{A}  x.txt"))
    def test_path_with_spaces_and_crlf(self):
        m1 = self.manifest("s1", f"{A}  dir/my file.txt\r\n")
        r = self.run_tool(m1)
        self.assertEqual((r.returncode, r.stdout.strip()), (0, f"{A}  dir/my file.txt"))
    def test_blank_lines_ignored(self):
        m1 = self.manifest("s1", f"\n{A}  x.txt\n\n")
        self.assertEqual(self.run_tool(m1).returncode, 0)
    def test_short_hash_exit2(self):
        m1 = self.manifest("s1", f"{'a'*63}  x.txt\n")
        self.assertEqual(self.run_tool(m1).returncode, 2)
    def test_long_hash_exit2(self):
        m1 = self.manifest("s1", f"{'a'*65}  x.txt\n")
        self.assertEqual(self.run_tool(m1).returncode, 2)
    def test_nonhex_hash_exit2(self):
        m1 = self.manifest("s1", f"{'g'*64}  x.txt\n")
        self.assertEqual(self.run_tool(m1).returncode, 2)
    def test_missing_path_exit2(self):
        m1 = self.manifest("s1", f"{A}\n")
        self.assertEqual(self.run_tool(m1).returncode, 2)
    def test_absolute_path_exit2(self):
        m1 = self.manifest("s1", f"{A}  /etc/passwd\n")
        self.assertEqual(self.run_tool(m1).returncode, 2)
    def test_parent_escape_exit2(self):
        m1 = self.manifest("s1", f"{A}  ../outside.txt\n")
        self.assertEqual(self.run_tool(m1).returncode, 2)
    def test_embedded_parent_exit2(self):
        m1 = self.manifest("s1", f"{A}  a/../../outside.txt\n")
        self.assertEqual(self.run_tool(m1).returncode, 2)
    def test_backslash_path_exit2(self):
        m1 = self.manifest("s1", f"{A}  a\\b.txt\n")
        self.assertEqual(self.run_tool(m1).returncode, 2)
    def test_empty_manifest_exit2(self):
        m1 = self.manifest("s1", "\n\n")
        self.assertEqual(self.run_tool(m1).returncode, 2)
    def test_missing_file_exit2(self):
        self.assertEqual(self.run_tool(str(self.root / "nope")).returncode, 2)
    def test_non_utf8_exit2(self):
        m1 = self.manifest("s1", b"\xff\xfe\x00bad\n")
        self.assertEqual(self.run_tool(m1).returncode, 2)
    def test_no_args_exit2(self):
        self.assertEqual(self.run_tool().returncode, 2)
    def test_error_beats_conflict(self):
        m1 = self.manifest("s1", f"{A}  x.txt\n")
        m2 = self.manifest("s2", f"{B}  x.txt\nbad line\n")
        self.assertEqual(self.run_tool(m1, m2).returncode, 2)
    def test_out_written_only_on_success(self):
        m1 = self.manifest("s1", f"{A}  x.txt\n")
        m2 = self.manifest("s2", f"{B}  x.txt\n")
        out = self.root / "merged.txt"
        r = self.run_tool(m1, m2, "--out", str(out))
        self.assertEqual(r.returncode, 1)
        self.assertFalse(out.exists())
        r = self.run_tool(m1, "--out", str(out))
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(out.read_text().strip(), f"{A}  x.txt")
    def test_out_refuses_overwrite(self):
        m1 = self.manifest("s1", f"{A}  x.txt\n")
        out = self.root / "merged.txt"; out.write_text("keep\n")
        r = self.run_tool(m1, "--out", str(out))
        self.assertEqual(r.returncode, 2)
        self.assertEqual(out.read_text(), "keep\n")
    def test_json_format(self):
        m1 = self.manifest("s1", f"{A}  x.txt\n")
        m2 = self.manifest("s2", f"{B}  x.txt\n")
        r = self.run_tool(m1, m2, "--format", "json")
        d = json.loads(r.stdout)
        self.assertEqual(r.returncode, 1)
        self.assertFalse(d["ok"]); self.assertEqual(d["entries"], [])
        self.assertEqual(len(d["conflicts"]), 1)

if __name__ == "__main__":
    unittest.main()
