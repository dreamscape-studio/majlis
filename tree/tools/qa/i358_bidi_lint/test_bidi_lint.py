import json
import subprocess
import sys
import unittest

from bidi_lint import InvalidInput, lint, load

AR = "مرحبا بالعالم"
LRE, RLE, PDF, LRO, RLO = "\u202a", "\u202b", "\u202c", "\u202d", "\u202e"
LRI, RLI, FSI, PDI = "\u2066", "\u2067", "\u2068", "\u2069"
LRM, RLM, ALM = "\u200e", "\u200f", "\u061c"


def kinds(report):
    return [i["kind"] for i in report["issues"]]


class BidiLintTests(unittest.TestCase):
    def test_clean_arabic(self):
        r = lint({"hello": AR, "bye": "إلى اللقاء"})
        self.assertTrue(r["ok"])
        self.assertEqual(r["arabic_strings"], 2)

    def test_marks_allowed(self):
        r = lint({"a": AR + RLM + " 123" + LRM, "b": ALM + AR})
        self.assertTrue(r["ok"])
        self.assertEqual(r["marks"], 3)

    def test_balanced_isolate_allowed(self):
        r = lint({"a": AR + " " + LRI + "user42" + PDI + " " + AR,
                  "b": FSI + AR + PDI, "c": RLI + AR + PDI})
        self.assertTrue(r["ok"])
        self.assertEqual(r["isolates"], 3)

    def test_nested_isolates_balanced(self):
        r = lint({"a": LRI + "x" + RLI + AR + PDI + "y" + PDI})
        self.assertTrue(r["ok"])

    def test_override_flagged_even_when_balanced(self):
        r = lint({"a": AR + RLO + "abc" + PDF})
        self.assertFalse(r["ok"])
        self.assertEqual(kinds(r), ["override_control"])
        self.assertEqual(r["issues"][0]["codepoint"], "U+202E")
        self.assertTrue(r["issues"][0]["has_arabic"])

    def test_embedding_flagged(self):
        r = lint({"a": LRE + AR + PDF, "b": RLE + AR + PDF})
        self.assertEqual(kinds(r), ["embedding_control", "embedding_control"])

    def test_unclosed_isolate(self):
        r = lint({"a": AR + LRI + "name"})
        self.assertEqual(kinds(r), ["unclosed_isolate"])

    def test_unclosed_override_also_unclosed_embedding(self):
        r = lint({"a": RLO + AR})
        self.assertEqual(kinds(r), ["override_control", "unclosed_embedding"])

    def test_stray_closers(self):
        r = lint({"a": AR + PDI, "b": AR + PDF})
        self.assertEqual(kinds(r), ["stray_pdi", "stray_pdf"])

    def test_mismatched_closer(self):
        # PDF cannot close an isolate; the isolate stays unclosed too.
        r = lint({"a": LRI + AR + PDF})
        self.assertEqual(kinds(r), ["stray_pdf", "unclosed_isolate"])

    def test_deprecated_format(self):
        r = lint({"a": AR + "\u206a"})
        self.assertEqual(kinds(r), ["deprecated_format"])

    def test_key_control(self):
        r = lint({"bad" + RLM + "key": AR})
        self.assertEqual(kinds(r), ["key_control"])

    def test_nested_paths_and_non_arabic(self):
        r = lint({"menu": {"items": ["plain", RLO + "x" + PDF]}})
        self.assertEqual(r["issues"][0]["path"], "$.menu.items[1]")
        self.assertFalse(r["issues"][0]["has_arabic"])
        self.assertEqual(r["strings_checked"], 2)

    def test_bad_input_fail_closed(self):
        for bad in (42, None, True, {}, [], {"a": 1}, {"a": None}):
            with self.assertRaises(InvalidInput):
                lint(bad)
        with self.assertRaises(InvalidInput):
            load('{"a": "x", "a": "y"}')  # duplicate key
        with self.assertRaises(ValueError):
            load("{not json")

    def test_cli_exit_codes(self):
        def run(payload):
            p = subprocess.run([sys.executable, "bidi_lint.py", "-"],
                               input=payload, capture_output=True, text=True)
            return p.returncode, json.loads(p.stdout)
        code, out = run(json.dumps({"a": AR}))
        self.assertEqual((code, out["ok"]), (0, True))
        code, out = run(json.dumps({"a": RLO + AR + PDF}))
        self.assertEqual((code, out["ok"]), (1, False))
        code, out = run("{broken")
        self.assertEqual((code, out["ok"]), (2, False))
        code, _ = run("{}")
        self.assertEqual(code, 2)


if __name__ == "__main__":
    unittest.main()
