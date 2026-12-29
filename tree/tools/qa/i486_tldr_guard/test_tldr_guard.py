#!/usr/bin/env python3
import json
import os
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tldr_guard import check_message, main

AR = "ع"  # Arabic letter


class CheckMessageTests(unittest.TestCase):
    def test_short_arabic_no_tldr_ok(self):
        self.assertEqual(check_message(AR * 100), [])

    def test_exactly_800_arabic_no_tldr_ok(self):
        self.assertEqual(check_message(AR * 800), [])

    def test_801_arabic_no_tldr_fails(self):
        v = check_message(AR * 801)
        self.assertEqual(len(v), 1)
        self.assertIn("MISSING_TLDR", v[0])

    def test_long_arabic_with_short_tldr_ok(self):
        self.assertEqual(check_message(AR * 900, "ملخص قصير"), [])

    def test_tldr_exactly_200_ok(self):
        self.assertEqual(check_message(AR * 900, AR * 200), [])

    def test_tldr_201_fails(self):
        v = check_message(AR * 900, AR * 201)
        self.assertTrue(any("TLDR_TOO_LONG" in x for x in v))

    def test_long_tldr_fails_even_for_short_message(self):
        v = check_message(AR * 10, AR * 201)
        self.assertTrue(any("TLDR_TOO_LONG" in x for x in v))

    def test_empty_tldr_counts_as_missing(self):
        v = check_message(AR * 801, "   ")
        self.assertTrue(any("MISSING_TLDR" in x for x in v))

    def test_long_english_no_tldr_ok_per_spec(self):
        self.assertEqual(check_message("a" * 900), [])

    def test_mixed_arabic_english_long_no_tldr_fails(self):
        v = check_message("hello " + AR * 900)
        self.assertTrue(any("MISSING_TLDR" in x for x in v))

    def test_inline_tldr_counts(self):
        self.assertEqual(check_message("TL;DR: ملخص\n" + AR * 900), [])

    def test_inline_tldr_too_long_fails(self):
        v = check_message("TL;DR: " + AR * 201 + "\n" + AR * 900)
        self.assertTrue(any("TLDR_TOO_LONG" in x for x in v))

    def test_invisible_only_tldr_counts_as_missing_r1(self):
        for inv in ("\u200b", "\ufeff", "\u200b\u2060\ufeff",
                    "\u00ad\u034f\ufe0f", " \u200d\u200c "):
            v = check_message(AR * 801, inv)
            self.assertTrue(any("MISSING_TLDR" in x for x in v), repr(inv))

    def test_invisible_plus_visible_tldr_ok_r1(self):
        self.assertEqual(check_message(AR * 801, "\u200bملخص\ufeff"), [])

    def test_inline_invisible_only_tldr_counts_as_missing_r1(self):
        v = check_message("TL;DR: \u200b\ufeff\n" + AR * 801)
        self.assertTrue(any("MISSING_TLDR" in x for x in v))

    def test_arabic_extended_b_long_no_tldr_fails_r1(self):
        for ch in ("\u0870", "\u089f"):
            v = check_message(ch * 801)
            self.assertTrue(any("MISSING_TLDR" in x for x in v), hex(ord(ch)))

    def test_arabic_extended_c_long_no_tldr_fails_r1(self):
        for ch in ("\U00010efd", "\U00010eff"):
            v = check_message(ch * 801)
            self.assertTrue(any("MISSING_TLDR" in x for x in v), hex(ord(ch)))

    def test_extended_b_c_with_tldr_ok_r1(self):
        self.assertEqual(check_message("\u0870" * 900, "ملخص"), [])
        self.assertEqual(check_message("\U00010efd" * 900, "ملخص"), [])

    def test_just_outside_extended_b_passes_per_spec_r1(self):
        self.assertEqual(check_message("\u086f" * 801), [])

    def test_invisible_only_message_fails_r1(self):
        v = check_message("\u200b" * 50, "ملخص")
        self.assertTrue(any("EMPTY_MESSAGE" in x for x in v))

    def test_empty_message_fails(self):
        self.assertTrue(any("EMPTY_MESSAGE" in x
                            for x in check_message("  ")))


class CliTests(unittest.TestCase):
    def run_cli(self, files, argv):
        with tempfile.TemporaryDirectory() as tmp:
            paths = {}
            for name, content in files.items():
                p = os.path.join(tmp, name)
                mode = "wb" if isinstance(content, bytes) else "w"
                with open(p, mode) as fh:
                    fh.write(content)
                paths[name] = p
            return main([paths[a[1:-1]] if a.startswith("{") else a for a in argv])

    def test_clean_json_exit_0(self):
        data = json.dumps({"text": AR * 900, "tldr": "ملخص"},
                          ensure_ascii=False)
        self.assertEqual(self.run_cli({"m.json": data}, ["{m.json}"]), 0)

    def test_planted_json_exit_1(self):
        data = json.dumps({"text": AR * 801}, ensure_ascii=False)
        self.assertEqual(self.run_cli({"m.json": data}, ["{m.json}"]), 1)

    def test_list_with_one_bad_exit_1(self):
        data = json.dumps([{"text": AR * 10}, {"text": AR * 801}],
                          ensure_ascii=False)
        self.assertEqual(self.run_cli({"m.json": data}, ["{m.json}"]), 1)

    def test_text_file_with_tldr_text_exit_0(self):
        rc = self.run_cli({"m.txt": AR * 900},
                          ["{m.txt}", "--tldr-text", "ملخص"])
        self.assertEqual(rc, 0)

    def test_missing_file_exit_2(self):
        self.assertEqual(main(["/nonexistent/i486-nope.txt"]), 2)

    def test_invalid_utf8_exit_2(self):
        self.assertEqual(
            self.run_cli({"m.txt": b"\xff\xfe" + AR.encode()},
                         ["{m.txt}"]), 2)

    def test_bad_json_exit_2(self):
        self.assertEqual(self.run_cli({"m.json": "{nope"}, ["{m.json}"]), 2)

    def test_json_without_text_exit_2(self):
        self.assertEqual(
            self.run_cli({"m.json": '{"tldr": "x"}'}, ["{m.json}"]), 2)


if __name__ == "__main__":
    unittest.main()
