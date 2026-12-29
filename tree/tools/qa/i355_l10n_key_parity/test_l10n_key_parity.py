#!/usr/bin/env python3
"""Tests for l10n_key_parity (I-355). Run: python3 -m unittest -v"""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
TOOL = HERE / "l10n_key_parity.py"
sys.path.insert(0, str(HERE))
import l10n_key_parity as parity  # noqa: E402


class CliCase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def write(self, name, content):
        path = self.dir / name
        path.write_text(content if isinstance(content, str)
                        else json.dumps(content), encoding="utf-8")
        return str(path)

    def run_tool(self, reference, *locales):
        cmd = [sys.executable, str(TOOL), "--reference", reference]
        for locale in locales:
            cmd += ["--locale", locale]
        proc = subprocess.run(cmd, capture_output=True, text=True)
        return proc.returncode, json.loads(proc.stdout)


class TestParity(CliCase):
    def test_nested_parity_passes(self):
        ref = self.write("en.json", {"app": {"title": "Hi"}, "ok": "OK"})
        ar = self.write("ar.json", {"app": {"title": "مرحبا"}, "ok": "حسنًا"})
        code, out = self.run_tool(ref, ar)
        self.assertEqual(code, 0)
        self.assertTrue(out["ok"])
        self.assertEqual(out["reference_keys"], 2)

    def test_missing_and_extra(self):
        ref = self.write("en.json", {"a": "A", "b": {"c": "C"}})
        ar = self.write("ar.json", {"a": "أ", "d": "د"})
        code, out = self.run_tool(ref, ar)
        self.assertEqual(code, 1)
        issues = out["locales"][ar]
        self.assertEqual(issues["missing"], ["b.c"])
        self.assertEqual(issues["extra"], ["d"])

    def test_empty_variants(self):
        ref = self.write("en.json",
                         {"a": "A", "b": "B", "c": "C", "d": "D", "e": "E"})
        ar = self.write("ar.json",
                        {"a": "", "b": "  ", "c": None, "d": [], "e": {}})
        code, out = self.run_tool(ref, ar)
        self.assertEqual(code, 1)
        self.assertEqual(out["locales"][ar]["empty"],
                         ["a", "b", "c", "d", "e"])

    def test_empty_reference_flagged(self):
        ref = self.write("en.json", {"a": ""})
        ar = self.write("ar.json", {"a": "أ"})
        code, out = self.run_tool(ref, ar)
        self.assertEqual(code, 1)
        self.assertEqual(out["locales"][ar]["empty_reference"], ["a"])

    def test_type_mismatch(self):
        ref = self.write("en.json", {"count": "3 items", "flag": "yes"})
        ar = self.write("ar.json", {"count": 3, "flag": True})
        code, out = self.run_tool(ref, ar)
        self.assertEqual(code, 1)
        self.assertEqual(out["locales"][ar]["type_mismatch"],
                         ["count", "flag"])

    def test_multiple_locales_one_bad(self):
        ref = self.write("en.json", {"a": "A"})
        good = self.write("ar.json", {"a": "أ"})
        bad = self.write("fr.json", {})
        code, out = self.run_tool(ref, good, bad)
        self.assertEqual(code, 1)
        self.assertEqual(out["locales"][good]["missing"], [])
        self.assertEqual(out["locales"][bad]["missing"], ["a"])


class TestFailClosed(CliCase):
    def test_duplicate_key_rejected(self):
        ref = self.write("en.json", {"a": "A"})
        ar = self.write("ar.json", '{"a": "أ", "a": "ب"}')
        code, out = self.run_tool(ref, ar)
        self.assertEqual(code, 2)
        self.assertIn("duplicate key", out["error"])

    def test_nested_duplicate_key_rejected(self):
        ref = self.write("en.json", '{"x": {"a": "A", "a": "B"}}')
        ar = self.write("ar.json", {"x": {"a": "أ"}})
        code, out = self.run_tool(ref, ar)
        self.assertEqual(code, 2)
        self.assertIn("duplicate key", out["error"])

    def test_invalid_json_rejected(self):
        ref = self.write("en.json", {"a": "A"})
        ar = self.write("ar.json", "{not json")
        code, out = self.run_tool(ref, ar)
        self.assertEqual(code, 2)
        self.assertFalse(out["ok"])

    def test_non_object_top_level_rejected(self):
        ref = self.write("en.json", {"a": "A"})
        ar = self.write("ar.json", '["a"]')
        code, out = self.run_tool(ref, ar)
        self.assertEqual(code, 2)
        self.assertIn("not a JSON object", out["error"])

    def test_missing_file_rejected(self):
        ref = self.write("en.json", {"a": "A"})
        code, out = self.run_tool(ref, str(self.dir / "nope.json"))
        self.assertEqual(code, 2)
        self.assertIn("cannot read", out["error"])

    def test_locale_given_twice_rejected(self):
        ref = self.write("en.json", {"a": "A"})
        ar = self.write("ar.json", {"a": "أ"})
        code, out = self.run_tool(ref, ar, ar)
        self.assertEqual(code, 2)
        self.assertIn("twice", out["error"])


class TestUnits(unittest.TestCase):
    def test_flatten_dot_keys_and_empty_dict_leaf(self):
        flat = parity.flatten({"a": {"b": {"c": "x"}}, "d": {}})
        self.assertEqual(flat, {"a.b.c": "x", "d": {}})

    def test_bool_is_not_number(self):
        self.assertEqual(parity.leaf_type(True), "boolean")
        self.assertEqual(parity.leaf_type(1), "number")


if __name__ == "__main__":
    unittest.main()
