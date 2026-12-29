import subprocess, sys, tempfile, unittest
from pathlib import Path
HERE = Path(__file__).parent
TOOL = HERE / "secret_pattern_scan.py"
def run(*paths):
    return subprocess.run([sys.executable, str(TOOL), *map(str, paths)], capture_output=True, text=True)
class ScanTests(unittest.TestCase):
    def write(self, text):
        d = tempfile.TemporaryDirectory(); self.addCleanup(d.cleanup)
        p = Path(d.name) / "f.txt"; p.write_text(text); return p
    def test_clean(self):
        r = run(self.write("hello مجلس\napi_key = 'your-example-key'\n"))
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
    def test_aws_dummy_flagged_and_redacted(self):
        v = "AKIA" + "IOSFODNN7EXAMPLE"
        r = run(self.write(f"key {v}\n"))
        self.assertEqual(r.returncode, 1); self.assertIn("aws_access_key_id", r.stdout); self.assertNotIn(v, r.stdout)
    def test_github_dummy_flagged(self):
        v = "ghp_" + "A" * 36
        r = run(self.write(v)); self.assertEqual(r.returncode, 1); self.assertNotIn(v, r.stdout)
    def test_private_key_header(self):
        r = run(self.write("-----BEGIN PRIVATE KEY-----\n")); self.assertEqual(r.returncode, 1)
    def test_generic_assignment(self):
        v = "dummy-password-123"
        r = run(self.write(f"password = '{v}'\n"))
        # 'dummy' placeholder is allowed for generic assignments
        self.assertEqual(r.returncode, 0)
        r = run(self.write("password = 'hunter2hunter2'\n")); self.assertEqual(r.returncode, 1)
    def test_bearer(self):
        r = run(self.write("Authorization: Bearer abcdefghijklmnop1234\n")); self.assertEqual(r.returncode, 1)
    def test_missing_path_exit2(self):
        self.assertEqual(run("/nonexistent/i359").returncode, 2)
    def test_binary_exit2(self):
        d = tempfile.TemporaryDirectory(); self.addCleanup(d.cleanup)
        p = Path(d.name) / "b.bin"; p.write_bytes(b"\xff\xfe\x00\x01")
        self.assertEqual(run(p).returncode, 2)
    def test_samples(self):
        self.assertEqual(run(HERE / "samples" / "clean.txt").returncode, 0)
        r = run(HERE / "samples" / "planted_dummy.txt")
        self.assertEqual(r.returncode, 1); self.assertGreaterEqual(r.stdout.count(":"), 3)
if __name__ == "__main__":
    unittest.main()
