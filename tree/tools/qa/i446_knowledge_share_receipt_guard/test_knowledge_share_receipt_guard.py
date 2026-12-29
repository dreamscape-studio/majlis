#!/usr/bin/env python3
import json
import subprocess
import sys
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from knowledge_share_receipt_guard import check_document, check_file

NOW = datetime(2026, 12, 28, tzinfo=timezone.utc)
BASE = {"id": "ks-1", "actor": "user:member-42", "scope": "group:studio-1",
        "file": "REPORT.md", "recipient": "user:member-7",
        "state": "shared", "timestamp": "2026-12-20T02:00:00+02:00"}


def codes(**over):
    receipt = dict(BASE)
    for key, value in over.items():
        if value is None:
            receipt.pop(key, None)
        else:
            receipt[key] = value
    return check_document({"receipts": [receipt]}, now=NOW)


class GuardTests(unittest.TestCase):
    def test_clean(self):
        self.assertEqual(codes(), [])

    def test_declared_states(self):
        for state in ("shared", "completed", "confirmed"):
            self.assertEqual(codes(state=state), [])

    def test_missing_actor(self):
        self.assertIn("KNOWLEDGE_SHARE_WITHOUT_ACTOR", codes(actor=None))

    def test_placeholder_actor(self):
        self.assertIn("KNOWLEDGE_SHARE_WITHOUT_ACTOR", codes(actor="TBD"))

    def test_missing_scope(self):
        self.assertIn("KNOWLEDGE_SHARE_WITHOUT_SCOPE", codes(scope=None))

    def test_wildcard_scope(self):
        self.assertIn("KNOWLEDGE_SHARE_SCOPE_NOT_EXPLICIT", codes(scope="*"))

    def test_partial_wildcard_scope(self):
        self.assertIn("KNOWLEDGE_SHARE_SCOPE_NOT_EXPLICIT",
                      codes(scope="group:*"))

    def test_all_scope(self):
        self.assertIn("KNOWLEDGE_SHARE_SCOPE_NOT_EXPLICIT", codes(scope="all"))

    def test_missing_file(self):
        self.assertIn("KNOWLEDGE_SHARE_WITHOUT_FILE", codes(file=None))

    def test_pattern_file(self):
        self.assertIn("KNOWLEDGE_SHARE_FILE_NOT_EXPLICIT",
                      codes(file="*.md"))

    def test_bracket_pattern_file(self):
        self.assertIn("KNOWLEDGE_SHARE_FILE_NOT_EXPLICIT",
                      codes(file="REPORT[0-9].md"))

    def test_missing_recipient(self):
        self.assertIn("KNOWLEDGE_SHARE_WITHOUT_RECIPIENT",
                      codes(recipient=None))

    def test_wildcard_recipient(self):
        self.assertIn("KNOWLEDGE_SHARE_RECIPIENT_NOT_EXPLICIT",
                      codes(recipient="everyone"))

    def test_partial_wildcard_recipient(self):
        self.assertIn("KNOWLEDGE_SHARE_RECIPIENT_NOT_EXPLICIT",
                      codes(recipient="user:*"))

    def test_missing_timestamp(self):
        self.assertIn("MISSING_TIMESTAMP", codes(timestamp=None))

    def test_naive_timestamp(self):
        self.assertIn("INVALID_TIMESTAMP",
                      codes(timestamp="2026-12-20T02:00:00"))

    def test_future_timestamp(self):
        self.assertIn("TIMESTAMP_IN_FUTURE",
                      codes(timestamp="2027-01-01T00:00:00Z"))

    def test_missing_status(self):
        self.assertIn("KNOWLEDGE_SHARE_WITHOUT_STATUS", codes(state=None))

    def test_undeclared_status(self):
        self.assertIn("KNOWLEDGE_SHARE_STATUS_NOT_DECLARED",
                      codes(state="pending"))

    def test_secret_field_normalized(self):
        receipt = dict(BASE, meta={"accessToken": "literal-planted-value"})
        self.assertIn("SECRET_LITERAL",
                      check_document({"receipts": [receipt]}, now=NOW))

    def test_secret_api_key_hyphen(self):
        receipt = dict(BASE, meta={"api-key": "literal-planted-value"})
        self.assertIn("SECRET_LITERAL",
                      check_document({"receipts": [receipt]}, now=NOW))

    def test_redacted_placeholder_ok(self):
        receipt = dict(BASE, meta={"token": "[redacted]"})
        self.assertEqual(check_document({"receipts": [receipt]}, now=NOW), [])

    def test_empty_document(self):
        self.assertEqual(check_document({}, now=NOW), ["MISSING_RECEIPT"])

    def test_duplicate_id(self):
        doc = {"receipts": [dict(BASE), dict(BASE)]}
        self.assertIn("DUPLICATE_RECEIPT_ID", check_document(doc, now=NOW))

    def test_absent_file_exit_2(self):
        code, found = check_file("/nonexistent/i446.json")
        self.assertEqual((code, found), (2, ["UNREADABLE_INPUT"]))

    def test_cli_clean_and_planted(self):
        here = Path(__file__).parent
        guard = here / "knowledge_share_receipt_guard.py"
        clean = subprocess.run(
            [sys.executable, str(guard), str(here / "samples/clean.json")],
            capture_output=True, text=True)
        self.assertEqual(clean.returncode, 0, clean.stdout)
        planted = subprocess.run(
            [sys.executable, str(guard), str(here / "samples/planted.json")],
            capture_output=True, text=True)
        self.assertEqual(planted.returncode, 1, planted.stdout)
        self.assertNotIn("literal-planted-value", planted.stdout)


if __name__ == "__main__":
    unittest.main()
