import copy
import json
import subprocess
import sys
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from verify_delete_receipt import validate

HERE = Path(__file__).parent
CLEAN = json.loads((HERE / "examples/clean.json").read_text(encoding="utf-8"))["receipts"][0]
NOW = datetime(2026, 12, 29, 0, 30, tzinfo=timezone.utc)


def one(**changes):
    receipt = copy.deepcopy(CLEAN)
    receipt.update(changes)
    return validate({"receipts": [receipt]}, now=NOW)


class Guard(unittest.TestCase):
    def test_clean(self):
        self.assertEqual(validate({"receipts": [CLEAN]}, now=NOW), [])

    def test_single_object_and_list(self):
        self.assertEqual(validate(CLEAN, now=NOW), [])
        self.assertEqual(validate([CLEAN], now=NOW), [])

    def test_empty(self):
        self.assertTrue(validate({"receipts": []}, now=NOW))

    def test_bad_task(self):
        self.assertTrue(one(task="535"))

    def test_placeholder_deleter(self):
        self.assertTrue(one(deleted_by="someone other"))

    def test_missing_reason(self):
        self.assertTrue(one(reason="TODO"))

    def test_path_in_name(self):
        self.assertTrue(one(file_name="a/b.md"))

    def test_zero_bytes(self):
        self.assertTrue(one(bytes_before=0))

    def test_bool_bytes(self):
        self.assertTrue(one(bytes_before=True))

    def test_bad_sha(self):
        self.assertTrue(one(sha256_before="XYZ"))

    def test_naive_time(self):
        self.assertTrue(one(deleted_at="2026-12-29T02:15:00"))

    def test_no_verification(self):
        self.assertTrue(one(verification=None))

    def test_not_absent(self):
        receipt = copy.deepcopy(CLEAN)
        receipt["verification"]["absent_after"] = False
        self.assertTrue(validate([receipt], now=NOW))

    def test_checked_before_deleted(self):
        receipt = copy.deepcopy(CLEAN)
        receipt["verification"]["checked_at"] = "2026-12-29T02:14:00+02:00"
        self.assertTrue(validate([receipt], now=NOW))

    def test_bad_seq(self):
        receipt = copy.deepcopy(CLEAN)
        receipt["verification"]["evidence_seq"] = 0
        self.assertTrue(validate([receipt], now=NOW))

    def test_closure_claim(self):
        self.assertTrue(one(merged=True))

    def test_duplicate_file_id(self):
        self.assertTrue(validate([CLEAN, CLEAN], now=NOW))

    def test_r1_placeholder_probes(self):
        probes = [
            {"deleted_by": "somebody other"},
            {"deleted_by": "anyone"},
            {"deleted_by": "غير معروف"},
            {"deleted_by": "*"},
            {"reason": "TBD."},
            {"file_id": "*"},
            {"file_name": ".."},
        ]
        for probe in probes:
            with self.subTest(probe=probe):
                self.assertTrue(one(**probe))

    def test_r1_real_values_containing_placeholder_words_pass(self):
        self.assertEqual(one(deleted_by="Muse 20, not anyone else"), [])
        self.assertEqual(one(reason="TBD cleanup approved by Leader"), [])
        self.assertEqual(one(file_id="file-*-123"), [])
        self.assertEqual(one(file_name="..hidden-example.md"), [])

    def test_r1_future_deleted_at_rejected(self):
        self.assertTrue(one(deleted_at="2999-01-01T00:00:00+00:00"))

    def test_r1_future_checked_at_rejected(self):
        receipt = copy.deepcopy(CLEAN)
        receipt["verification"]["checked_at"] = "2999-01-01T00:00:00+00:00"
        self.assertTrue(validate([receipt], now=NOW))

    def test_r2_cf_placeholders_rejected(self):
        probes = [
            {"deleted_by": "any\u200bone"},
            {"deleted_by": "\ufeffunknown"},
            {"reason": "TBD\u200b"},
            {"file_id": "\u200b*"},
            {"file_name": "\u200b"},
            {"deleted_by": "أي\u200bًّا"},
        ]
        for probe in probes:
            with self.subTest(probe=probe):
                self.assertTrue(one(**probe))

    def test_r2_punctuation_wrapped_placeholders_rejected(self):
        probes = [
            {"deleted_by": "anyone,"},
            {"deleted_by": "(unknown)"},
            {"reason": "TBD,"},
            {"deleted_by": '"unknown"'},
            {"reason": "[TODO]"},
            {"group_id": ".."},
        ]
        for probe in probes:
            with self.subTest(probe=probe):
                self.assertTrue(one(**probe))

    def test_r2_duplicate_file_id_with_surrounding_space(self):
        spaced = copy.deepcopy(CLEAN)
        spaced["file_id"] = "  " + CLEAN["file_id"] + " \t"
        errors = validate([CLEAN, spaced], now=NOW)
        self.assertTrue(any("duplicate file_id" in e for e in errors), errors)
        other = copy.deepcopy(CLEAN)
        other["file_id"] = " " + CLEAN["file_id"] + "-other "
        self.assertEqual(validate([CLEAN, other], now=NOW), [])

    def test_r2_real_values_still_pass(self):
        self.assertEqual(one(deleted_by="Muse 20, (reviewer)"), [])
        self.assertEqual(one(reason="TBD cleanup approved, by Leader"), [])
        self.assertEqual(one(file_name="report (final).md"), [])
        self.assertEqual(one(file_id=" file-*-123 "), [])
        self.assertEqual(one(deleted_by="محمد\u200cرضا"), [])

    def run_cli(self, *args):
        return subprocess.run(
            [sys.executable, str(HERE / "verify_delete_receipt.py"), *args],
            capture_output=True, text=True, check=False)

    def test_cli_exit_codes(self):
        self.assertEqual(self.run_cli(str(HERE / "examples/clean.json")).returncode, 0)
        self.assertEqual(self.run_cli(str(HERE / "examples/planted.json")).returncode, 1)
        self.assertEqual(self.run_cli("/nonexistent.json").returncode, 2)
        self.assertEqual(self.run_cli().returncode, 2)

    def test_r1_receipts_not_a_list_exits_2_without_traceback(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "bad.json"
            path.write_text('{"receipts": 123}', encoding="utf-8")
            result = self.run_cli(str(path))
        self.assertEqual(result.returncode, 2)
        self.assertNotIn("Traceback", result.stderr)

    def test_r1_invalid_utf8_exits_2_without_traceback(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "bad.json"
            path.write_bytes(b'{"receipts": ["\xff"]}')
            result = self.run_cli(str(path))
        self.assertEqual(result.returncode, 2)
        self.assertNotIn("Traceback", result.stderr)


if __name__ == "__main__":
    unittest.main()
