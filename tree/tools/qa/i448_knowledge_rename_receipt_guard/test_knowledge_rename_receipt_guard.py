import copy
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
from knowledge_rename_receipt_guard import validate  # noqa: E402

CLEAN = {
    "receipts": [{
        "actor": "muse-15",
        "old_name": "MUSE15-STATUS.md",
        "new_name": "MUSE15-KNOWLEDGE.md",
        "destination": "knowledge:group:WJbEHTqIp36WyDvi/MUSE15-KNOWLEDGE.md",
        "checksum": "a" * 64,
        "renamed_at": "2026-12-28T15:42:00+02:00",
        "state": "renamed",
    }]
}


def mutated(**changes):
    data = copy.deepcopy(CLEAN)
    for key, value in changes.items():
        if value is None:
            data["receipts"][0].pop(key, None)
        else:
            data["receipts"][0][key] = value
    return data


class GuardTests(unittest.TestCase):
    def test_clean(self):
        self.assertEqual(validate(copy.deepcopy(CLEAN)), [])

    def test_no_actor(self):
        self.assertIn("RENAME_WITHOUT_ACTOR", validate(mutated(actor=None)))

    def test_blank_actor(self):
        self.assertIn("RENAME_WITHOUT_ACTOR", validate(mutated(actor="  ")))

    def test_no_old_name(self):
        self.assertIn("RENAME_WITHOUT_OLD_NAME",
                      validate(mutated(old_name=None)))

    def test_pattern_old_name(self):
        self.assertIn("RENAME_OLD_NAME_NOT_EXPLICIT",
                      validate(mutated(old_name="MUSE15-*.md")))

    def test_partial_pattern_old_name(self):
        self.assertIn("RENAME_OLD_NAME_NOT_EXPLICIT",
                      validate(mutated(old_name="MUSE1?-STATUS.md")))

    def test_no_new_name(self):
        self.assertIn("RENAME_WITHOUT_NEW_NAME",
                      validate(mutated(new_name=None)))

    def test_pattern_new_name(self):
        self.assertIn("RENAME_NEW_NAME_NOT_EXPLICIT",
                      validate(mutated(new_name="*.md")))

    def test_old_equals_new(self):
        self.assertIn(
            "RENAME_OLD_NAME_EQUALS_NEW_NAME",
            validate(mutated(new_name=CLEAN["receipts"][0]["old_name"])))

    def test_no_destination(self):
        self.assertIn("RENAME_WITHOUT_DESTINATION",
                      validate(mutated(destination=None)))

    def test_pattern_destination(self):
        self.assertIn("RENAME_DESTINATION_NOT_EXPLICIT",
                      validate(mutated(destination="knowledge:*/x.md")))

    def test_bad_checksum(self):
        self.assertIn("RENAME_INVALID_CHECKSUM",
                      validate(mutated(checksum="abc123")))

    def test_missing_checksum(self):
        self.assertIn("RENAME_INVALID_CHECKSUM",
                      validate(mutated(checksum=None)))

    def test_sha256_prefix_checksum(self):
        self.assertEqual(validate(mutated(checksum="sha256:" + "b" * 64)), [])

    def test_naive_timestamp(self):
        self.assertIn("INVALID_TIMESTAMP",
                      validate(mutated(renamed_at="2026-12-28T15:42:00")))

    def test_missing_timestamp(self):
        self.assertIn("MISSING_TIMESTAMP", validate(mutated(renamed_at=None)))

    def test_invalid_timestamp_suffix(self):
        self.assertIn(
            "INVALID_TIMESTAMP",
            validate(mutated(renamed_at="2026-12-28T15:42:00+02:00junk")))

    def test_invalid_timestamp_text(self):
        self.assertIn("INVALID_TIMESTAMP",
                      validate(mutated(renamed_at="not-a-time+02:00")))

    def test_z_timestamp(self):
        self.assertEqual(validate(mutated(renamed_at="2026-12-28T13:42:00Z")),
                         [])

    def test_no_state(self):
        self.assertIn("RENAME_WITHOUT_STATE", validate(mutated(state=None)))

    def test_undeclared_state_whatever(self):
        self.assertIn("RENAME_STATE_NOT_DECLARED",
                      validate(mutated(state="whatever")))

    def test_declared_states(self):
        for state in ("renamed", "completed", "pending", "failed",
                      "rolled_back"):
            self.assertEqual(validate(mutated(state=state)), [], state)

    def test_secret_api_key(self):
        self.assertIn("SECRET_LITERAL",
                      validate(mutated(api_key="planted-secret-value")))

    def test_secret_api_key_hyphen(self):
        self.assertIn("SECRET_LITERAL",
                      validate(mutated(**{"api-key": "planted-secret-value"})))

    def test_secret_nested_camel(self):
        self.assertIn("SECRET_LITERAL",
                      validate(mutated(meta={"accessToken": "x" * 12})))

    def test_secret_nested_camel_api_key(self):
        self.assertIn(
            "SECRET_LITERAL",
            validate(mutated(meta={"deep": [{"apiKey": "planted-value"}]})))

    def test_secret_bearer_note(self):
        self.assertIn("SECRET_LITERAL",
                      validate(mutated(note="Bearer plantedtoken123")))

    def test_secret_sk_note(self):
        self.assertIn("SECRET_LITERAL",
                      validate(mutated(note="key sk-planted12345 here")))

    def test_secret_ghp_note(self):
        self.assertIn("SECRET_LITERAL",
                      validate(mutated(note="key ghp_planted12345 here")))

    def test_placeholder_ok(self):
        self.assertEqual(validate(mutated(api_key="[redacted]")), [])

    def test_empty(self):
        self.assertEqual(validate({"receipts": []}),
                         ["RENAME_RECEIPT_EMPTY"])

    def test_bare_list(self):
        self.assertEqual(validate(copy.deepcopy(CLEAN["receipts"])), [])

    def test_cli_clean_planted_missing(self):
        guard = str(HERE / "knowledge_rename_receipt_guard.py")
        with tempfile.TemporaryDirectory() as tmp:
            clean = Path(tmp) / "clean.json"
            clean.write_text(json.dumps(CLEAN))
            planted = Path(tmp) / "planted.json"
            planted.write_text(json.dumps(
                mutated(actor=None, state="whatever",
                        api_key="planted-secret-value")))
            out_clean = subprocess.run(
                [sys.executable, guard, str(clean)],
                capture_output=True, text=True)
            self.assertEqual(out_clean.returncode, 0)
            self.assertEqual(json.loads(out_clean.stdout),
                             {"violations": []})
            out_planted = subprocess.run(
                [sys.executable, guard, str(planted)],
                capture_output=True, text=True)
            self.assertEqual(out_planted.returncode, 1)
            codes = json.loads(out_planted.stdout)["violations"]
            self.assertIn("RENAME_WITHOUT_ACTOR", codes)
            self.assertIn("RENAME_STATE_NOT_DECLARED", codes)
            self.assertIn("SECRET_LITERAL", codes)
            self.assertNotIn("planted-secret-value", out_planted.stdout)
            out_missing = subprocess.run(
                [sys.executable, guard, str(Path(tmp) / "nope.json")],
                capture_output=True, text=True)
            self.assertEqual(out_missing.returncode, 2)
            self.assertEqual(json.loads(out_missing.stdout),
                             {"violations": ["INPUT_UNREADABLE"]})


if __name__ == "__main__":
    unittest.main()
