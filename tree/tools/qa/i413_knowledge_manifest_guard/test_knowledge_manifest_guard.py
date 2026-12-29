#!/usr/bin/env python3
import hashlib, subprocess, sys, tempfile, unittest
from pathlib import Path
HERE = Path(__file__).parent
GUARD = HERE / "knowledge_manifest_guard.py"
def run(manifest, root, *extra):
    return subprocess.run([sys.executable, str(GUARD), str(manifest), str(root), *extra],
                          capture_output=True, text=True)
class GuardTest(unittest.TestCase):
    def setUp(self):
        self.td = tempfile.TemporaryDirectory(); self.root = Path(self.td.name)
        (self.root / "a.txt").write_text("alpha\n"); (self.root / "b.txt").write_text("beta\n")
        self.ha = hashlib.sha256(b"alpha\n").hexdigest(); self.hb = hashlib.sha256(b"beta\n").hexdigest()
        self.man = self.root / "MANIFEST.sha256"
    def tearDown(self): self.td.cleanup()
    def write(self, text): self.man.write_text(text)
    def test_good(self):
        self.write(f"{self.ha}  a.txt\n{self.hb}  b.txt\n")
        r = run(self.man, self.root); self.assertEqual(r.returncode, 0, r.stdout)
    def test_duplicate_fails_closed(self):
        self.write(f"{self.ha}  a.txt\n{self.ha}  a.txt\n")
        r = run(self.man, self.root); self.assertEqual(r.returncode, 1); self.assertIn("DUPLICATE_ENTRY", r.stdout)
    def test_missing_file_fails_closed(self):
        self.write(f"{self.ha}  nope.txt\n")
        r = run(self.man, self.root); self.assertEqual(r.returncode, 1); self.assertIn("MISSING_FILE", r.stdout)
    def test_missing_required_entry(self):
        self.write(f"{self.ha}  a.txt\n")
        r = run(self.man, self.root, "--require", "b.txt")
        self.assertEqual(r.returncode, 1); self.assertIn("MISSING_ENTRY", r.stdout)
    def test_malformed_sha(self):
        self.write("xyz  a.txt\n")
        r = run(self.man, self.root); self.assertEqual(r.returncode, 1); self.assertIn("MALFORMED", r.stdout)
    def test_short_sha(self):
        self.write(f"{self.ha[:63]}  a.txt\n")
        r = run(self.man, self.root); self.assertEqual(r.returncode, 1)
    def test_hash_mismatch(self):
        self.write(f"{self.hb}  a.txt\n")
        r = run(self.man, self.root); self.assertEqual(r.returncode, 1); self.assertIn("HASH_MISMATCH", r.stdout)
    def test_empty_manifest(self):
        self.write("\n")
        r = run(self.man, self.root); self.assertEqual(r.returncode, 1); self.assertIn("EMPTY_MANIFEST", r.stdout)
    def test_missing_manifest_exit2(self):
        r = run(self.root / "nope.sha256", self.root); self.assertEqual(r.returncode, 2)
    def test_unsafe_path(self):
        self.write(f"{self.ha}  ../a.txt\n")
        r = run(self.man, self.root); self.assertEqual(r.returncode, 1); self.assertIn("UNSAFE_PATH", r.stdout)
if __name__ == "__main__":
    unittest.main(verbosity=2)
