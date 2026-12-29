import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).parent
TOOL = HERE / "identity_persistence_guard.py"


def run(*paths):
    p = subprocess.run([sys.executable, str(TOOL), *map(str, paths)],
                       capture_output=True, text=True)
    return p.returncode, p.stdout


class GuardTest(unittest.TestCase):
    def tmp(self, content, binary=False):
        f = tempfile.NamedTemporaryFile(delete=False)
        f.write(content if binary else content.encode())
        f.close()
        return f.name

    def test_clean_no_claim(self):
        code, out = run(self.tmp("session identity is ephemeral\n"))
        self.assertEqual(code, 0); self.assertIn('"violations": []', out)

    def test_claim_with_evidence_ok(self):
        code, _ = run(self.tmp(
            "identity persists across restarts\n"
            "secure-storage-evidence: platform keychain, verified 2026-12-28\n"))
        self.assertEqual(code, 0)

    def test_claim_without_evidence_rejected(self):
        code, out = run(self.tmp("persistent identity enabled\n"))
        self.assertEqual(code, 1)
        self.assertIn("IDENTITY_PERSISTENCE_WITHOUT_SECURE_STORAGE", out)

    def test_arabic_claim_without_evidence_rejected(self):
        code, out = run(self.tmp("استمرارية الهوية مضمونة\n"))
        self.assertEqual(code, 1)
        self.assertIn("IDENTITY_PERSISTENCE_WITHOUT_SECURE_STORAGE", out)

    def test_empty_evidence_line_rejected(self):
        code, _ = run(self.tmp(
            "identity persistence\nsecure-storage-evidence:\n"))
        self.assertEqual(code, 1)

    def test_plaintext_key_rejected_and_not_echoed(self):
        code, out = run(self.tmp('api_key = "planted-fake-value-123"\n'))
        self.assertEqual(code, 1); self.assertIn("PLAINTEXT_KEY", out)
        self.assertNotIn("planted-fake-value-123", out)

    def test_pem_private_key_rejected(self):
        code, out = run(self.tmp("-----BEGIN PRIVATE KEY-----\nfake\n"))
        self.assertEqual(code, 1); self.assertIn("PLAINTEXT_PRIVATE_KEY", out)

    def test_env_reference_and_placeholder_ok(self):
        code, _ = run(self.tmp(
            'api_key = "${API_KEY}"\npassword = "<from-vault>"\n'
            "token = REDACTED\n"))
        self.assertEqual(code, 0)

    def test_missing_empty_nonutf8_fail_closed(self):
        self.assertEqual(run("/nonexistent/x.txt")[0], 2)
        self.assertEqual(run(self.tmp("  \n"))[0], 2)
        self.assertEqual(run(self.tmp(b"\xff\xfe\x00", binary=True))[0], 2)
        self.assertEqual(run()[0], 2)

    def test_batch_two_dominates_one(self):
        bad = self.tmp("persistent identity\n")
        code, _ = run(bad, "/nonexistent/x.txt")
        self.assertEqual(code, 2)

    def test_samples(self):
        self.assertEqual(run(HERE / "samples/clean.txt")[0], 0)
        code, out = run(HERE / "samples/planted.txt")
        self.assertEqual(code, 1)
        self.assertIn("IDENTITY_PERSISTENCE_WITHOUT_SECURE_STORAGE", out)
        self.assertIn("PLAINTEXT_KEY", out)


if __name__ == "__main__":
    unittest.main()
