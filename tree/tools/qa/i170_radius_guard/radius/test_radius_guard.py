#!/usr/bin/env python3
"""Tests for radius_guard. Run: python3 -m unittest test_radius_guard -v"""
import copy
import json
import tempfile
import unittest
from pathlib import Path

from radius_guard import (check, load_canonical, main, normalize_name,
                          unknown_radius_name)

CANON = load_canonical()
DART_OK = ("static const radiusSmall = 8.0;"
           " static const radiusFull = double.infinity;")
CSS_OK = ":root { --radius-small: 8px; --radius-full: 9999px; }"


def codes(findings):
    return [f.code for f in findings]


def load_variant(mutate):
    data = copy.deepcopy(CANON)
    mutate(data)
    with tempfile.TemporaryDirectory() as d:
        p = Path(d) / "c.json"
        p.write_text(json.dumps(data))
        return load_canonical(p)


class CanonicalTests(unittest.TestCase):
    def test_canonical_scale_is_m005(self):
        self.assertEqual(CANON["scale"], [8, 12, 16])
        self.assertEqual(CANON["tokens"]["radius-card"], 12)
        self.assertEqual(CANON["tokens"]["radius-full"], "full")

    def test_scale_tamper_rejected(self):
        with self.assertRaises(ValueError):
            load_variant(lambda d: d.update(scale=[8, 12, 20]))

    def test_full_token_tamper_rejected(self):
        with self.assertRaises(ValueError):
            load_variant(lambda d: d["tokens"].update({"radius-full": 9999}))

    def test_duplicate_json_key_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "c.json"
            p.write_text('{"scale": [8, 12, 16], "scale": [8]}')
            with self.assertRaises(ValueError):
                load_canonical(p)

    def test_unknown_top_level_key_rejected(self):
        with self.assertRaises(ValueError):
            load_variant(lambda d: d.update(surprise=1))


class NameTests(unittest.TestCase):
    def test_spellings_normalize(self):
        self.assertEqual(normalize_name("radiusSmall"), "radius-small")
        self.assertEqual(normalize_name("--radius-card"), "radius-card")
        self.assertEqual(normalize_name("majlisRadiusFull"), "radius-full")

    def test_non_token_names_ignored(self):
        self.assertIsNone(normalize_name("borderWidth"))
        self.assertIsNone(normalize_name("radius"))
        self.assertIsNone(unknown_radius_name("borderWidth"))
        self.assertIsNone(unknown_radius_name("radius"))

    def test_unknown_radius_names_labelled(self):
        self.assertEqual(unknown_radius_name("radiusHuge"), "radius-huge")
        self.assertEqual(unknown_radius_name("--radius-huge"), "radius-huge")
        self.assertEqual(unknown_radius_name("majlisRadiusHuge"),
                         "radius-huge")
        self.assertEqual(unknown_radius_name("hugeRadius"), "radius-huge")


class CheckTests(unittest.TestCase):
    def test_dart_and_css_agreeing_pass(self):
        self.assertEqual(check({"a.dart": DART_OK, "b.css": CSS_OK}, CANON),
                         [])

    def test_dart_drift_fails(self):
        self.assertEqual(codes(check(
            {"a.dart": "static const radiusCard = 14.0;"}, CANON)),
            ["TOKEN_DRIFT"])

    def test_css_drift_fails(self):
        self.assertEqual(codes(check(
            {"b.css": ":root { --radius-dialog: 24px; }"}, CANON)),
            ["TOKEN_DRIFT"])

    def test_full_percent_spelling_passes(self):
        self.assertEqual(check(
            {"b.css": ":root { --radius-full: 50%; }"}, CANON), [])

    def test_full_non_circle_fails(self):
        self.assertEqual(codes(check(
            {"b.css": ":root { --radius-full: 24px; }"}, CANON)),
            ["TOKEN_DRIFT"])

    def test_negative_radius_fails(self):
        self.assertEqual(codes(check(
            {"b.css": ":root { --radius-small: -8px; }"}, CANON)),
            ["BOUNDARY_VIOLATION"])

    def test_fractional_radius_fails(self):
        self.assertEqual(codes(check(
            {"a.dart": "static const radiusSmall = 8.5;"}, CANON)),
            ["INVALID_VALUE"])

    def test_duplicate_in_one_file_fails(self):
        bad = ":root { --radius-card: 12px; --radius-card: 12px; }"
        self.assertEqual(codes(check({"b.css": bad}, CANON)),
                         ["DUPLICATE_TOKEN"])

    def test_non_px_css_value_fails(self):
        self.assertEqual(codes(check(
            {"b.css": ":root { --radius-card: 0.75rem; }"}, CANON)),
            ["INVALID_VALUE"])

    def test_unknown_dart_radius_token_fails_closed(self):
        self.assertEqual(codes(check(
            {"a.dart": "static const radiusHuge = 24.0;"}, CANON)),
            ["UNKNOWN_TOKEN"])

    def test_unknown_css_radius_token_fails_closed(self):
        self.assertEqual(codes(check(
            {"b.css": ":root { --radius-huge: 24px; }"}, CANON)),
            ["UNKNOWN_TOKEN"])

    def test_unknown_token_beside_known_still_fails(self):
        bad = ":root { --radius-card: 12px; --radius-huge: 24px; }"
        self.assertEqual(codes(check({"b.css": bad}, CANON)),
                         ["UNKNOWN_TOKEN"])

    def test_huge_css_value_is_clean_drift(self):
        bad = ":root { --radius-card: " + "9" * 400 + "px; }"
        self.assertEqual(codes(check({"b.css": bad}, CANON)),
                         ["TOKEN_DRIFT"])

    def test_huge_dart_value_is_clean_drift(self):
        bad = "static const radiusCard = " + "9" * 400 + ".0;"
        self.assertEqual(codes(check({"a.dart": bad}, CANON)),
                         ["TOKEN_DRIFT"])

    def test_huge_negative_and_fractional_are_clean(self):
        neg = ":root { --radius-card: -" + "9" * 400 + "px; }"
        self.assertEqual(codes(check({"b.css": neg}, CANON)),
                         ["BOUNDARY_VIOLATION"])
        frac = ":root { --radius-card: " + "9" * 400 + ".5px; }"
        self.assertEqual(codes(check({"b.css": frac}, CANON)),
                         ["INVALID_VALUE"])

    def test_generic_border_radius_names_ignored(self):
        self.assertEqual(check(
            {"a.dart": "static const borderRadius = 24.0;"
                       " static const cornerRadius = 24.0;",
             "b.css": ":root { --border-radius: 24px; }"}, CANON), [])

    def test_duplicate_unknown_token_reported_once(self):
        bad = ":root { --radius-huge: 24px; --radius-huge: 28px; }"
        self.assertEqual(codes(check({"b.css": bad}, CANON)),
                         ["UNKNOWN_TOKEN"])

    def test_extreme_digit_count_and_leading_zeros(self):
        huge = ":root { --radius-card: " + "9" * 5000 + "px; }"
        self.assertEqual(codes(check({"b.css": huge}, CANON)),
                         ["TOKEN_DRIFT"])
        padded = ":root { --radius-card: " + "0" * 400 + "12px; }"
        self.assertEqual(check({"b.css": padded}, CANON), [])
        tiny = ":root { --radius-card: 12." + "0" * 40 + "1px; }"
        self.assertEqual(codes(check({"b.css": tiny}, CANON)),
                         ["INVALID_VALUE"])

    def test_require_all_reports_missing(self):
        findings = check({"b.css": CSS_OK}, CANON, require_all=True)
        self.assertEqual(codes(findings), ["MISSING_TOKEN"] * 2)

    def test_require_all_full_examples_pass(self):
        here = Path(__file__).parent / "examples"
        sources = {str(p): p.read_text(encoding="utf-8")
                   for p in sorted(here.iterdir())}
        self.assertEqual(check(sources, CANON, require_all=True), [])


class CliTests(unittest.TestCase):
    def test_cli_pass_and_drift_exit_codes(self):
        here = Path(__file__).parent / "examples"
        self.assertEqual(main(["--require-all",
                               str(here / "majlis_radius.dart"),
                               str(here / "majlis_radius.css")]), 0)
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "bad.css"
            p.write_text(":root { --radius-dialog: 20px; }")
            self.assertEqual(main([str(p)]), 1)

    def test_cli_missing_file_exit_2(self):
        self.assertEqual(main(["/nonexistent/nope.css"]), 2)

    def test_cli_unknown_and_huge_exit_1_no_traceback(self):
        with tempfile.TemporaryDirectory() as d:
            unknown = Path(d) / "u.css"
            unknown.write_text(":root { --radius-huge: 24px; }")
            self.assertEqual(main([str(unknown)]), 1)
            huge = Path(d) / "h.css"
            huge.write_text(":root { --radius-card: " + "9" * 400 + "px; }")
            self.assertEqual(main([str(huge)]), 1)


if __name__ == "__main__":
    unittest.main()
