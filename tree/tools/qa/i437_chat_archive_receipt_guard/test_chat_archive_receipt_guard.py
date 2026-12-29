#!/usr/bin/env python3
"""Tests for the I-437 chat-archive receipt guard (stdlib unittest)."""

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from chat_archive_receipt_guard import check_receipt  # noqa: E402

CLEAN = {
    "actor": "user:owner",
    "scope": "chat:conv-42",
    "archived_at": "2026-12-28T15:05:00+02:00",
    "archive_state": "archived",
}


def variant(**changes):
    receipt = dict(CLEAN)
    for key, value in changes.items():
        if value is None:
            receipt.pop(key, None)
        else:
            receipt[key] = value
    return receipt


class CheckReceiptTests(unittest.TestCase):
    def test_clean_receipt_passes(self):
        self.assertEqual(check_receipt(CLEAN), [])

    def test_each_declared_state_passes(self):
        for state in ("archived", "unarchived", "pending", "failed"):
            self.assertEqual(
                check_receipt(variant(archive_state=state)), [], state)

    def test_missing_actor_rejected(self):
        self.assertIn("ARCHIVE_WITHOUT_ACTOR",
                      check_receipt(variant(actor=None)))

    def test_blank_actor_rejected(self):
        self.assertIn("ARCHIVE_WITHOUT_ACTOR",
                      check_receipt(variant(actor="  ")))

    def test_missing_scope_rejected(self):
        self.assertIn("ARCHIVE_WITHOUT_SCOPE",
                      check_receipt(variant(scope=None)))

    def test_wildcard_scope_rejected(self):
        for scope in ("*", "all", "chat:*"):
            self.assertIn("ARCHIVE_SCOPE_NOT_EXPLICIT",
                          check_receipt(variant(scope=scope)), scope)

    def test_missing_timestamp_rejected(self):
        self.assertIn("MISSING_TIMESTAMP",
                      check_receipt(variant(archived_at=None)))

    def test_naive_timestamp_rejected(self):
        self.assertIn("INVALID_TIMESTAMP", check_receipt(
            variant(archived_at="2026-12-28T15:05:00")))

    def test_garbage_timestamp_rejected(self):
        self.assertIn("INVALID_TIMESTAMP",
                      check_receipt(variant(archived_at="yesterday")))

    def test_zulu_timestamp_passes(self):
        self.assertEqual(check_receipt(
            variant(archived_at="2026-12-28T13:05:00Z")), [])

    def test_missing_state_rejected(self):
        self.assertIn("ARCHIVE_WITHOUT_STATE",
                      check_receipt(variant(archive_state=None)))

    def test_undeclared_state_rejected(self):
        self.assertIn("ARCHIVE_STATE_NOT_DECLARED",
                      check_receipt(variant(archive_state="done-ish")))

    def test_named_secret_field_rejected(self):
        receipt = variant()
        receipt["api_key"] = "live-value-123456"
        self.assertIn("SECRET_LITERAL", check_receipt(receipt))

    def test_nested_secret_field_rejected(self):
        receipt = variant()
        receipt["meta"] = {"inner": [{"password": "hunter2-value"}]}
        self.assertIn("SECRET_LITERAL", check_receipt(receipt))

    def test_bearer_pattern_rejected(self):
        receipt = variant()
        receipt["note"] = "Bearer abcdef123456"
        self.assertIn("SECRET_LITERAL", check_receipt(receipt))

    def test_placeholder_secret_allowed(self):
        receipt = variant()
        receipt["token"] = "[redacted]"
        self.assertEqual(check_receipt(receipt), [])

    def test_empty_receipt_rejected(self):
        self.assertEqual(check_receipt({}), ["MISSING_RECEIPT"])

    def test_non_dict_receipt_rejected(self):
        self.assertEqual(check_receipt([1, 2]), ["MISSING_RECEIPT"])


class CliTests(unittest.TestCase):
    def run_cli(self, payload):
        guard = Path(__file__).resolve().parent / \
            "chat_archive_receipt_guard.py"
        with tempfile.NamedTemporaryFile(
                "w", suffix=".json", delete=False) as handle:
            handle.write(payload)
            name = handle.name
        proc = subprocess.run([sys.executable, str(guard), name],
                              capture_output=True, text=True)
        return proc.returncode, json.loads(proc.stdout)

    def test_cli_clean_exit_0(self):
        code, out = self.run_cli(json.dumps(CLEAN))
        self.assertEqual(code, 0)
        self.assertTrue(out["ok"])

    def test_cli_planted_exit_1_no_secret_printed(self):
        planted = {"scope": "*", "archive_state": "done-ish",
                   "api_key": "live-value-123456"}
        code, out = self.run_cli(json.dumps(planted))
        self.assertEqual(code, 1)
        self.assertNotIn("live-value-123456", json.dumps(out))

    def test_cli_missing_file_exit_2(self):
        guard = Path(__file__).resolve().parent / \
            "chat_archive_receipt_guard.py"
        proc = subprocess.run(
            [sys.executable, str(guard), "/nonexistent/i437.json"],
            capture_output=True, text=True)
        self.assertEqual(proc.returncode, 2)

    def test_cli_invalid_json_exit_2(self):
        code, _ = self.run_cli("{not json")
        self.assertEqual(code, 2)


if __name__ == "__main__":
    unittest.main()
