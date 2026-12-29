#!/usr/bin/env python3
"""Planted tests for knowledge_size_guard.py (I-336). Run: python3 -m unittest -v"""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from knowledge_size_guard import TOTAL_LIMIT, FILE_LIMIT, InvalidInput, check

MB = 1024 * 1024


def f(name, size):
    return {"name": name, "bytes": size}


class GuardTests(unittest.TestCase):
    def test_small_list_passes(self):
        r = check([f("a.md", 100), f("b.md", 200)])
        self.assertTrue(r["ok"]); self.assertEqual(r["total_bytes"], 300)
        self.assertEqual(r["file_count"], 2)

    def test_empty_list_passes(self):
        self.assertTrue(check([])["ok"])

    def test_count_over_200_is_never_a_violation(self):
        r = check([f(f"file-{i}.md", 10) for i in range(2412)])
        self.assertTrue(r["ok"]); self.assertEqual(r["file_count"], 2412)

    def test_total_over_200mb_fails(self):
        r = check([f(f"f{i}.bin", 19 * MB) for i in range(11)])  # 209 MB total
        self.assertFalse(r["ok"])
        self.assertIn("total_too_large", [v["rule"] for v in r["violations"]])

    def test_total_exactly_at_limit_passes_one_byte_over_fails(self):
        at = [f(f"f{i}.bin", FILE_LIMIT) for i in range(10)]  # exactly 200 MiB
        self.assertTrue(check(at)["ok"])
        over = at + [f("extra.bin", 1)]
        r = check(over); self.assertFalse(r["ok"])
        self.assertIn("total_too_large", [v["rule"] for v in r["violations"]])

    def test_single_file_over_20mb_fails(self):
        r = check([f("big.bin", FILE_LIMIT + 1)])
        self.assertFalse(r["ok"])
        self.assertEqual([v["rule"] for v in r["violations"]], ["file_too_large"])

    def test_single_file_exactly_20mb_passes(self):
        self.assertTrue(check([f("exact.bin", FILE_LIMIT)])["ok"])

    def test_duplicate_name_fails(self):
        r = check([f("a.md", 1), f("a.md", 2)])
        self.assertFalse(r["ok"])
        self.assertIn("duplicate_name", [v["rule"] for v in r["violations"]])

    def test_duplicate_name_case_insensitive_fails(self):
        r = check([f("Report.md", 1), f("report.MD", 2)])
        self.assertFalse(r["ok"])
        self.assertIn("duplicate_name", [v["rule"] for v in r["violations"]])

    def test_items_wrapper_and_size_string(self):
        r = check({"items": [{"name": "a.md", "size": "3 KB"},
                             {"name": "b.md", "size_bytes": 512}]})
        self.assertTrue(r["ok"]); self.assertEqual(r["total_bytes"], 3 * 1024 + 512)

    def test_missing_size_fails_closed(self):
        with self.assertRaises(InvalidInput):
            check([{"name": "note-without-size"}])

    def test_negative_and_bool_and_float_sizes_fail_closed(self):
        for bad in (-1, True, 1.5, "lots"):
            with self.assertRaises(InvalidInput, msg=repr(bad)):
                check([{"name": "x.md", "bytes": bad}])

    def test_missing_or_blank_name_fails_closed(self):
        for bad in ({"bytes": 1}, {"name": "  ", "bytes": 1}, {"name": 7, "bytes": 1}):
            with self.assertRaises(InvalidInput, msg=repr(bad)):
                check([bad])

    def test_bad_top_level_fails_closed(self):
        for bad in (42, "x", {"nope": []}, {"items": "x"}):
            with self.assertRaises(InvalidInput, msg=repr(bad)):
                check(bad)

    def _cli(self, text):
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as t:
            t.write(text); path = t.name
        p = subprocess.run([sys.executable,
                            str(Path(__file__).parent / "knowledge_size_guard.py"), path],
                           capture_output=True, text=True)
        return p.returncode, json.loads(p.stdout)

    def test_cli_exit_codes(self):
        self.assertEqual(self._cli('[{"name":"a.md","bytes":1}]')[0], 0)
        code, out = self._cli('[{"name":"a.md","bytes":%d}]' % (FILE_LIMIT + 1))
        self.assertEqual(code, 1); self.assertFalse(out["ok"])
        self.assertEqual(self._cli("not json")[0], 2)
        self.assertEqual(self._cli('[{"name":"a.md","bytes":1,"bytes":2}]')[0], 2)
        self.assertEqual(self._cli('[{"name":"a.md"}]')[0], 2)


if __name__ == "__main__":
    unittest.main()
