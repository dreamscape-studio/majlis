#!/usr/bin/env python3
import json, subprocess, sys, tempfile, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from knowledge_restore_receipt_guard import check_document, check_file, main

FP = "a" * 64
GOOD = {"id": "kr-1", "actor": "user-42", "scope": "knowledge:file:notes.md",
        "status": "restored", "timestamp": "2026-12-28T12:00:00+02:00",
        "source_sha256": FP, "target_sha256": FP}

def variant(**kw):
    d = dict(GOOD); d.update(kw); return {"receipts": [d]}

class GuardTests(unittest.TestCase):
    def test_clean(self): self.assertEqual(check_document(variant()), [])
    def test_each_declared_status(self):
        for s in ("restored","completed","confirmed","verified"):
            self.assertEqual(check_document(variant(status=s)), [], s)
    def test_missing_actor(self):
        d=variant(); del d["receipts"][0]["actor"]
        self.assertIn("KNOWLEDGE_RESTORE_WITHOUT_ACTOR", check_document(d))
    def test_placeholder_actor(self):
        self.assertIn("KNOWLEDGE_RESTORE_WITHOUT_ACTOR", check_document(variant(actor="unknown")))
    def test_missing_scope(self):
        d=variant(); del d["receipts"][0]["scope"]
        self.assertIn("KNOWLEDGE_RESTORE_WITHOUT_SCOPE", check_document(d))
    def test_wildcard_scope(self):
        for s in ("*","all","any","knowledge:*","knowledge:file:*"):
            self.assertIn("KNOWLEDGE_RESTORE_SCOPE_NOT_EXPLICIT", check_document(variant(scope=s)), s)
    def test_missing_status(self):
        d=variant(); del d["receipts"][0]["status"]
        self.assertIn("KNOWLEDGE_RESTORE_WITHOUT_STATUS", check_document(d))
    def test_undeclared_status(self):
        self.assertIn("KNOWLEDGE_RESTORE_STATUS_NOT_DECLARED", check_document(variant(status="pending")))
    def test_missing_timestamp(self):
        d=variant(); del d["receipts"][0]["timestamp"]
        self.assertIn("MISSING_TIMESTAMP", check_document(d))
    def test_naive_timestamp(self):
        self.assertIn("INVALID_TIMESTAMP", check_document(variant(timestamp="2026-12-28T12:00:00")))
    def test_garbage_timestamp(self):
        self.assertIn("INVALID_TIMESTAMP", check_document(variant(timestamp="yesterday")))
    def test_z_timestamp_ok(self):
        self.assertEqual(check_document(variant(timestamp="2026-12-28T10:00:00Z")), [])
    def test_future_timestamp(self):
        self.assertIn("TIMESTAMP_IN_FUTURE", check_document(variant(timestamp="2999-01-01T00:00:00Z")))
    def test_restored_at_alias(self):
        d=variant(); d["receipts"][0]["restored_at"]=d["receipts"][0].pop("timestamp")
        self.assertEqual(check_document(d), [])
    def test_missing_source_fingerprint(self):
        d=variant(); del d["receipts"][0]["source_sha256"]
        self.assertIn("KNOWLEDGE_RESTORE_WITHOUT_SOURCE_FINGERPRINT", check_document(d))
    def test_missing_target_fingerprint(self):
        d=variant(); del d["receipts"][0]["target_sha256"]
        self.assertIn("KNOWLEDGE_RESTORE_WITHOUT_TARGET_FINGERPRINT", check_document(d))
    def test_invalid_fingerprints(self):
        self.assertIn("KNOWLEDGE_RESTORE_SOURCE_FINGERPRINT_INVALID",
                      check_document(variant(source_sha256="xyz")))
        self.assertIn("KNOWLEDGE_RESTORE_TARGET_FINGERPRINT_INVALID",
                      check_document(variant(target_sha256="b"*63)))
    def test_fingerprint_mismatch(self):
        self.assertIn("KNOWLEDGE_RESTORE_FINGERPRINT_MISMATCH",
                      check_document(variant(target_sha256="b"*64)))
    def test_fingerprint_case_insensitive_match(self):
        self.assertEqual(check_document(variant(target_sha256="A"*64)), [])
    def test_empty_document(self):
        self.assertIn("MISSING_RECEIPT", check_document({}))
        self.assertIn("MISSING_RECEIPT", check_document({"receipts": []}))
    def test_duplicate_id(self):
        self.assertIn("DUPLICATE_RECEIPT_ID", check_document({"receipts":[GOOD,dict(GOOD)]}))
    def test_secret_field_nested_normalized_key(self):
        d=variant(); d["receipts"][0]["meta"]={"api-key":"live-value-123"}
        self.assertIn("SECRET_LITERAL", check_document(d))
    def test_secret_pattern_in_note(self):
        d=variant(); d["receipts"][0]["note"]="token=<redacted>"
        self.assertIn("SECRET_LITERAL", check_document(d))
    def test_secret_placeholder_ok(self):
        d=variant(); d["receipts"][0]["token"]="redacted"
        self.assertEqual(check_document(d), [])
    def test_single_receipt_document(self):
        self.assertEqual(check_document(dict(GOOD)), [])
    def test_missing_file_exit2(self):
        code,codes=check_file("/nonexistent/i439.json")
        self.assertEqual((code,codes),(2,["UNREADABLE_INPUT"]))
    def test_invalid_json_and_duplicate_keys_exit2(self):
        with tempfile.TemporaryDirectory() as td:
            p=Path(td)/"x.json"; p.write_text("{bad")
            self.assertEqual(check_file(p)[0],2)
            p.write_text('{"a":1,"a":2}')
            self.assertEqual(check_file(p)[0],2)
            p.write_text("")
            self.assertEqual(check_file(p)[0],2)
    def test_cli_clean_planted_missing(self):
        here=Path(__file__).parent
        for name,want in (("clean.json",0),("planted.json",1)):
            r=subprocess.run([sys.executable,str(here/"knowledge_restore_receipt_guard.py"),
                              str(here/"samples"/name)],capture_output=True,text=True)
            self.assertEqual(r.returncode,want,name)
            json.loads(r.stdout)
        r=subprocess.run([sys.executable,str(here/"knowledge_restore_receipt_guard.py"),
                          str(here/"samples"/"nope.json")],capture_output=True,text=True)
        self.assertEqual(r.returncode,2)
    def test_no_args_exit2(self):
        self.assertEqual(main(["prog"]),2)

if __name__ == "__main__":
    unittest.main()
