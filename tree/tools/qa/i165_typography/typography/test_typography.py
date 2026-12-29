"""Tests for the I-165 Majlis typography scale guard.

Run from this directory:  python3 -m unittest test_typography -v
"""

import json
import math
import os
import unittest

from typography import (
    MAJLIS_SCALE,
    MAX_SIZE,
    MAX_TEXT_SCALE,
    MIN_SIZE,
    MIN_TEXT_SCALE,
    apply_text_scale,
    scaled_size,
    validate_scale,
)


def step(name, size, line_height=None, weight=400):
    return {
        "name": name,
        "size": size,
        "line_height": (size * 1.5 if isinstance(size, (int, float))
                        and not isinstance(size, bool) else 24.0)
        if line_height is None else line_height,
        "weight": weight,
    }


class MajlisScaleTests(unittest.TestCase):
    def test_proposed_scale_is_valid_and_strictly_ordered(self):
        steps = validate_scale(MAJLIS_SCALE)
        sizes = [s["size"] for s in steps]
        self.assertEqual(sizes, sorted(sizes))
        self.assertEqual(len(set(sizes)), len(sizes))
        self.assertEqual(
            [s["name"] for s in steps],
            ["caption", "bodySmall", "body", "titleSmall", "title",
             "headline", "display"],
        )

    def test_json_scale_matches_code_scale(self):
        path = os.path.join(os.path.dirname(__file__), "majlis_typography.json")
        with open(path, encoding="utf-8") as handle:
            data = json.load(handle)
        from_json = [
            {"name": s["name"], "size": s["size"],
             "line_height": s["lineHeight"], "weight": s["weight"]}
            for s in data["scale"]
        ]
        self.assertEqual(validate_scale(from_json), validate_scale(MAJLIS_SCALE))

    def test_order_preserved_at_both_text_scale_boundaries(self):
        for factor in (MIN_TEXT_SCALE, 1.0, MAX_TEXT_SCALE):
            scaled = apply_text_scale(MAJLIS_SCALE, factor)
            sizes = [s["size"] for s in scaled]
            self.assertTrue(all(b > a for a, b in zip(sizes, sizes[1:])))
        self.assertEqual(apply_text_scale(MAJLIS_SCALE, MIN_TEXT_SCALE)[0]["size"], 10.2)
        self.assertEqual(apply_text_scale(MAJLIS_SCALE, MAX_TEXT_SCALE)[-1]["size"], 80.0)


class BoundaryTests(unittest.TestCase):
    def test_exact_size_boundaries_accepted(self):
        steps = validate_scale([step("a", MIN_SIZE), step("b", 15.0),
                                step("c", 22.0), step("d", 33.0),
                                step("e", MAX_SIZE)])
        self.assertEqual(steps[0]["size"], MIN_SIZE)
        self.assertEqual(steps[-1]["size"], MAX_SIZE)

    def test_just_outside_size_boundaries_rejected(self):
        with self.assertRaises(ValueError):
            validate_scale([step("a", MIN_SIZE - 0.01), step("b", 16.0)])
        with self.assertRaises(ValueError):
            validate_scale([step("a", 40.0), step("b", MAX_SIZE + 0.01)])

    def test_exact_step_ratio_boundaries_accepted(self):
        validate_scale([step("a", 20.0), step("b", 21.0)])   # ratio 1.05
        validate_scale([step("a", 20.0), step("b", 30.0)])   # ratio 1.50

    def test_step_ratio_outside_boundaries_rejected(self):
        with self.assertRaises(ValueError):
            validate_scale([step("a", 20.0), step("b", 20.9)])  # 1.045
        with self.assertRaises(ValueError):
            validate_scale([step("a", 20.0), step("b", 30.2)])  # 1.51

    def test_equal_and_decreasing_sizes_rejected(self):
        with self.assertRaises(ValueError):
            validate_scale([step("a", 16.0), step("b", 16.0)])
        with self.assertRaises(ValueError):
            validate_scale([step("a", 20.0), step("b", 16.0)])

    def test_exact_line_height_ratio_boundaries_accepted(self):
        validate_scale([step("a", 20.0, 23.0), step("b", 24.0, 40.8)])

    def test_line_height_outside_boundaries_rejected(self):
        with self.assertRaises(ValueError):
            validate_scale([step("a", 20.0, 22.9), step("b", 24.0)])
        with self.assertRaises(ValueError):
            validate_scale([step("a", 20.0, 34.1), step("b", 24.0)])

    def test_text_scale_boundaries_accepted_and_outside_rejected(self):
        self.assertEqual(scaled_size(16.0, MIN_TEXT_SCALE), 13.6)
        self.assertEqual(scaled_size(16.0, MAX_TEXT_SCALE), 32.0)
        for bad in (MIN_TEXT_SCALE - 0.001, MAX_TEXT_SCALE + 0.001, 0, -1):
            with self.assertRaises(ValueError):
                scaled_size(16.0, bad)


class FailClosedTests(unittest.TestCase):
    def test_non_number_sizes_rejected(self):
        for bad in (True, False, "16", None, [16.0], {"size": 16.0}):
            with self.assertRaises(ValueError):
                validate_scale([step("a", bad), step("b", 20.0)])

    def test_nan_and_infinite_rejected(self):
        for bad in (math.nan, math.inf, -math.inf):
            with self.assertRaises(ValueError):
                validate_scale([step("a", bad), step("b", 20.0)])
            with self.assertRaises(ValueError):
                scaled_size(16.0, bad)

    def test_bool_and_string_text_scale_rejected(self):
        for bad in (True, "1.5", None):
            with self.assertRaises(ValueError):
                scaled_size(16.0, bad)
            with self.assertRaises(ValueError):
                apply_text_scale(MAJLIS_SCALE, bad)

    def test_duplicate_and_blank_names_rejected(self):
        with self.assertRaises(ValueError):
            validate_scale([step("body", 14.0), step("body", 16.0)])
        for bad_name in ("", "  ", " body", 16, None):
            with self.assertRaises(ValueError):
                validate_scale([step(bad_name, 14.0), step("b", 16.0)])

    def test_weight_contract(self):
        validate_scale([step("a", 14.0, weight=100), step("b", 16.0, weight=900)])
        for bad in (True, 0, 99, 450, 1000, "700", 700.0):
            with self.assertRaises(ValueError):
                validate_scale([step("a", 14.0, weight=bad), step("b", 16.0)])

    def test_malformed_scales_rejected(self):
        for bad in (None, "caption", 16, [], [step("only", 16.0)],
                    ["not-a-dict", step("b", 16.0)]):
            with self.assertRaises(ValueError):
                validate_scale(bad)


if __name__ == "__main__":
    unittest.main()
