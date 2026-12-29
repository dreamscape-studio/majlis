import hashlib, json, subprocess, sys, tempfile, unittest
from pathlib import Path
HERE = Path(__file__).parent
TOOL = HERE / "manifest_verify.py"

def digest(b): return hashlib.sha256(b).hexdigest()

class ManifestVerify(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        (self.root / "a.txt").write_bytes(b"alpha")
        (self.root / "sub").mkdir()
        (self.root / "sub" / "b.bin").write_bytes(b"\x00\x01\x02")
    def tearDown(self): self.tmp.cleanup()
    def run_tool(self, manifest_text, name="MANIFEST.sha256"):
        m = self.root / name
        m.write_text(manifest_text, encoding="utf-8")
        p = subprocess.run([sys.executable, str(TOOL), str(m)],
                           capture_output=True, text=True)
        return p.returncode, json.loads(p.stdout)
    def good(self):
        return (f"{digest(b'alpha')}  5  a.txt\n"
                f"{digest(bytes([0,1,2]))}  3  sub/b.bin\n")
    def test_matching(self):
        code, r = self.run_tool(self.good())
        self.assertEqual(code, 0); self.assertTrue(r["ok"])
        self.assertEqual([x["status"] for x in r["results"]], ["OK", "OK"])
    def test_classic_no_size(self):
        code, r = self.run_tool(f"{digest(b'alpha')}  a.txt\n")
        self.assertEqual((code, r["results"][0]["status"]), (0, "OK"))
    def test_missing(self):
        code, r = self.run_tool(f"{digest(b'x')}  1  nope.txt\n")
        self.assertEqual((code, r["results"][0]["status"]), (1, "MISSING"))
    def test_size_mismatch(self):
        code, r = self.run_tool(f"{digest(b'alpha')}  99  a.txt\n")
        self.assertEqual((code, r["results"][0]["status"]), (1, "SIZE_MISMATCH"))
        self.assertEqual(r["results"][0]["actual_size"], 5)
    def test_hash_mismatch(self):
        code, r = self.run_tool(f"{digest(b'other')}  5  a.txt\n")
        self.assertEqual((code, r["results"][0]["status"]), (1, "HASH_MISMATCH"))
    def test_json_manifest(self):
        code, r = self.run_tool(json.dumps({"items": [
            {"path": "a.txt", "sha256": digest(b"alpha"), "bytes": 5}]}),
            name="manifest.json")
        self.assertEqual((code, r["ok"]), (0, True))
    def test_bad_hash_fail_closed(self):
        code, r = self.run_tool("zzzz  5  a.txt\n")
        self.assertEqual((code, r["error"]), (2, "INVALID_INPUT"))
    def test_duplicate_fail_closed(self):
        line = f"{digest(b'alpha')}  5  a.txt\n"
        code, r = self.run_tool(line + line)
        self.assertEqual(code, 2)
    def test_escape_rejected(self):
        code, r = self.run_tool(f"{digest(b'x')}  1  ../outside.txt\n")
        self.assertEqual((code, r["results"][0]["status"]), (1, "PATH_REJECTED"))
    def test_empty_fail_closed(self):
        code, r = self.run_tool("# only a comment\n")
        self.assertEqual(code, 2)
    def test_missing_manifest(self):
        p = subprocess.run([sys.executable, str(TOOL), str(self.root / "nope")],
                           capture_output=True, text=True)
        self.assertEqual(p.returncode, 2)

if __name__ == "__main__":
    unittest.main()
