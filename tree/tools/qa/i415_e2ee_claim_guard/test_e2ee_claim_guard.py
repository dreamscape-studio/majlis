import subprocess, sys, tempfile, unittest
from pathlib import Path
HERE = Path(__file__).parent
def run(text):
    with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False, encoding="utf-8") as f:
        f.write(text); p = f.name
    r = subprocess.run([sys.executable, str(HERE/"e2ee_claim_guard.py"), p], capture_output=True, text=True)
    return r.returncode, r.stdout
CLEAN = (HERE/"samples/clean.txt").read_text(encoding="utf-8")
class T(unittest.TestCase):
    def test_clean(self): self.assertEqual(run(CLEAN)[0], 0)
    def test_no_claim(self): self.assertEqual(run("plain feature list\n")[0], 0)
    def test_planted(self):
        c,o = run((HERE/"samples/planted.txt").read_text(encoding="utf-8"))
        self.assertEqual(c,1)
        for code in ("E2EE_WITHOUT_VERSION","E2EE_WITHOUT_TEST_EVIDENCE","E2EE_WITHOUT_KEY_CHANGE_BEHAVIOR"): self.assertIn(code,o)
    def test_no_protocol(self):
        c,o = run(CLEAN.replace("protocol: Signal Protocol\n","")); self.assertIn("E2EE_WITHOUT_PROTOCOL",o)
    def test_arabic_claim(self):
        c,o = run("ادعاء تشفير طرفي كامل\n"); self.assertEqual(c,1); self.assertIn("E2EE_WITHOUT_PROTOCOL",o)
    def test_vague_key_change(self):
        c,o = run(CLEAN.replace("warn user and require safety-number re-verify before sending","handled somehow"))
        self.assertIn("E2EE_WITHOUT_KEY_CHANGE_BEHAVIOR",o)
    def test_evidence_without_test(self):
        c,o = run(CLEAN.replace("interoperability test suite run 2026-12-28, all vectors passed","looks fine"))
        self.assertIn("E2EE_WITHOUT_TEST_EVIDENCE",o)
    def test_secret_not_echoed(self):
        c,o = run(CLEAN+"private_key: fake-planted-value-456\n")
        self.assertEqual(c,1); self.assertIn("PLAINTEXT_SECRET_IN_EVIDENCE",o); self.assertNotIn("fake-planted",o)
    def test_empty(self): self.assertEqual(run("  \n")[0],2)
    def test_missing_file(self):
        r=subprocess.run([sys.executable,str(HERE/"e2ee_claim_guard.py"),"/nonexistent/x.txt"],capture_output=True,text=True)
        self.assertEqual(r.returncode,2)
if __name__ == "__main__": unittest.main()
