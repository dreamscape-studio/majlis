#!/usr/bin/env python3
"""Planted-fixture tests for hardcoded_strings.py (I-348). Stdlib only."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from hardcoded_strings import is_candidate, lex_strings, main  # noqa: E402

SCRIPT = Path(__file__).parent / "hardcoded_strings.py"


def texts(source, **kw):
    return [lit["text"] for lit in lex_strings(source)]


class LexerTests(unittest.TestCase):
    def test_basic_single_and_double(self):
        self.assertEqual(texts("var a = 'مرحبا بالعالم'; var b = \"Hello there\";"),
                         ["مرحبا بالعالم", "Hello there"])

    def test_comments_skipped_incl_nested_block(self):
        src = "// 'في تعليق'\n/* 'أ' /* 'ب' */ 'ج' */\nvar x = 'نص ظاهر';"
        self.assertEqual(texts(src), ["نص ظاهر"])

    def test_directive_uris_skipped(self):
        src = ("import 'package:flutter/material.dart';\n"
               "export 'src/foo.dart';\npart 'foo.g.dart';\n"
               "var t = 'عنوان الشاشة';")
        self.assertEqual(texts(src), ["عنوان الشاشة"])

    def test_raw_string_no_escape_no_interpolation(self):
        lits = list(lex_strings(r"var p = r'C:\path\$name';"))
        self.assertEqual(lits[0]["text"], r"C:\path\$name")
        self.assertTrue(lits[0]["raw"])
        self.assertFalse(lits[0]["interpolated"])

    def test_escapes_and_interpolation_flag(self):
        lits = list(lex_strings(r"""var s = 'It\'s $count items\nnext';"""))
        self.assertEqual(lits[0]["text"], "It's $count items\nnext")
        self.assertTrue(lits[0]["interpolated"])

    def test_triple_quoted_multiline_line_numbers(self):
        src = "var a = '''سطر أول\nسطر ثانٍ''';\nvar b = 'بعدها هنا';"
        lits = list(lex_strings(src))
        self.assertEqual(lits[0]["line"], 1)
        self.assertIn("سطر ثانٍ", lits[0]["text"])
        self.assertEqual(lits[1]["line"], 3)

    def test_adjacent_literals_separate(self):
        self.assertEqual(texts("var s = 'جزء أول ' 'جزء ثانٍ';"),
                         ["جزء أول ", "جزء ثانٍ"])

    def test_unterminated_does_not_swallow_rest(self):
        src = "var a = 'مكسور\nvar b = 'سليم هنا';"
        self.assertIn("سليم هنا", texts(src))

    def test_line_and_column(self):
        lits = list(lex_strings("void f() {\n  print('مرحبا بك');\n}"))
        self.assertEqual((lits[0]["line"], lits[0]["column"]), (2, 9))


class CandidateTests(unittest.TestCase):
    def test_candidates(self):
        for t in ["مرحبا بالعالم", "حفظ", "Hello there", "Save changes",
                  "لديك $count رسائل"]:
            self.assertTrue(is_candidate(t), t)

    def test_non_candidates(self):
        for t in ["home_title", "Save", "assets/images/logo.png",
                  "https://example.com/x", "text/html", "", "   ",
                  "12345", "package:foo/bar.dart", "en_US"]:
            self.assertFalse(is_candidate(t), t)


class CliTests(unittest.TestCase):
    def run_cli(self, *args):
        p = subprocess.run([sys.executable, str(SCRIPT), *args],
                           capture_output=True, text=True)
        return p.returncode, json.loads(p.stdout)

    def test_fixture_tree_findings_and_exit_1(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root / "a.dart").write_text(
                "import 'dart:io';\n"
                "Widget w() => Text('مرحبا بالعالم');\n"
                "var k = 'home_title';\n", encoding="utf-8")
            (root / "b.g.dart").write_text(
                "var g = 'نص مولّد هنا';\n", encoding="utf-8")
            (root / "note.txt").write_text("'ليس دارت'", encoding="utf-8")
            code, out = self.run_cli(d)
            self.assertEqual(code, 1)
            self.assertEqual(out["files_scanned"], 1)  # .g.dart skipped
            self.assertEqual(out["count"], 1)
            f = out["findings"][0]
            self.assertEqual((f["line"], f["text"]), (2, "مرحبا بالعالم"))
            code, out = self.run_cli(d, "--include-generated")
            self.assertEqual(out["files_scanned"], 2)
            self.assertEqual(out["count"], 2)
            code, out = self.run_cli(d, "--all")
            texts_all = [x["text"] for x in out["findings"]]
            self.assertIn("home_title", texts_all)
            self.assertNotIn("dart:io", texts_all)

    def test_clean_exit_0(self):
        with tempfile.TemporaryDirectory() as d:
            Path(d, "a.dart").write_text(
                "var k = 'home_title';\n", encoding="utf-8")
            code, out = self.run_cli(d)
            self.assertEqual((code, out["count"]), (0, 0))

    def test_bad_input_exit_2(self):
        code, out = self.run_cli("/nonexistent/path.dart")
        self.assertEqual(code, 2)
        self.assertIn("error", out)
        with tempfile.TemporaryDirectory() as d:
            p = Path(d, "x.txt")
            p.write_text("hi", encoding="utf-8")
            code, out = self.run_cli(str(p))
            self.assertEqual(code, 2)


class NestedInterpolationTests(unittest.TestCase):
    """R1 (Muse 15 review seq 20350): nested strings inside ${...}."""

    def test_ternary_arabic_nested_strings_one_literal(self):
        src = "var s = 'النتيجة ${cond ? \'نعم تمام\' : \'لا شكرا\'} انتهى';"
        lits = list(lex_strings(src))
        self.assertEqual(len(lits), 1)
        self.assertTrue(lits[0]["interpolated"])
        self.assertIn("نعم تمام", lits[0]["text"])
        self.assertIn("لا شكرا", lits[0]["text"])
        self.assertTrue(lits[0]["text"].endswith("انتهى"))

    def test_map_index_nested_key_kept(self):
        src = 'var s = "القيمة ${m[\'key\']} هنا"; var t = \'بعدها\';'
        self.assertEqual(texts(src), ["القيمة ${m['key']} هنا", "بعدها"])

    def test_nested_braces_and_double_quoted_inside(self):
        src = """var s = 'x ${fn({'a': "b } c"})} y';"""
        lits = list(lex_strings(src))
        self.assertEqual(len(lits), 1)
        self.assertTrue(lits[0]["text"].endswith(" y"))

    def test_unicode_escape_resolved(self):
        self.assertEqual(texts(r"var s = '\u0645\u0631\u062d\u0628\u0627';"), ["مرحبا"])
        self.assertEqual(texts(r"var s = '\u{627}';"), ["ا"])


class EmptyInputTests(unittest.TestCase):
    """R2 (Muse 15 review seq 20350): empty dir must fail closed."""

    def run_cli(self, *args):
        p = subprocess.run([sys.executable, str(SCRIPT), *args],
                           capture_output=True, text=True)
        return p.returncode, json.loads(p.stdout)

    def test_empty_dir_exit_2(self):
        with tempfile.TemporaryDirectory() as d:
            code, out = self.run_cli(d)
            self.assertEqual(code, 2)
            self.assertIn("error", out)

    def test_only_generated_dir_exit_2(self):
        with tempfile.TemporaryDirectory() as d:
            Path(d, "a.g.dart").write_text("var g='x';", encoding="utf-8")
            code, out = self.run_cli(d)
            self.assertEqual(code, 2)
            code, out = self.run_cli(d, "--include-generated")
            self.assertEqual(out["files_scanned"], 1)


if __name__ == "__main__":
    unittest.main()
