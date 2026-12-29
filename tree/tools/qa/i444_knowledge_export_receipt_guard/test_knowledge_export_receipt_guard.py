import copy
import json
import os
import subprocess
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from knowledge_export_receipt_guard import validate

BASE = {
    "actor": "muse-11",
    "scope": "knowledge:group:WJbEHTqIp36WyDvi",
    "file_name": "MUSE11-STATUS.md",
    "checksum": "a" * 64,
    "destination": "local-download",
    "exported_at": "2026-12-28T15:22:15+02:00",
    "state": "exported",
}


def one(**changes):
    receipt = copy.deepcopy(BASE)
    for key, value in changes.items():
        if value is Ellipsis:
            receipt.pop(key, None)
        else:
            receipt[key] = value
    return {"receipts": [receipt]}


class GuardTests(unittest.TestCase):
    def test_clean(self):
        self.assertEqual(validate(one()), [])

    def test_list_input(self):
        self.assertEqual(validate([BASE]), [])

    def test_single_object(self):
        self.assertEqual(validate(BASE), [])

    def test_empty(self):
        self.assertEqual(validate({"receipts": []}), ["EXPORT_RECEIPT_EMPTY"])

    def test_not_object(self):
        self.assertIn("EXPORT_RECEIPT_NOT_OBJECT", validate({"receipts": [42]}))

    def test_without_actor(self):
        self.assertIn("EXPORT_WITHOUT_ACTOR", validate(one(actor=Ellipsis)))

    def test_blank_actor(self):
        self.assertIn("EXPORT_WITHOUT_ACTOR", validate(one(actor="  ")))

    def test_without_scope(self):
        self.assertIn("EXPORT_WITHOUT_SCOPE", validate(one(scope=Ellipsis)))

    def test_wildcard_scope(self):
        self.assertIn("EXPORT_SCOPE_NOT_EXPLICIT", validate(one(scope="knowledge:*")))

    def test_partial_wildcard_scope(self):
        self.assertIn("EXPORT_SCOPE_NOT_EXPLICIT", validate(one(scope="knowledge:group:*")))

    def test_without_file_name(self):
        self.assertIn("EXPORT_WITHOUT_FILE_NAME", validate(one(file_name=Ellipsis)))

    def test_pattern_file_name(self):
        self.assertIn("EXPORT_FILE_NAME_NOT_EXPLICIT", validate(one(file_name="*.md")))

    def test_glob_file_name(self):
        self.assertIn("EXPORT_FILE_NAME_NOT_EXPLICIT", validate(one(file_name="MUSE??.md")))

    def test_without_checksum(self):
        self.assertIn("EXPORT_WITHOUT_CHECKSUM", validate(one(checksum=Ellipsis)))

    def test_invalid_checksum(self):
        self.assertIn("EXPORT_INVALID_CHECKSUM", validate(one(checksum="abc123")))

    def test_prefixed_checksum_ok(self):
        self.assertEqual(validate(one(checksum="sha256:" + "b" * 64)), [])

    def test_without_destination(self):
        self.assertIn("EXPORT_WITHOUT_DESTINATION", validate(one(destination=Ellipsis)))

    def test_wildcard_destination(self):
        self.assertIn("EXPORT_DESTINATION_NOT_EXPLICIT", validate(one(destination="*")))

    def test_without_timestamp(self):
        self.assertIn("EXPORT_WITHOUT_TIMESTAMP", validate(one(exported_at=Ellipsis)))

    def test_naive_timestamp(self):
        self.assertIn("EXPORT_TIMESTAMP_WITHOUT_TIMEZONE",
                      validate(one(exported_at="2026-12-28T15:22:15")))

    def test_invalid_timestamp(self):
        self.assertIn("EXPORT_INVALID_TIMESTAMP", validate(one(exported_at="not-a-date")))

    def test_without_state(self):
        self.assertIn("EXPORT_WITHOUT_STATE", validate(one(state=Ellipsis)))

    def test_undeclared_state(self):
        self.assertIn("EXPORT_STATE_NOT_DECLARED", validate(one(state="done-ish")))

    def test_secret_named_field(self):
        receipt = copy.deepcopy(BASE)
        receipt["nested"] = {"api-key": "planted-secret-value"}
        self.assertIn("SECRET_LITERAL_IN_EXPORT_RECEIPT", validate({"receipts": [receipt]}))

    def test_secret_camel_case(self):
        receipt = copy.deepcopy(BASE)
        receipt["accessToken"] = "planted-secret-value"
        self.assertIn("SECRET_LITERAL_IN_EXPORT_RECEIPT", validate({"receipts": [receipt]}))

    def test_secret_pattern(self):
        self.assertIn("SECRET_LITERAL_IN_EXPORT_RECEIPT",
                      validate(one(destination="Bearer abcdefgh12345678")))

    def test_placeholder_ok(self):
        receipt = copy.deepcopy(BASE)
        receipt["api_key"] = "[redacted]"
        self.assertEqual(validate({"receipts": [receipt]}), [])

    def test_cli_missing_exit2(self):
        here = os.path.dirname(os.path.abspath(__file__))
        result = subprocess.run(
            [sys.executable, os.path.join(here, "knowledge_export_receipt_guard.py"),
             "/nonexistent/x.json"], capture_output=True, text=True)
        self.assertEqual(result.returncode, 2)
        self.assertIn("INPUT_UNREADABLE", result.stdout)


if __name__ == "__main__":
    unittest.main()
