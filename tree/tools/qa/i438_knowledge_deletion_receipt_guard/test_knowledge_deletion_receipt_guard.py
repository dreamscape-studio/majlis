import json
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path

from knowledge_deletion_receipt_guard import check_document, check_file

NOW = datetime(2026, 12, 28, tzinfo=timezone.utc)
CLEAN = {"receipts": [{"actor": "user:member-42", "scope": "knowledge:dreamscape-studio",
                       "file": "OLD-NOTES.md", "status": "deleted", "id": "kd-1",
                       "timestamp": "2026-12-20T02:00:00+02:00"}]}


def variant(**changes):
    receipt = dict(CLEAN["receipts"][0])
    for key, value in changes.items():
        if value is None:
            receipt.pop(key, None)
        else:
            receipt[key] = value
    return {"receipts": [receipt]}


class GuardTests(unittest.TestCase):
    def codes(self, doc):
        return check_document(doc, now=NOW)

    def test_clean(self):
        self.assertEqual(self.codes(CLEAN), [])

    def test_z_timestamp_and_withdrawn(self):
        self.assertEqual(self.codes(variant(status="confirmed",
                                            timestamp="2026-12-20T00:00:00Z")), [])

    def test_missing_actor(self):
        self.assertIn("KNOWLEDGE_DELETION_WITHOUT_ACTOR", self.codes(variant(actor=None)))

    def test_placeholder_actor(self):
        self.assertIn("KNOWLEDGE_DELETION_WITHOUT_ACTOR", self.codes(variant(actor="TBD")))

    def test_missing_scope(self):
        self.assertIn("KNOWLEDGE_DELETION_WITHOUT_SCOPE", self.codes(variant(scope=None)))

    def test_wildcard_scope(self):
        self.assertIn("KNOWLEDGE_DELETION_SCOPE_NOT_EXPLICIT", self.codes(variant(scope="*")))

    def test_missing_file(self):
        self.assertIn("KNOWLEDGE_DELETION_WITHOUT_FILE", self.codes(variant(file=None)))

    def test_wildcard_file(self):
        self.assertIn("KNOWLEDGE_DELETION_FILE_NOT_EXPLICIT",
                      self.codes(variant(file="*.md")))

    def test_missing_status(self):
        self.assertIn("KNOWLEDGE_DELETION_WITHOUT_STATUS", self.codes(variant(status=None)))

    def test_undeclared_status(self):
        self.assertIn("KNOWLEDGE_DELETION_STATUS_NOT_DECLARED",
                      self.codes(variant(status="pending")))

    def test_not_deleted_status(self):
        self.assertIn("KNOWLEDGE_DELETION_STATUS_NOT_DECLARED",
                      self.codes(variant(status="kept")))

    def test_missing_timestamp(self):
        self.assertIn("MISSING_TIMESTAMP", self.codes(variant(timestamp=None)))

    def test_naive_timestamp(self):
        self.assertIn("INVALID_TIMESTAMP",
                      self.codes(variant(timestamp="2026-12-20T02:00:00")))

    def test_garbage_timestamp(self):
        self.assertIn("INVALID_TIMESTAMP", self.codes(variant(timestamp="soon")))

    def test_future_timestamp(self):
        self.assertIn("TIMESTAMP_IN_FUTURE",
                      self.codes(variant(timestamp="2027-01-20T02:00:00+02:00")))

    def test_empty_receipts(self):
        self.assertIn("MISSING_RECEIPT", self.codes({"receipts": []}))

    def test_duplicate_id(self):
        doc = {"receipts": [dict(CLEAN["receipts"][0]), dict(CLEAN["receipts"][0])]}
        self.assertIn("DUPLICATE_RECEIPT_ID", self.codes(doc))

    def test_nested_secret_field(self):
        doc = variant()
        doc["receipts"][0]["meta"] = {"deep": {"api-key": "literal-value-123"}}
        self.assertIn("SECRET_LITERAL", self.codes(doc))

    def test_secret_placeholder_ok(self):
        doc = variant()
        doc["receipts"][0]["meta"] = {"token": "[redacted]"}
        self.assertEqual(self.codes(doc), [])

    def test_bearer_pattern(self):
        doc = variant()
        doc["receipts"][0]["note"] = "Bearer abcdefgh12345678"
        self.assertIn("SECRET_LITERAL", self.codes(doc))

    def test_single_receipt_document(self):
        self.assertEqual(self.codes(dict(CLEAN["receipts"][0])), [])

    def test_file_exit_codes(self):
        with tempfile.TemporaryDirectory() as tmp:
            clean = Path(tmp) / "clean.json"
            clean.write_text(json.dumps(CLEAN))
            self.assertEqual(check_file(clean)[0], 0)
            planted = Path(tmp) / "planted.json"
            planted.write_text(json.dumps(variant(actor=None)))
            self.assertEqual(check_file(planted)[0], 1)
            self.assertEqual(check_file(Path(tmp) / "absent.json")[0], 2)
            bad = Path(tmp) / "bad.json"
            bad.write_text("{not json")
            self.assertEqual(check_file(bad)[0], 2)


if __name__ == "__main__":
    unittest.main()
