#!/usr/bin/env python3
"""Tests for spacing_guard. Run: python3 -m unittest test_spacing_guard -v"""
import copy
import json
import tempfile
import unittest
from pathlib import Path

from spacing_guard import check, load_canonical, main, normalize_name

CANON = load_canonical()
DART_OK = "static const space4 = 4.0; static const cardPadding = 16.0;"
CSS_OK = ":root { --space-4: 4px; --card-padding: 16px; }"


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
        self.assertEqual(CANON["baseUnit"], 4)
        self.assertEqual(CANON["scale"], [4, 8, 12, 16, 24, 32, 48])
        self.assertEqual(CANON["tokens"]["card-padding"], 16)
        self.assertEqual(CANON["tokens"]["section-gap"], 24)
        self.assertEqual(CANON["tokens"]["touch-target-min"], 44)
        self.assertEqual(CANON["tokens"]["adjacent-gap-min"], 8)

    def test_scale_ordering_enforced(self):
        with self.assertRaises(ValueError):
            load_variant(lambda d: d.update(scale=[4, 12, 8, 16, 24, 32, 48]))

    def test_off_grid_step_enforced(self):
        with self.assertRaises(ValueError):
            load_variant(lambda d: d.update(scale=[4, 8, 10, 16, 24, 32, 48]))

    def test_touch_boundary_enforced(self):
        with self.assertRaises(ValueError):
            load_variant(lambda d: d["tokens"].update(
                {"touch-target-min": 40}))

    def test_duplicate_json_key_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "c.json"
            p.write_text('{"baseUnit": 4, "baseUnit": 8}')
            with self.assertRaises(ValueError):
                load_canonical(p)

    def test_unknown_top_level_key_rejected(self):
        with self.assertRaises(ValueError):
            load_variant(lambda d: d.update(surprise=1))


class NameTests(unittest.TestCase):
    def test_spellings_normalize(self):
        for raw in ("space4", "spacing4", "--space-4", "majlisSpace4"):
            self.assertEqual(normalize_name(raw), "space-4", raw)
        self.assertEqual(normalize_name("cardPadding"), "card-padding")
        self.assertEqual(normalize_name("minTouchTarget"),
                         "touch-target-min")

    def test_non_token_names_ignored(self):
        self.assertIsNone(normalize_name("fontSize"))
        self.assertIsNone(normalize_name("space"))


class CheckTests(unittest.TestCase):
    def test_dart_and_css_agreeing_pass(self):
        self.assertEqual(check({"a.dart": DART_OK, "b.css": CSS_OK}, CANON),
                         [])

    def test_dart_drift_fails(self):
        self.assertEqual(codes(check(
            {"a.dart": "static const space16 = 20.0;"}, CANON)),
            ["TOKEN_DRIFT"])

    def test_css_drift_fails(self):
        self.assertEqual(codes(check(
            {"b.css": ":root { --section-gap: 32px; }"}, CANON)),
            ["TOKEN_DRIFT"])

    def test_unknown_step_fails(self):
        self.assertEqual(codes(check(
            {"b.css": ":root { --space-20: 20px; }"}, CANON)),
            ["UNKNOWN_TOKEN"])

    def test_off_grid_value_fails(self):
        self.assertEqual(codes(check(
            {"b.css": ":root { --space-8: 10px; }"}, CANON)),
            ["OFF_GRID"])

    def test_touch_boundary_fails(self):
        self.assertEqual(codes(check(
            {"a.dart": "static const touchTargetMin = 40.0;"}, CANON)),
            ["BOUNDARY_VIOLATION"])

    def test_adjacent_gap_boundary_fails(self):
        self.assertEqual(codes(check(
            {"b.css": ":root { --adjacent-gap-min: 4px; }"}, CANON)),
            ["BOUNDARY_VIOLATION"])

    def test_duplicate_in_one_file_fails(self):
        bad = ":root { --space-8: 8px; --space-8: 8px; }"
        self.assertEqual(codes(check({"b.css": bad}, CANON)),
                         ["DUPLICATE_TOKEN"])

    def test_fractional_value_fails(self):
        self.assertEqual(codes(check(
            {"a.dart": "static const space4 = 4.5;"}, CANON)),
            ["INVALID_VALUE"])

    def test_non_px_css_value_fails(self):
        self.assertEqual(codes(check(
            {"b.css": ":root { --space-4: 0.25rem; }"}, CANON)),
            ["INVALID_VALUE"])

    def test_require_all_reports_missing(self):
        findings = check({"b.css": CSS_OK}, CANON, require_all=True)
        self.assertEqual(set(codes(findings)), {"MISSING_TOKEN"})
        self.assertEqual(len(findings), len(CANON["tokens"]) - 2)

    def test_require_all_full_examples_pass(self):
        here = Path(__file__).parent / "examples"
        sources = {str(p): p.read_text(encoding="utf-8")
                   for p in sorted(here.iterdir())}
        self.assertEqual(check(sources, CANON, require_all=True), [])


class CliTests(unittest.TestCase):
    def test_cli_pass_and_drift_exit_codes(self):
        here = Path(__file__).parent / "examples"
        self.assertEqual(main(["--require-all",
                               str(here / "majlis_spacing.dart"),
                               str(here / "majlis_spacing.css")]), 0)
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "bad.css"
            p.write_text(":root { --space-48: 64px; }")
            self.assertEqual(main([str(p)]), 1)

    def test_cli_missing_file_exit_2(self):
        self.assertEqual(main(["/nonexistent/nope.css"]), 2)


if __name__ == "__main__":
    unittest.main()
