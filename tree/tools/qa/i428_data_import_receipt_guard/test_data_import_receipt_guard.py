import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from data_import_receipt_guard import check

BASE = {
    "source": "backup.zip",
    "actor": "u1",
    "imported_at": "2026-12-28T12:00:00+02:00",
    "source_sha256": "b" * 64,
    "integrity_verified": True,
}


def codes(receipt):
    return [c for _, c in check({"imports": [receipt]})]


class ImportReceiptGuardTests(unittest.TestCase):
    def test_clean(self):
        self.assertEqual(codes(BASE), [])

    def test_missing_source(self):
        self.assertIn("IMPORT_WITHOUT_SOURCE", codes({**BASE, "source": ""}))

    def test_missing_actor(self):
        r = {k: v for k, v in BASE.items() if k != "actor"}
        self.assertIn("IMPORT_WITHOUT_ACTOR", codes(r))

    def test_imported_by_alias(self):
        r = {k: v for k, v in BASE.items() if k != "actor"}
        r["imported_by"] = "u2"
        self.assertEqual(codes(r), [])

    def test_timestamp_without_timezone(self):
        self.assertIn("IMPORT_TIMESTAMP_WITHOUT_TIMEZONE",
                      codes({**BASE, "imported_at": "2026-12-28T12:00:00"}))

    def test_bad_timestamp(self):
        self.assertIn("IMPORT_WITHOUT_TIMESTAMP",
                      codes({**BASE, "imported_at": "not-a-date"}))

    def test_z_timestamp_ok(self):
        self.assertEqual(codes({**BASE, "imported_at": "2026-12-28T10:00:00Z"}), [])

    def test_bad_fingerprint(self):
        self.assertIn("IMPORT_WITHOUT_VALID_SOURCE_FINGERPRINT",
                      codes({**BASE, "source_sha256": "abc123"}))

    def test_sha256_prefix_ok(self):
        self.assertEqual(codes({**BASE, "source_sha256": "sha256:" + "b" * 64}), [])

    def test_integrity_pending_rejected(self):
        self.assertIn("IMPORT_WITHOUT_INTEGRITY_VERIFICATION",
                      codes({**BASE, "integrity_verified": "pending"}))

    def test_integrity_false_rejected(self):
        self.assertIn("IMPORT_WITHOUT_INTEGRITY_VERIFICATION",
                      codes({**BASE, "integrity_verified": False}))

    def test_integrity_dict_verified_ok(self):
        self.assertEqual(codes({**BASE, "integrity_verified": {"verified": True}}), [])

    def test_secret_field_rejected(self):
        self.assertIn("SECRET_LITERAL_IN_IMPORT_RECEIPT",
                      codes({**BASE, "token": "abcdefgh12345678"}))

    def test_bearer_in_note_rejected(self):
        self.assertIn("SECRET_LITERAL_IN_IMPORT_RECEIPT",
                      codes({**BASE, "note": "Bearer abcdefgh12345678"}))

    def test_placeholder_allowed(self):
        self.assertEqual(codes({**BASE, "token": "<redacted>"}), [])

    def test_empty_imports(self):
        self.assertEqual([c for _, c in check({"imports": []})],
                         ["IMPORT_RECEIPT_EMPTY"])

    def test_cli_clean_planted_missing(self):
        here = Path(__file__).parent
        for name, want in (("samples/clean.json", 0),
                           ("samples/planted.json", 1),
                           ("samples/missing.json", 2)):
            r = subprocess.run(
                [sys.executable, str(here / "data_import_receipt_guard.py"),
                 str(here / name)], capture_output=True, text=True)
            self.assertEqual(r.returncode, want, name)
            json.loads(r.stdout)

    def test_cli_secret_not_echoed(self):
        with tempfile.NamedTemporaryFile("w", suffix=".json",
                                         delete=False) as fh:
            json.dump({"imports": [{**BASE, "token": "supersecretvalue99"}]}, fh)
            path = fh.name
        r = subprocess.run(
            [sys.executable,
             str(Path(__file__).parent / "data_import_receipt_guard.py"), path],
            capture_output=True, text=True)
        self.assertEqual(r.returncode, 1)
        self.assertNotIn("supersecretvalue99", r.stdout)


if __name__ == "__main__":
    unittest.main()
