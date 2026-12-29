#!/usr/bin/env python3
import copy
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from notification_consent_guard import check_document, check_file  # noqa: E402

CLEAN = {"receipts": [{
    "id": "nc-2026-12-20-01", "actor": "user:member-42",
    "scope": "majlis:announcements", "channel": "push",
    "decision": "granted", "timestamp": "2026-12-20T02:00:00+02:00"}]}


def variant(**changes):
    doc = copy.deepcopy(CLEAN)
    for key, value in changes.items():
        if value is Ellipsis:
            doc["receipts"][0].pop(key, None)
        else:
            doc["receipts"][0][key] = value
    return doc


class GuardTests(unittest.TestCase):
    def test_clean_sample_exit_0(self):
        code, codes = check_file(HERE / "samples" / "clean.json")
        self.assertEqual((code, codes), (0, []))

    def test_planted_sample_exit_1_codes(self):
        code, codes = check_file(HERE / "samples" / "planted.json")
        self.assertEqual(code, 1)
        for expected in ("CONSENT_WITHOUT_ACTOR", "CONSENT_WITHOUT_SCOPE",
                         "CONSENT_CHANNEL_NOT_DECLARED", "INVALID_TIMESTAMP",
                         "SECRET_LITERAL"):
            self.assertIn(expected, codes)

    def test_missing_file_exit_2(self):
        code, codes = check_file(HERE / "samples" / "absent.json")
        self.assertEqual((code, codes), (2, ["UNREADABLE_INPUT"]))

    def test_clean_document(self):
        self.assertEqual(check_document(CLEAN), [])

    def test_missing_actor(self):
        self.assertIn("CONSENT_WITHOUT_ACTOR",
                      check_document(variant(actor=Ellipsis)))

    def test_placeholder_actor(self):
        self.assertIn("CONSENT_WITHOUT_ACTOR",
                      check_document(variant(actor="TBD")))

    def test_missing_scope(self):
        self.assertIn("CONSENT_WITHOUT_SCOPE",
                      check_document(variant(scope="  ")))

    def test_wildcard_scope_not_explicit(self):
        self.assertIn("CONSENT_SCOPE_NOT_EXPLICIT",
                      check_document(variant(scope="*")))

    def test_missing_channel(self):
        self.assertIn("CONSENT_WITHOUT_CHANNEL",
                      check_document(variant(channel=Ellipsis)))

    def test_undeclared_channel(self):
        self.assertIn("CONSENT_CHANNEL_NOT_DECLARED",
                      check_document(variant(channel="carrier_pigeon")))

    def test_each_declared_channel_ok(self):
        for channel in ("push", "email", "sms", "in_app", "whatsapp"):
            self.assertEqual(check_document(variant(channel=channel)), [])

    def test_missing_timestamp(self):
        self.assertIn("MISSING_TIMESTAMP",
                      check_document(variant(timestamp=Ellipsis)))

    def test_naive_timestamp_invalid(self):
        self.assertIn("INVALID_TIMESTAMP", check_document(
            variant(timestamp="2026-12-20T02:00:00")))

    def test_future_timestamp(self):
        self.assertIn("TIMESTAMP_IN_FUTURE", check_document(
            variant(timestamp="2999-01-01T00:00:00Z")))

    def test_denied_decision_not_granted(self):
        self.assertIn("CONSENT_NOT_GRANTED",
                      check_document(variant(decision="denied")))

    def test_missing_decision(self):
        self.assertIn("CONSENT_WITHOUT_DECISION",
                      check_document(variant(decision=Ellipsis)))

    def test_empty_receipts_fail_closed(self):
        self.assertIn("MISSING_RECEIPT", check_document({"receipts": []}))
        self.assertIn("MISSING_RECEIPT", check_document({}))

    def test_duplicate_id(self):
        doc = copy.deepcopy(CLEAN)
        doc["receipts"].append(copy.deepcopy(doc["receipts"][0]))
        self.assertIn("DUPLICATE_RECEIPT_ID", check_document(doc))

    def test_named_secret_field_any_depth(self):
        doc = variant()
        doc["receipts"][0]["meta"] = {"nested": {"token": "literal-value-123"}}
        self.assertIn("SECRET_LITERAL", check_document(doc))

    def test_secret_placeholder_exempt(self):
        doc = variant()
        doc["receipts"][0]["meta"] = {"token": "[redacted]"}
        self.assertEqual(check_document(doc), [])

    def test_cli_batch_unreadable_dominates(self):
        with tempfile.TemporaryDirectory() as tmp:
            bad = Path(tmp) / "bad.json"
            bad.write_text("{not json", encoding="utf-8")
            proc = subprocess.run(
                [sys.executable, str(HERE / "notification_consent_guard.py"),
                 str(HERE / "samples" / "clean.json"), str(bad)],
                capture_output=True, text=True)
            self.assertEqual(proc.returncode, 2)
            self.assertEqual(json.loads(proc.stdout)["codes"],
                             ["UNREADABLE_INPUT"])

    def test_cli_output_never_echoes_secret(self):
        with tempfile.TemporaryDirectory() as tmp:
            planted = Path(tmp) / "p.json"
            doc = variant()
            doc["receipts"][0]["note"] = "token=supersecretvalue99"
            planted.write_text(json.dumps(doc), encoding="utf-8")
            proc = subprocess.run(
                [sys.executable, str(HERE / "notification_consent_guard.py"),
                 str(planted)], capture_output=True, text=True)
            self.assertEqual(proc.returncode, 1)
            self.assertNotIn("supersecretvalue99", proc.stdout + proc.stderr)


if __name__ == "__main__":
    unittest.main()
