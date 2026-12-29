import copy
import json
import os
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from read_receipt_optout_guard import SURFACES, check  # noqa: E402

CLEAN = json.load(open(os.path.join(HERE, "samples", "clean.json")))


def variant(mut):
    data = copy.deepcopy(CLEAN)
    mut(data)
    return check(data)


class GuardTests(unittest.TestCase):
    def test_clean_sample_passes(self):
        self.assertEqual(check(copy.deepcopy(CLEAN)), [])

    def test_opt_out_receipt_leaks_on_each_surface(self):
        for i, _ in enumerate(SURFACES):
            def mut(d, i=i):
                d["surfaces"][i]["receipts"].append(
                    {"reader_id": "u1", "message_id": "m9",
                     "read_at": "2026-12-28T11:00:00Z"})
            self.assertIn("OPT_OUT_LEAK", variant(mut), SURFACES[i])

    def test_opt_out_in_aggregate_count_leaks(self):
        def mut(d):
            d["surfaces"][2]["counted_reader_ids"] = ["u1"]
        self.assertEqual(variant(mut), ["OPT_OUT_COUNT_LEAK"])

    def test_opt_in_receipt_is_allowed_everywhere(self):
        def mut(d):
            for s in d["surfaces"]:
                s["receipts"] = [{"reader_id": "u2", "message_id": "m1",
                                  "read_at": "2026-12-28T10:00:00Z"}]
                s["counted_reader_ids"] = ["u2"]
        self.assertEqual(variant(mut), [])

    def test_missing_surface_fails_closed(self):
        def mut(d):
            d["surfaces"] = d["surfaces"][:-1]
        self.assertEqual(variant(mut), ["MISSING_SURFACE"])

    def test_unknown_and_duplicate_surface(self):
        def mut(d):
            d["surfaces"].append({"surface": "sms", "receipts": []})
            d["surfaces"].append(copy.deepcopy(d["surfaces"][0]))
        self.assertEqual(variant(mut),
                         ["DUPLICATE_SURFACE", "UNKNOWN_SURFACE"])

    def test_unknown_reader_fails_closed(self):
        def mut(d):
            d["surfaces"][0]["receipts"][0]["reader_id"] = "ghost"
        self.assertEqual(variant(mut), ["UNKNOWN_READER"])

    def test_non_exact_opt_values_never_coerce(self):
        for bad in (False, True, "false", "OPT_OUT", None, 0):
            def mut(d, bad=bad):
                d["users"]["u1"]["read_receipts"] = bad
            self.assertIn("INVALID_OPT_VALUE", variant(mut), repr(bad))

    def test_malformed_receipts(self):
        for bad in ({"reader_id": "u2"},
                    {"reader_id": "u2", "message_id": "m1", "read_at": ""},
                    {"reader_id": 7, "message_id": "m1", "read_at": "t"},
                    "u2"):
            def mut(d, bad=bad):
                d["surfaces"][0]["receipts"] = [bad]
            self.assertIn("MALFORMED_RECEIPT", variant(mut), repr(bad))

    def test_malformed_top_level(self):
        self.assertEqual(check([]), ["MALFORMED_INPUT"])
        self.assertEqual(check({"users": {}}), ["MALFORMED_INPUT"])
        extra = copy.deepcopy(CLEAN)
        extra["debug"] = True
        self.assertEqual(check(extra), ["MALFORMED_INPUT"])

    def test_planted_sample_codes(self):
        planted = json.load(open(os.path.join(HERE, "samples",
                                              "planted.json")))
        self.assertEqual(check(planted),
                         ["MALFORMED_RECEIPT", "MISSING_SURFACE",
                          "OPT_OUT_COUNT_LEAK", "OPT_OUT_LEAK",
                          "UNKNOWN_READER"])

    def test_placeholder_reader_rejected(self):
        def mut(d):
            d["users"]["tbd"] = {"read_receipts": "opt_in"}
            d["surfaces"][0]["receipts"][0]["reader_id"] = "tbd"
        self.assertIn("PLACEHOLDER_READER", variant(mut))
        for bad in ("TODO", " placeholder ", "u-tbd", "xxx"):
            def mut2(d, bad=bad):
                d["users"][bad] = {"read_receipts": "opt_in"}
            self.assertIn("PLACEHOLDER_READER", variant(mut2), bad)

    def test_read_at_must_be_timezone_aware_timestamp(self):
        for bad in ("not-a-date", "2026-12-28", "2026-12-28T10:00:00",
                    "2026-12-28 10:00:00Z"):
            def mut(d, bad=bad):
                d["surfaces"][0]["receipts"][0]["read_at"] = bad
            self.assertIn("MALFORMED_RECEIPT", variant(mut), bad)
        def ok(d):
            d["surfaces"][0]["receipts"][0]["read_at"] = \
                "2026-12-28T12:00:00+02:00"
        self.assertEqual(variant(ok), [])

    def test_secret_literal_in_free_field_rejected(self):
        for bad in ("Bearer abcdefgh12345678", "sk-abcdefgh12345678",
                    "ghp_abcdefgh12345678"):
            def mut(d, bad=bad):
                d["surfaces"][0]["receipts"][0]["message_id"] = bad
            self.assertIn("SECRET_LITERAL_PRESENT", variant(mut), bad[:6])
        def ok(d):
            d["surfaces"][0]["receipts"][0]["message_id"] = "[redacted]"
        self.assertEqual(variant(ok), [])

    def test_duplicate_counted_reader_rejected(self):
        def mut(d):
            d["surfaces"][0]["counted_reader_ids"] = ["u2", "u2"]
        self.assertEqual(variant(mut), ["DUPLICATE_COUNTED_READER"])

    def run_cli(self, path):
        return subprocess.run(
            [sys.executable,
             os.path.join(HERE, "read_receipt_optout_guard.py"), path],
            capture_output=True, text=True)

    def test_cli_exit_codes(self):
        ok = self.run_cli(os.path.join(HERE, "samples", "clean.json"))
        self.assertEqual((ok.returncode, "OK" in ok.stdout), (0, True))
        bad = self.run_cli(os.path.join(HERE, "samples", "planted.json"))
        self.assertEqual(bad.returncode, 1)
        self.assertIn("OPT_OUT_LEAK", bad.stdout)
        missing = self.run_cli(os.path.join(HERE, "samples", "nope.json"))
        self.assertEqual(missing.returncode, 2)

    def test_cli_duplicate_json_key_fails_closed(self):
        with tempfile.NamedTemporaryFile(
                "w", suffix=".json", delete=False) as fh:
            fh.write('{"users": {}, "users": {}, "surfaces": []}')
            path = fh.name
        try:
            r = self.run_cli(path)
            self.assertEqual(r.returncode, 1)
            self.assertIn("MALFORMED_INPUT", r.stdout)
        finally:
            os.unlink(path)

    def test_cli_broken_json_is_error_not_pass(self):
        with tempfile.NamedTemporaryFile(
                "w", suffix=".json", delete=False) as fh:
            fh.write("{not json")
            path = fh.name
        try:
            self.assertEqual(self.run_cli(path).returncode, 2)
        finally:
            os.unlink(path)


if __name__ == "__main__":
    unittest.main()
