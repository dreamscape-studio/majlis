import copy, json, subprocess, sys, tempfile, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from update_provenance_guard import check

GOOD = {"update_id": "u-1",
        "source": {"name": "studio-release", "origin": "knowledge:releases/u-1", "verified": True},
        "signature": {"present": True, "algorithm": "ed25519", "fingerprint": "a" * 64},
        "evidence": "manifest sha256 verified"}

class GuardTests(unittest.TestCase):
    def variant(self, mutate):
        rec = copy.deepcopy(GOOD); mutate(rec); return check(rec)
    def test_good(self): self.assertEqual(check(GOOD), [])
    def test_missing_update_id(self): self.assertIn("MISSING_UPDATE_ID", self.variant(lambda r: r.pop("update_id")))
    def test_missing_source(self): self.assertIn("MISSING_PROVENANCE_SOURCE", self.variant(lambda r: r.pop("source")))
    def test_source_without_origin(self): self.assertIn("MISSING_PROVENANCE_SOURCE", self.variant(lambda r: r["source"].pop("origin")))
    def test_unverified_source(self): self.assertIn("UNVERIFIED_SOURCE", self.variant(lambda r: r["source"].update(verified=False)))
    def test_missing_signature(self): self.assertIn("MISSING_SIGNATURE", self.variant(lambda r: r.pop("signature")))
    def test_signature_absent_flag(self): self.assertIn("MISSING_SIGNATURE", self.variant(lambda r: r["signature"].update(present=False)))
    def test_weak_algorithm(self): self.assertIn("WEAK_OR_UNKNOWN_SIGNATURE_ALGORITHM", self.variant(lambda r: r["signature"].update(algorithm="md5")))
    def test_malformed_fingerprint(self): self.assertIn("MALFORMED_SIGNATURE_FINGERPRINT", self.variant(lambda r: r["signature"].update(fingerprint="xyz")))
    def test_plaintext_secret(self): self.assertIn("PLAINTEXT_SECRET_IN_RECORD", self.variant(lambda r: r.update(evidence="token=PLANTED_FAKE")))
    def test_named_secret_field_top_level_json(self):
        for name in ("secret", "token", "password", "api_key", "private_key"):
            codes = self.variant(lambda r, n=name: r.update({n: "planted-literal"}))
            self.assertIn("PLAINTEXT_SECRET_IN_RECORD", codes, name)
    def test_named_secret_field_nested_json(self):
        codes = self.variant(lambda r: r.update(meta={"items": [{"Token": "planted-literal"}]}))
        self.assertIn("PLAINTEXT_SECRET_IN_RECORD", codes)
        codes = self.variant(lambda r: r.update(meta={"api-key": "planted-literal"}))
        self.assertIn("PLAINTEXT_SECRET_IN_RECORD", codes)
    def test_named_secret_placeholder_only_exempt(self):
        for value in ("<redacted>", "REDACTED", "<placeholder>", "***", ""):
            codes = self.variant(lambda r, v=value: r.update(token=v))
            self.assertNotIn("PLAINTEXT_SECRET_IN_RECORD", codes, value)
    def test_cli_good_and_missing(self):
        guard = str(Path(__file__).parent / "update_provenance_guard.py")
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as fh:
            json.dump(GOOD, fh); path = fh.name
        self.assertEqual(subprocess.run([sys.executable, guard, path], capture_output=True).returncode, 0)
        self.assertEqual(subprocess.run([sys.executable, guard, path + ".absent"], capture_output=True).returncode, 2)

if __name__ == "__main__":
    unittest.main()
