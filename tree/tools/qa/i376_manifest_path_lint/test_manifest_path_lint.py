import json
import subprocess
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
TOOL = HERE / "manifest_path_lint.py"
H = "a" * 64
P = "tools/qa/i376_manifest_path_lint/"


def run(payload, prefix=P):
    args = [sys.executable, str(TOOL), "-"]
    if prefix is not None:
        args = [sys.executable, str(TOOL), "--prefix", prefix, "-"]
    p = subprocess.run(args, input=payload, capture_output=True, text=True)
    return p.returncode, json.loads(p.stdout)


class TestManifestPathLint(unittest.TestCase):
    def test_clean_manifest_passes(self):
        code, out = run(f"{H}  {P}a.py\n{H}  {P}b.py\n")
        self.assertEqual((code, out["verdict"], out["path_count"]), (0, "PASS", 2))

    def test_hash_size_name_form_passes(self):
        code, out = run(f"{H} 123 {P}a.py\n")
        self.assertEqual((code, out["verdict"]), (0, "PASS"))

    def test_bare_paths_pass(self):
        code, _ = run(f"{P}a.py\n{P}sub/b.py\n")
        self.assertEqual(code, 0)

    def test_prefix_without_trailing_slash(self):
        code, _ = run(f"{P}a.py\n", prefix=P.rstrip("/"))
        self.assertEqual(code, 0)

    def test_outside_prefix_fails(self):
        code, out = run(f"{P}a.py\ntools/qa/other/b.py\n")
        self.assertEqual(code, 1)
        self.assertEqual(out["violations"][0]["code"], "OUTSIDE_PREFIX")

    def test_sibling_prefix_name_fails(self):
        code, out = run("tools/qa/i376_manifest_path_lint2/a.py\n")
        self.assertEqual((code, out["violations"][0]["code"]),
                         (1, "OUTSIDE_PREFIX"))

    def test_parent_segment_fails(self):
        code, out = run(f"{P}../secret.py\n")
        self.assertEqual((code, out["violations"][0]["code"]),
                         (1, "PARENT_SEGMENT"))

    def test_absolute_path_fails(self):
        code, out = run("/etc/passwd\n")
        self.assertEqual((code, out["violations"][0]["code"]),
                         (1, "ABSOLUTE_PATH"))

    def test_duplicate_path_fails(self):
        code, out = run(f"{P}a.py\n{P}a.py\n")
        self.assertEqual(code, 1)
        self.assertEqual(out["violations"],
                         [{"code": "DUPLICATE_PATH", "count": 2,
                           "path": f"{P}a.py"}])

    def test_empty_is_error(self):
        code, out = run("\n")
        self.assertEqual((code, out["verdict"]), (2, "ERROR"))

    def test_malformed_line_is_error(self):
        code, out = run("not a manifest line here\n")
        self.assertEqual((code, out["verdict"]), (2, "ERROR"))

    def test_missing_prefix_is_error(self):
        code, out = run(f"{P}a.py\n", prefix=None)
        self.assertEqual((code, out["verdict"]), (2, "ERROR"))


if __name__ == "__main__":
    unittest.main()
