import hashlib, io, os, subprocess, sys, tempfile, unittest, zipfile
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from guard import check

SCOPE = "tools/qa/x/"
def make_zip(entries, manifest=True, manifest_entries=None):
    """entries: list of (name, bytes) or (name, bytes, external_attr)."""
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as z:
        for e in entries:
            if len(e) == 3:
                info = zipfile.ZipInfo(e[0]); info.external_attr = e[2]
                z.writestr(info, e[1])
            else:
                z.writestr(e[0], e[1])
        if manifest:
            listed = manifest_entries if manifest_entries is not None else entries
            lines = [f"{hashlib.sha256(e[1]).hexdigest()}  {e[0]}" for e in listed if not e[0].endswith("/")]
            z.writestr(SCOPE + "MANIFEST.sha256", "\n".join(lines) + "\n")
    buf.seek(0)
    return zipfile.ZipFile(buf)

GOOD = [(SCOPE + "guard.py", b"code"), (SCOPE + "README.md", b"docs")]
class CheckTests(unittest.TestCase):
    def problems(self, zf): return check(zf, SCOPE, "MANIFEST.sha256")
    def test_good(self): self.assertEqual(self.problems(make_zip(GOOD)), [])
    def test_absolute(self):
        p = self.problems(make_zip(GOOD + [("/etc/passwd", b"x")]))
        self.assertTrue(any(x.startswith("ABSOLUTE") for x in p))
    def test_windows_drive_and_backslash(self):
        p = self.problems(make_zip(GOOD + [("C:\\evil.py", b"x")]))
        self.assertTrue(any(x.startswith("ABSOLUTE") for x in p))
    def test_traversal(self):
        p = self.problems(make_zip(GOOD + [(SCOPE + "../escape.py", b"x")]))
        self.assertTrue(any(x.startswith("TRAVERSAL") for x in p))
    def test_symlink(self):
        p = self.problems(make_zip(GOOD + [(SCOPE + "link", b"/etc/passwd", 0o120777 << 16)]))
        self.assertTrue(any(x.startswith("SYMLINK") for x in p))
    def test_duplicate(self):
        p = self.problems(make_zip(GOOD + [(SCOPE + "guard.py", b"again")]))
        self.assertTrue(any(x.startswith("DUPLICATE") for x in p))
    def test_out_of_scope(self):
        p = self.problems(make_zip(GOOD + [("other/file.py", b"x")]))
        self.assertTrue(any(x.startswith("OUT_OF_SCOPE") for x in p))
    def test_manifest_missing(self):
        p = self.problems(make_zip(GOOD, manifest=False))
        self.assertTrue(any(x.startswith("MANIFEST_MISSING") for x in p))
    def test_manifest_unlisted(self):
        p = self.problems(make_zip(GOOD, manifest_entries=GOOD[:1]))
        self.assertTrue(any(x.startswith("MANIFEST_UNLISTED") for x in p))
    def test_manifest_hash_mismatch(self):
        bad = [(GOOD[0][0], b"tampered"), GOOD[1]]
        p = self.problems(make_zip(bad, manifest_entries=GOOD))
        self.assertTrue(any(x.startswith("MANIFEST_HASH_MISMATCH") for x in p))
    def test_manifest_duplicate_line_same_hash(self):
        p = self.problems(make_zip(GOOD, manifest_entries=GOOD + [GOOD[0]]))
        self.assertTrue(any(x.startswith("MANIFEST_DUPLICATE_LINE") for x in p))
    def test_manifest_duplicate_line_differing_hash_wrong_then_correct(self):
        listed = [(GOOD[0][0], b"wrong"), GOOD[1], GOOD[0]]
        p = self.problems(make_zip(GOOD, manifest_entries=listed))
        self.assertTrue(any(x.startswith("MANIFEST_DUPLICATE_LINE") for x in p))
    def test_directory_entry_in_scope_ok(self):
        self.assertEqual(self.problems(make_zip([(SCOPE, b"")] + GOOD)), [])

class CliTests(unittest.TestCase):
    def run_cli(self, data):
        with tempfile.NamedTemporaryFile(suffix=".zip", delete=False) as fh:
            fh.write(data); path = fh.name
        try:
            guard = os.path.join(os.path.dirname(__file__), "..", "guard.py")
            r = subprocess.run([sys.executable, guard, path, "--scope", SCOPE],
                               capture_output=True, text=True)
            return r.returncode, r.stdout
        finally:
            os.unlink(path)
    def test_cli_pass(self):
        buf = io.BytesIO()
        with zipfile.ZipFile(buf, "w") as z:
            for n, b in GOOD: z.writestr(n, b)
            z.writestr(SCOPE + "MANIFEST.sha256",
                       "".join(f"{hashlib.sha256(b).hexdigest()}  {n}\n" for n, b in GOOD))
        rc, out = self.run_cli(buf.getvalue())
        self.assertEqual(rc, 0); self.assertIn("PASS", out)
    def zip_bytes(self, manifest_entries):
        buf = io.BytesIO()
        with zipfile.ZipFile(buf, "w") as z:
            for n, b in GOOD: z.writestr(n, b)
            z.writestr(SCOPE + "MANIFEST.sha256",
                       "".join(f"{hashlib.sha256(b).hexdigest()}  {n}\n"
                               for n, b in manifest_entries))
        return buf.getvalue()
    def test_cli_manifest_duplicate_same_hash_exit1(self):
        rc, out = self.run_cli(self.zip_bytes(GOOD + [GOOD[0]]))
        self.assertEqual(rc, 1); self.assertIn("MANIFEST_DUPLICATE_LINE", out)
    def test_cli_manifest_duplicate_differing_hash_exit1(self):
        listed = [(GOOD[0][0], b"wrong"), GOOD[1], GOOD[0]]
        rc, out = self.run_cli(self.zip_bytes(listed))
        self.assertEqual(rc, 1); self.assertIn("MANIFEST_DUPLICATE_LINE", out)
    def test_cli_not_a_zip(self):
        rc, _ = self.run_cli(b"not a zip"); self.assertEqual(rc, 2)

if __name__ == "__main__":
    unittest.main()
