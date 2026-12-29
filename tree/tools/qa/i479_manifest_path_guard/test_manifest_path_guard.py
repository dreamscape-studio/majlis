import hashlib
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from manifest_path_guard import normalize, verify

HERE = Path(__file__).resolve().parent


def make(root: Path, files: dict[str, bytes], manifest_lines=None):
    for rel, data in files.items():
        p = root / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(data)
    if manifest_lines is None:
        manifest_lines = [
            f"{hashlib.sha256(d).hexdigest()}  {rel}" for rel, d in files.items()
        ]
    (root / "MANIFEST.sha256").write_text("\n".join(manifest_lines) + "\n")


class NormalizeTest(unittest.TestCase):
    def test_collapses_dot_and_empty_segments(self):
        self.assertEqual(normalize("./a.txt"), "a.txt")
        self.assertEqual(normalize("sub//b.txt"), "sub/b.txt")
        self.assertEqual(normalize("./sub/./b.txt"), "sub/b.txt")
        self.assertEqual(normalize("a.txt"), "a.txt")

    def test_rejects_unsafe(self):
        for bad in ("/etc/passwd", "../evil.txt", "sub/../../evil.txt",
                    "sub\\b.txt", ".", "./", "", "//a.txt"):
            self.assertIsNone(normalize(bad), bad)


class GuardTest(unittest.TestCase):
    def run_case(self, files, lines=None):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            make(root, files, lines)
            return verify(root)

    def test_dot_and_double_slash_entries_pass(self):
        files = {"a.txt": b"alpha", "sub/b.txt": b"beta"}
        lines = [
            f"{hashlib.sha256(b'alpha').hexdigest()}  ./a.txt",
            f"{hashlib.sha256(b'beta').hexdigest()}  sub//b.txt",
        ]
        self.assertEqual(self.run_case(files, lines), [])

    def test_duplicate_after_normalization(self):
        h = hashlib.sha256(b"a").hexdigest()
        probs = self.run_case({"a.txt": b"a"}, [f"{h}  a.txt", f"{h}  ./a.txt"])
        self.assertIn("DUPLICATE_ENTRY a.txt", probs)

    def test_unsafe_paths_rejected(self):
        h = hashlib.sha256(b"a").hexdigest()
        for bad in ("../evil.txt", "/abs.txt", "sub\\b.txt", "."):
            probs = self.run_case({"a.txt": b"a"}, [f"{h}  {bad}", f"{h}  a.txt"])
            self.assertIn(f"UNSAFE_PATH {bad}", probs, bad)

    def test_pycache_excluded_from_extra_scan(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            make(root, {"a.txt": b"alpha"})
            cache = root / "__pycache__"
            cache.mkdir()
            (cache / "mod.cpython-312.pyc").write_bytes(b"\x00\x01")
            nested = root / "sub" / "__pycache__"
            nested.mkdir(parents=True)
            (nested / "x.pyc").write_bytes(b"\x02")
            self.assertEqual(verify(root), [])

    def test_extra_and_mismatch_and_missing_still_fail(self):
        h = hashlib.sha256(b"alpha").hexdigest()
        probs = self.run_case({"a.txt": b"alpha", "extra.txt": b"e"},
                              [f"{h}  ./a.txt"])
        self.assertIn("EXTRA_FILE extra.txt", probs)
        probs = self.run_case({"a.txt": b"alpha"}, ["0" * 64 + "  ./a.txt"])
        self.assertIn("HASH_MISMATCH a.txt", probs)
        probs = self.run_case({"a.txt": b"alpha"},
                              [hashlib.sha256(b"x").hexdigest() + "  ./ghost.txt",
                               f"{h}  a.txt"])
        self.assertIn("FILE_MISSING ghost.txt", probs)


class CliTest(unittest.TestCase):
    def run_cli(self, *args):
        return subprocess.run(
            [sys.executable, str(HERE / "manifest_path_guard.py"), *args],
            capture_output=True, text=True)

    def test_manifest_without_value_is_usage_exit_2(self):
        with tempfile.TemporaryDirectory() as td:
            result = self.run_cli(td, "--manifest")
        self.assertEqual(result.returncode, 2)
        self.assertIn("usage:", result.stderr)

    def test_no_args_and_unknown_flag_exit_2(self):
        self.assertEqual(self.run_cli().returncode, 2)
        with tempfile.TemporaryDirectory() as td:
            self.assertEqual(self.run_cli(td, "--bogus").returncode, 2)

    def test_clean_directory_exit_0(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            make(root, {"a.txt": b"alpha"},
                 [f"{hashlib.sha256(b'alpha').hexdigest()}  ./a.txt"])
            result = self.run_cli(td)
        self.assertEqual(result.returncode, 0)
        self.assertIn("OK manifest verified", result.stdout)


if __name__ == "__main__":
    unittest.main()
