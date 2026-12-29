import hashlib
import tempfile
import unittest
from pathlib import Path

from manifest_verify_guard import verify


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


class GuardTest(unittest.TestCase):
    def run_case(self, files, lines=None):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            make(root, files, lines)
            return verify(root)

    def test_clean_passes(self):
        self.assertEqual(self.run_case({"a.txt": b"alpha", "sub/b.txt": b"beta"}), [])

    def test_wrong_hash_fails(self):
        lines = ["0" * 64 + "  a.txt"]
        self.assertIn("HASH_MISMATCH a.txt", self.run_case({"a.txt": b"alpha"}, lines))

    def test_missing_file_fails(self):
        lines = [hashlib.sha256(b"x").hexdigest() + "  ghost.txt",
                 hashlib.sha256(b"alpha").hexdigest() + "  a.txt"]
        self.assertIn("FILE_MISSING ghost.txt", self.run_case({"a.txt": b"alpha"}, lines))

    def test_extra_file_fails(self):
        lines = [hashlib.sha256(b"alpha").hexdigest() + "  a.txt"]
        probs = self.run_case({"a.txt": b"alpha", "extra.txt": b"e"}, lines)
        self.assertIn("EXTRA_FILE extra.txt", probs)

    def test_malformed_duplicate_unsafe_empty(self):
        self.assertTrue(any(p.startswith("MANIFEST_MALFORMED")
                            for p in self.run_case({"a.txt": b"a"}, ["nonsense"])))
        h = hashlib.sha256(b"a").hexdigest()
        self.assertIn("DUPLICATE_ENTRY a.txt",
                      self.run_case({"a.txt": b"a"}, [f"{h}  a.txt", f"{h}  a.txt"]))
        self.assertIn("UNSAFE_PATH ../evil.txt",
                      self.run_case({"a.txt": b"a"}, [f"{h}  ../evil.txt", f"{h}  a.txt"]))
        self.assertTrue(any(p.startswith("EMPTY_MANIFEST")
                            for p in self.run_case({}, [])))


if __name__ == "__main__":
    unittest.main()
