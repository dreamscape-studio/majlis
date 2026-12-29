#!/usr/bin/env python3
"""Tests for the I-450 knowledge-import receipt guard."""
import copy
import json
import subprocess
import sys
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from knowledge_import_receipt_guard import check_document, check_file

NOW = datetime(2026, 12, 28, tzinfo=timezone.utc)
CLEAN = {
    "id": "ki-2026-12-20-01",
    "actor": "user:member-42",
    "source": "knowledge:archive-2026",
    "file_name": "IMPORTED-NOTES.md",
    "checksum": "a" * 64,
    "destination": "knowledge:dreamscape-studio",
    "timestamp": "2026-12-20T02:00:00+02:00",
    "state": "imported",
}


def variant(**changes):
    doc = copy.deepcopy(CLEAN)
    for key, value in changes.items():
        if value is None:
            doc.pop(key, None)
        else:
            doc[key] = value
    return {"receipts": [doc]}


def codes(doc):
    return check_document(doc, now=NOW)


class GuardTests(unittest.TestCase):
    def test_clean(self):
        self.assertEqual(codes({"receipts": [CLEAN]}), [])

    def test_declared_states(self):
        for state in ("imported", "completed", "pending", "failed",
                      "rolled_back"):
            self.assertEqual(codes(variant(state=state)), [], state)

    def test_missing_actor(self):
        self.assertIn("IMPORT_WITHOUT_ACTOR", codes(variant(actor=None)))

    def test_placeholder_actor(self):
        self.assertIn("IMPORT_WITHOUT_ACTOR", codes(variant(actor="TBD")))

    def test_missing_source(self):
        self.assertIn("IMPORT_WITHOUT_SOURCE", codes(variant(source=None)))

    def test_wildcard_source(self):
        self.assertIn("IMPORT_SOURCE_NOT_EXPLICIT",
                      codes(variant(source="*")))

    def test_partial_pattern_source(self):
        self.assertIn("IMPORT_SOURCE_NOT_EXPLICIT",
                      codes(variant(source="knowledge:*")))

    def test_all_source(self):
        self.assertIn("IMPORT_SOURCE_NOT_EXPLICIT",
                      codes(variant(source="all")))

    def test_missing_file_name(self):
        self.assertIn("IMPORT_WITHOUT_FILE_NAME",
                      codes(variant(file_name=None)))

    def test_pattern_file_name(self):
        for name in ("*.md", "NOTES?.md", "NOTES[0-9].md", "NOTES{a,b}.md"):
            self.assertIn("IMPORT_FILE_NAME_NOT_EXPLICIT",
                          codes(variant(file_name=name)), name)

    def test_missing_checksum(self):
        self.assertIn("IMPORT_WITHOUT_CHECKSUM",
                      codes(variant(checksum=None)))

    def test_short_checksum(self):
        self.assertIn("IMPORT_INVALID_CHECKSUM",
                      codes(variant(checksum="abc123")))

    def test_non_hex_checksum(self):
        self.assertIn("IMPORT_INVALID_CHECKSUM",
                      codes(variant(checksum="z" * 64)))

    def test_missing_destination(self):
        self.assertIn("IMPORT_WITHOUT_DESTINATION",
                      codes(variant(destination=None)))

    def test_pattern_destination(self):
        self.assertIn("IMPORT_DESTINATION_NOT_EXPLICIT",
                      codes(variant(destination="knowledge:*")))

    def test_missing_timestamp(self):
        self.assertIn("MISSING_TIMESTAMP", codes(variant(timestamp=None)))

    def test_naive_timestamp(self):
        self.assertIn("INVALID_TIMESTAMP",
                      codes(variant(timestamp="2026-12-20T02:00:00")))

    def test_invalid_timestamp_with_zone_suffix(self):
        self.assertIn("INVALID_TIMESTAMP",
                      codes(variant(timestamp="not-a-date+02:00")))

    def test_future_timestamp(self):
        self.assertIn("TIMESTAMP_IN_FUTURE",
                      codes(variant(timestamp="2027-01-01T00:00:00Z")))

    def test_missing_state(self):
        self.assertIn("IMPORT_WITHOUT_STATE", codes(variant(state=None)))

    def test_undeclared_state(self):
        self.assertIn("IMPORT_STATE_NOT_DECLARED",
                      codes(variant(state="whatever")))

    def test_secret_field_any_depth(self):
        doc = variant()
        doc["receipts"][0]["meta"] = [{"accessToken": "literal-value-123"}]
        self.assertIn("SECRET_LITERAL", codes(doc))

    def test_secret_api_key_camel(self):
        doc = variant()
        doc["receipts"][0]["apiKey"] = "literal-value-123"
        self.assertIn("SECRET_LITERAL", codes(doc))

    def test_secret_pattern_in_free_text(self):
        doc = variant()
        doc["receipts"][0]["note"] = "ghp_" + "A" * 12
        self.assertIn("SECRET_LITERAL", codes(doc))

    def test_redacted_placeholder_exempt(self):
        doc = variant()
        doc["receipts"][0]["apiKey"] = "[redacted]"
        self.assertEqual(codes(doc), [])

    def test_empty_document(self):
        self.assertIn("IMPORT_RECEIPT_EMPTY", codes({}))
        self.assertIn("IMPORT_RECEIPT_EMPTY", codes({"receipts": []}))

    def test_duplicate_receipt_id(self):
        doc = {"receipts": [CLEAN, dict(CLEAN)]}
        self.assertIn("DUPLICATE_RECEIPT_ID", codes(doc))

    def test_missing_file_exit_2(self):
        code, found = check_file("/nonexistent/i450.json")
        self.assertEqual(code, 2)
        self.assertEqual(found, ["UNREADABLE_INPUT"])

    def test_duplicate_json_keys_exit_2(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "dup.json"
            path.write_text('{"actor":"a","actor":"b"}', encoding="utf-8")
            code, _ = check_file(str(path))
            self.assertEqual(code, 2)

    def test_cli_clean_and_planted(self):
        here = Path(__file__).resolve().parent
        guard = here / "knowledge_import_receipt_guard.py"
        clean = subprocess.run(
            [sys.executable, str(guard), str(here / "samples/clean.json")],
            capture_output=True, text=True)
        self.assertEqual(clean.returncode, 0, clean.stdout)
        planted = subprocess.run(
            [sys.executable, str(guard), str(here / "samples/planted.json")],
            capture_output=True, text=True)
        self.assertEqual(planted.returncode, 1, planted.stdout)
        payload = json.loads(planted.stdout)
        self.assertEqual(len(payload["codes"]), 8)
        self.assertNotIn("literal-planted-value", planted.stdout)


if __name__ == "__main__":
    unittest.main()
