"""Tests for the I-184 spacing-scale guard."""

import json
import math
import os
import unittest

from spacing import (
    DEFAULT_SCALE,
    SpacingError,
    main,
    spacing_value,
    step_ratios,
    validate_spacing_scale,
)

HERE = os.path.dirname(os.path.abspath(__file__))


class DefaultScaleTests(unittest.TestCase):
    def test_default_scale_valid(self):
        result = validate_spacing_scale(DEFAULT_SCALE)
        self.assertEqual(list(result.values()), [4.0, 8.0, 12.0, 16.0, 24.0, 32.0, 48.0])

    def test_default_matches_m005_rule(self):
        # M005-DESIGN-SYSTEM.md section 5: base 4, scale 4..48, card 16, section 24.
        self.assertEqual(spacing_value("lg"), 16.0)
        self.assertEqual(spacing_value("xl"), 24.0)

    def test_json_mirror_matches_default(self):
        with open(os.path.join(HERE, "majlis_spacing.json"), encoding="utf-8") as fh:
            data = json.load(fh)
        self.assertEqual(validate_spacing_scale(data["scale"]),
                         validate_spacing_scale(DEFAULT_SCALE))
        self.assertFalse(data["official_tokens"])

    def test_step_ratios_within_bounds(self):
        ratios = step_ratios(DEFAULT_SCALE)
        self.assertEqual(len(ratios), 6)
        for _, _, ratio in ratios:
            self.assertGreaterEqual(ratio, 1.25)
            self.assertLessEqual(ratio, 2.0)

    def test_lookup_known_name(self):
        self.assertEqual(spacing_value("xs"), 4.0)
        self.assertEqual(spacing_value("xxxl"), 48.0)


class RejectionTests(unittest.TestCase):
    def assertRejected(self, scale):
        with self.assertRaises(SpacingError):
            validate_spacing_scale(scale)

    def test_unknown_name_rejected(self):
        with self.assertRaises(SpacingError):
            spacing_value("huge")

    def test_bad_lookup_name_rejected(self):
        for bad in ("", "LG", "16", None, 16, True):
            with self.assertRaises(SpacingError):
                spacing_value(bad)

    def test_bool_rejected(self):
        self.assertRejected({"a": True, "b": 8})

    def test_text_rejected(self):
        self.assertRejected({"a": "4", "b": 8})

    def test_none_rejected(self):
        self.assertRejected({"a": None, "b": 8})

    def test_nan_rejected(self):
        self.assertRejected({"a": math.nan, "b": 8})

    def test_infinity_rejected(self):
        self.assertRejected({"a": 4, "b": math.inf})
        self.assertRejected({"a": 4, "b": -math.inf})

    def test_zero_and_negative_rejected(self):
        self.assertRejected({"a": 0, "b": 8})
        self.assertRejected({"a": -4, "b": 8})

    def test_off_grid_rejected(self):
        self.assertRejected({"a": 6, "b": 12})
        self.assertRejected({"a": 4, "b": 10})

    def test_out_of_bounds_rejected(self):
        self.assertRejected({"a": 4, "b": 100})

    def test_non_increasing_rejected(self):
        self.assertRejected({"a": 8, "b": 8})
        self.assertRejected({"a": 12, "b": 8})

    def test_ratio_too_small_rejected(self):
        # 32 -> 36 is on-grid and increasing but ratio 1.125 < 1.25.
        self.assertRejected({"a": 32, "b": 36})

    def test_ratio_too_large_rejected(self):
        self.assertRejected({"a": 4, "b": 12})

    def test_ratio_bounds_inclusive(self):
        self.assertEqual(validate_spacing_scale({"a": 16, "b": 20}),
                         {"a": 16.0, "b": 20.0})
        self.assertEqual(validate_spacing_scale({"a": 4, "b": 8}),
                         {"a": 4.0, "b": 8.0})

    def test_non_mapping_rejected(self):
        for bad in ([4, 8], "scale", None, 42, True):
            self.assertRejected(bad)

    def test_too_few_steps_rejected(self):
        self.assertRejected({})
        self.assertRejected({"a": 4})

    def test_bad_step_names_rejected(self):
        self.assertRejected({"A": 4, "b": 8})
        self.assertRejected({"": 4, "b": 8})
        self.assertRejected({4: 4, "b": 8})


class CliTests(unittest.TestCase):
    def test_cli_ok_on_json_mirror(self):
        self.assertEqual(main([os.path.join(HERE, "majlis_spacing.json")]), 0)

    def test_cli_usage_error(self):
        self.assertEqual(main([]), 2)

    def test_cli_missing_file(self):
        self.assertEqual(main([os.path.join(HERE, "nope.json")]), 2)


if __name__ == "__main__":
    unittest.main()
