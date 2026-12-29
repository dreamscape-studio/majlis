import copy
import json
import subprocess
import sys
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import backup_restore_receipt_guard as guard  # noqa: E402

NOW = datetime(2026, 12, 28, 12, 0, tzinfo=timezone.utc)
FP = "a1" * 32
CLEAN = {
    "backup_id": "bk-2026-12-20-01",
    "backup_fingerprint": "sha256:" + FP,
    "timestamp": "2026-12-20T02:00:00Z",
    "restore_verification": {
        "status": "passed",
        "verified_at": "2026-12-20T03:30:00+00:00",
        "fingerprint": FP,
        "method": "restore-to-scratch",
    },
}


def check(receipt):
    return guard.check_document({"receipts": [receipt]}, now=NOW)


class ReceiptGuardTests(unittest.TestCase):
    def variant(self, mutate):
        receipt = copy.deepcopy(CLEAN)
        mutate(receipt)
        return check(receipt)

    def test_clean_receipt_passes(self):
        self.assertEqual(check(copy.deepcopy(CLEAN)), set())

    def test_bare_receipt_and_bare_fingerprint_pass(self):
        receipt = copy.deepcopy(CLEAN)
        receipt["backup_fingerprint"] = FP.upper()
        self.assertEqual(guard.check_document(receipt, now=NOW), set())

    def test_missing_fingerprint_fails_closed(self):
        codes = self.variant(lambda r: r.pop("backup_fingerprint"))
        self.assertIn("MISSING_BACKUP_FINGERPRINT", codes)

    def test_placeholder_fingerprint_is_missing(self):
        codes = self.variant(
            lambda r: r.update(backup_fingerprint="<redacted>"))
        self.assertIn("MISSING_BACKUP_FINGERPRINT", codes)

    def test_malformed_fingerprint_rejected(self):
        codes = self.variant(lambda r: r.update(backup_fingerprint="abc123"))
        self.assertIn("INVALID_BACKUP_FINGERPRINT", codes)

    def test_missing_timestamp_fails_closed(self):
        codes = self.variant(lambda r: r.pop("timestamp"))
        self.assertIn("MISSING_TIMESTAMP", codes)

    def test_naive_timestamp_rejected(self):
        codes = self.variant(
            lambda r: r.update(timestamp="2026-12-20T02:00:00"))
        self.assertIn("INVALID_TIMESTAMP", codes)

    def test_future_timestamp_rejected(self):
        def mutate(r):
            r["timestamp"] = "2027-01-01T00:00:00Z"
            r["restore_verification"]["verified_at"] = "2027-01-01T01:00:00Z"
        self.assertIn("TIMESTAMP_IN_FUTURE", self.variant(mutate))

    def test_missing_restore_verification_fails_closed(self):
        codes = self.variant(lambda r: r.pop("restore_verification"))
        self.assertIn("MISSING_RESTORE_VERIFICATION", codes)

    def test_failed_restore_rejected(self):
        codes = self.variant(
            lambda r: r["restore_verification"].update(status="failed"))
        self.assertIn("RESTORE_NOT_VERIFIED", codes)

    def test_unknown_restore_status_rejected(self):
        codes = self.variant(
            lambda r: r["restore_verification"].update(status="maybe"))
        self.assertIn("RESTORE_NOT_VERIFIED", codes)

    def test_restore_without_verified_at_rejected(self):
        codes = self.variant(
            lambda r: r["restore_verification"].pop("verified_at"))
        self.assertIn("MISSING_RESTORE_VERIFICATION", codes)

    def test_verified_before_backup_rejected(self):
        codes = self.variant(lambda r: r["restore_verification"].update(
            verified_at="2026-12-19T03:30:00Z"))
        self.assertIn("RESTORE_VERIFIED_BEFORE_BACKUP", codes)

    def test_restore_fingerprint_mismatch_rejected(self):
        codes = self.variant(lambda r: r["restore_verification"].update(
            fingerprint="b2" * 32))
        self.assertIn("RESTORE_FINGERPRINT_MISMATCH", codes)

    def test_secret_literal_rejected_and_not_echoed(self):
        receipt = copy.deepcopy(CLEAN)
        receipt["note"] = "token=planted-secret-value"
        codes = check(receipt)
        self.assertIn("SECRET_LITERAL", codes)

    def test_placeholder_secret_allowed(self):
        receipt = copy.deepcopy(CLEAN)
        receipt["token"] = "${BACKUP_TOKEN}"
        self.assertEqual(check(receipt), set())

    def test_empty_receipts_fail_closed(self):
        self.assertIn("MISSING_RECEIPT",
                      guard.check_document({"receipts": []}, now=NOW))
        self.assertIn("MISSING_RECEIPT",
                      guard.check_document({}, now=NOW))

    def test_duplicate_backup_id_rejected(self):
        doc = {"receipts": [copy.deepcopy(CLEAN), copy.deepcopy(CLEAN)]}
        self.assertIn("DUPLICATE_BACKUP_ID",
                      guard.check_document(doc, now=NOW))

    def test_cli_exit_codes(self):
        script = str(HERE / "backup_restore_receipt_guard.py")
        with tempfile.TemporaryDirectory() as tmp:
            clean = Path(tmp) / "clean.json"
            clean.write_text(json.dumps({"receipts": [CLEAN]}))
            planted = Path(tmp) / "planted.json"
            bad = copy.deepcopy(CLEAN)
            del bad["backup_fingerprint"], bad["restore_verification"]
            planted.write_text(json.dumps({"receipts": [bad]}))
            for path, want in ((clean, 0), (planted, 1),
                               (Path(tmp) / "absent.json", 2)):
                proc = subprocess.run([sys.executable, script, str(path)],
                                      capture_output=True, text=True)
                self.assertEqual(proc.returncode, want, proc.stdout)
                self.assertNotIn("planted-secret", proc.stdout)


if __name__ == "__main__":
    unittest.main()
