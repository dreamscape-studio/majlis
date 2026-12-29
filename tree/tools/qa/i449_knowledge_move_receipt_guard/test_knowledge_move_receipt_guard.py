import copy
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
from knowledge_move_receipt_guard import validate  # noqa: E402

CLEAN = {
    "receipts": [{
        "actor": "muse-13",
        "source": "knowledge:group:WJbEHTqIp36WyDvi/old/MUSE13-STATUS.md",
        "destination": "knowledge:group:WJbEHTqIp36WyDvi/new/MUSE13-STATUS.md",
        "checksum": "a" * 64,
        "moved_at": "2026-12-28T15:39:00+02:00",
        "state": "moved",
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
        self.assertIn("MOVE_WITHOUT_ACTOR", validate(mutated(actor=None)))

    def test_no_source(self):
        self.assertIn("MOVE_WITHOUT_SOURCE", validate(mutated(source=None)))

    def test_pattern_source(self):
        self.assertIn("MOVE_SOURCE_NOT_EXPLICIT",
                      validate(mutated(source="knowledge:*/old.md")))

    def test_partial_pattern_source(self):
        self.assertIn("MOVE_SOURCE_NOT_EXPLICIT",
                      validate(mutated(source="knowledge:group:*/old.md")))

    def test_no_destination(self):
        self.assertIn("MOVE_WITHOUT_DESTINATION",
                      validate(mutated(destination=None)))

    def test_pattern_destination(self):
        self.assertIn("MOVE_DESTINATION_NOT_EXPLICIT",
                      validate(mutated(destination="*.md")))

    def test_source_equals_destination(self):
        same = CLEAN["receipts"][0]["source"]
        self.assertIn("MOVE_SOURCE_EQUALS_DESTINATION",
                      validate(mutated(destination=same)))

    def test_bad_checksum(self):
        self.assertIn("MOVE_INVALID_CHECKSUM",
                      validate(mutated(checksum="abc123")))

    def test_missing_checksum(self):
        self.assertIn("MOVE_INVALID_CHECKSUM",
                      validate(mutated(checksum=None)))

    def test_sha256_prefix_checksum(self):
        self.assertEqual(validate(mutated(checksum="sha256:" + "b" * 64)), [])

    def test_naive_timestamp(self):
        self.assertIn("INVALID_TIMESTAMP",
                      validate(mutated(moved_at="2026-12-28T15:39:00")))

    def test_missing_timestamp(self):
        self.assertIn("MISSING_TIMESTAMP", validate(mutated(moved_at=None)))

    def test_z_timestamp(self):
        self.assertEqual(validate(mutated(moved_at="2026-12-28T13:39:00Z")), [])

    def test_no_state(self):
        self.assertIn("MOVE_WITHOUT_STATE", validate(mutated(state=None)))

    def test_undeclared_state(self):
        self.assertIn("MOVE_STATE_NOT_DECLARED",
                      validate(mutated(state="done-ish")))

    def test_declared_states(self):
        for state in ("moved", "completed", "pending", "failed", "rolled_back"):
            self.assertEqual(validate(mutated(state=state)), [], state)

    def test_secret_api_key(self):
        self.assertIn("SECRET_LITERAL",
                      validate(mutated(api_key="planted-secret-value")))

    def test_secret_nested_camel(self):
        self.assertIn("SECRET_LITERAL",
                      validate(mutated(meta={"accessToken": "x" * 12})))

    def test_secret_bearer_note(self):
        self.assertIn("SECRET_LITERAL",
                      validate(mutated(note="Bearer abcdefgh1234")))

    def test_placeholder_ok(self):
        self.assertEqual(validate(mutated(api_key="[redacted]")), [])

    def test_empty(self):
        self.assertEqual(validate({"receipts": []}), ["MOVE_RECEIPT_EMPTY"])

    def test_bare_list(self):
        self.assertEqual(validate(copy.deepcopy(CLEAN["receipts"])), [])

    def test_cli_clean_planted_missing(self):
        guard = str(HERE / "knowledge_move_receipt_guard.py")
        with tempfile.TemporaryDirectory() as tmp:
            clean = Path(tmp) / "clean.json"
            clean.write_text(json.dumps(CLEAN))
            planted = Path(tmp) / "planted.json"
            planted.write_text(json.dumps(mutated(actor=None, state="done-ish")))
            self.assertEqual(
                subprocess.run([sys.executable, guard, str(clean)]).returncode, 0)
            self.assertEqual(
                subprocess.run([sys.executable, guard, str(planted)]).returncode, 1)
            self.assertEqual(
                subprocess.run(
                    [sys.executable, guard, str(Path(tmp) / "nope.json")]
                ).returncode, 2)


if __name__ == "__main__":
    unittest.main()
