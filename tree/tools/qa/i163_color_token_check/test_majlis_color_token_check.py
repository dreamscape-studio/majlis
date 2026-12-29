"""Behaviour tests for majlis_color_token_check."""

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from majlis_color_token_check import (
    PALETTE_FILE, canonical_name, compare, read_palette, run)

APPROVED = read_palette(PALETTE_FILE.read_text(encoding="utf-8"))
GOOD_DART = ("static const navy950 = Color(0xFF0A1628);\n"
             "static const gold300 = Color(0xFFE3C565);\n")
GOOD_CSS = ":root { --navy-950: #0A1628; --gold-300: #e3c565; }"


class PaletteFileTests(unittest.TestCase):
    def test_approved_values(self):
        self.assertEqual(APPROVED["navy-950"], "#0A1628")
        self.assertEqual(APPROVED["navy-700"], "#12315E")
        self.assertEqual(APPROVED["gold-500"], "#C9A227")
        self.assertEqual(len(APPROVED), 7)

    def test_repeated_key_refused(self):
        text = '{"palette": {"navy-950": "#0A1628", "navy-950": "#000000"}}'
        with self.assertRaises(ValueError):
            read_palette(text)

    def test_extra_field_refused(self):
        text = '{"palette": {"navy-950": "#0A1628"}, "extra": true}'
        with self.assertRaises(ValueError):
            read_palette(text)

    def test_bad_value_refused(self):
        with self.assertRaises(ValueError):
            read_palette('{"palette": {"navy-950": "navy"}}')


class NamingTests(unittest.TestCase):
    def test_variants(self):
        self.assertEqual(canonical_name("navy950"), "navy-950")
        self.assertEqual(canonical_name("--gold-300"), "gold-300")
        self.assertEqual(canonical_name("majlisGold500"), "gold-500")

    def test_unrelated(self):
        self.assertIsNone(canonical_name("surface"))
        self.assertIsNone(canonical_name("gold"))


class ComparisonTests(unittest.TestCase):
    def test_matching_documents(self):
        docs = {"a.dart": GOOD_DART, "b.css": GOOD_CSS}
        self.assertEqual(compare(docs, APPROVED), [])

    def test_dart_value_changed(self):
        docs = {"a.dart": "static const navy950 = Color(0xFF0A1629);"}
        self.assertTrue(compare(docs, APPROVED)[0].startswith("DRIFT"))

    def test_css_value_changed(self):
        docs = {"b.css": ":root { --gold-500: #C9A228; }"}
        self.assertTrue(compare(docs, APPROVED)[0].startswith("DRIFT"))

    def test_shade_outside_palette(self):
        docs = {"b.css": ":root { --navy-600: #123456; }"}
        self.assertTrue(compare(docs, APPROVED)[0].startswith(
            "NOT_IN_PALETTE"))

    def test_repeated_within_document(self):
        docs = {"b.css": ":root { --navy-950: #0A1628;"
                         " --navy-950: #0A1628; }"}
        self.assertTrue(compare(docs, APPROVED)[0].startswith("REPEATED"))

    def test_translucent_dart_refused(self):
        docs = {"a.dart": "static const gold500 = Color(0x80C9A227);"}
        self.assertTrue(compare(docs, APPROVED)[0].startswith("NOT_OPAQUE"))

    def test_css_rgb_spelling(self):
        docs = {"b.css": ":root { --navy-950: rgb(10, 22, 40); }"}
        self.assertEqual(compare(docs, APPROVED), [])

    def test_css_translucent_refused(self):
        docs = {"b.css": ":root { --navy-950: rgba(10, 22, 40, 0.5); }"}
        self.assertTrue(compare(docs, APPROVED)[0].startswith("NOT_OPAQUE"))

    def test_dart_argb_spelling(self):
        docs = {"a.dart":
                "static const navy950 = Color.fromARGB(255, 10, 22, 40);"}
        self.assertEqual(compare(docs, APPROVED), [])

    def test_named_css_colour_refused(self):
        docs = {"b.css": ":root { --gold-300: goldenrod; }"}
        self.assertTrue(compare(docs, APPROVED)[0].startswith("BAD_VALUE"))

    def test_absent_tokens_reported(self):
        problems = compare({"b.css": GOOD_CSS}, APPROVED, True)
        self.assertEqual(len(problems), 5)
        self.assertTrue(all(p.startswith("ABSENT") for p in problems))

    def test_bundled_examples_complete(self):
        folder = Path(__file__).parent / "examples"
        docs = {str(p): p.read_text(encoding="utf-8")
                for p in sorted(folder.iterdir())}
        self.assertEqual(compare(docs, APPROVED, True), [])

    def test_other_colours_left_alone(self):
        docs = {"b.css": ":root { --surface: #FFFFFF; }"}
        self.assertEqual(compare(docs, APPROVED), [])


class CommandLineTests(unittest.TestCase):
    def test_examples_pass(self):
        folder = Path(__file__).parent / "examples"
        result = run(["--require-all",
                      str(folder / "palette_tokens.dart"),
                      str(folder / "palette_tokens.css")])
        self.assertEqual(result, 0)

    def test_no_arguments(self):
        self.assertEqual(run([]), 2)


class SpacedAndUnparsedFormTests(unittest.TestCase):
    """I-163 R1: spaced forms parse; unparsed known tokens fail closed."""

    def test_spaced_color_drift_seen(self):
        docs = {"a.dart": "static const navy950 = Color( 0xFF0A1629 );"}
        self.assertTrue(compare(docs, APPROVED)[0].startswith("DRIFT"))

    def test_spaced_color_correct_passes(self):
        docs = {"a.dart": "static const navy950 = Color(\n 0xFF0A1628 );"}
        self.assertEqual(compare(docs, APPROVED), [])

    def test_spaced_from_argb_drift_seen(self):
        docs = {"a.dart": "static const navy950 = "
                          "Color.fromARGB( 255 , 10 , 22 , 41 );"}
        self.assertTrue(compare(docs, APPROVED)[0].startswith("DRIFT"))

    def test_spaced_from_argb_correct_passes(self):
        docs = {"a.dart": "static const navy950 = "
                          "Color . fromARGB ( 255, 10, 22, 40 );"}
        self.assertEqual(compare(docs, APPROVED), [])

    def test_css_without_final_semicolon_drift_seen(self):
        docs = {"b.css": ":root { --navy-950: #0A1629 }"}
        self.assertTrue(compare(docs, APPROVED)[0].startswith("DRIFT"))

    def test_css_without_final_semicolon_correct_passes(self):
        docs = {"b.css": ":root { --navy-950: rgb( 10 , 22 , 40 ) }"}
        self.assertEqual(compare(docs, APPROVED), [])

    def test_unparsed_dart_known_token_bad_value(self):
        for text in ("static const navy950 = Color(0xFF0A162);",
                     "static const navy950 = Colors.navy;",
                     "static const gold500 = Color(0xFFC9A227).withAlpha(9);"):
            docs = {"a.dart": text}
            self.assertTrue(
                compare(docs, APPROVED)[0].startswith("BAD_VALUE"), text)

    def test_unparsed_css_known_token_bad_value(self):
        docs = {"b.css": ":root { --navy-950: var(--other) }"}
        self.assertTrue(compare(docs, APPROVED)[0].startswith("BAD_VALUE"))


class CommandLineFormTests(unittest.TestCase):
    """Each R1 form exercised through the real CLI process."""

    def _cli(self, name, text):
        folder = Path(__file__).parent
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / name
            target.write_text(text, encoding="utf-8")
            done = subprocess.run(
                [sys.executable, str(folder / "majlis_color_token_check.py"),
                 str(target)], capture_output=True, text=True)
        return done.returncode, done.stdout

    def test_cli_spaced_color(self):
        code, out = self._cli(
            "a.dart", "static const navy950 = Color( 0xFF0A1629 );")
        self.assertEqual(code, 1)
        self.assertIn("DRIFT", out)

    def test_cli_spaced_from_argb(self):
        code, out = self._cli(
            "a.dart", "static const navy950 = "
                      "Color.fromARGB( 255 , 10 , 22 , 41 );")
        self.assertEqual(code, 1)
        self.assertIn("DRIFT", out)

    def test_cli_css_no_final_semicolon(self):
        code, out = self._cli("b.css", ":root { --navy-950: #0A1629 }")
        self.assertEqual(code, 1)
        self.assertIn("DRIFT", out)

    def test_cli_unparsed_known_token(self):
        code, out = self._cli(
            "a.dart", "static const navy950 = Color(0xFF0A162);")
        self.assertEqual(code, 1)
        self.assertIn("BAD_VALUE", out)

    def test_cli_spaced_correct_forms_pass(self):
        code, out = self._cli(
            "a.dart", "static const navy950 = Color( 0xFF0A1628 );\n"
                      "static const gold300 = "
                      "Color.fromARGB( 255 , 227 , 197 , 101 );")
        self.assertEqual(code, 0, out)


if __name__ == "__main__":
    unittest.main()
