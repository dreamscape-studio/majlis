"""Tests for the I-195 Majlis type-scale guard."""

import copy
import json
import math
import unittest
from pathlib import Path

from type_scale import (
    MAJLIS_TYPE_SCALE,
    apply_text_scale,
    get_step,
    validate_document,
    validate_scale,
)

HERE = Path(__file__).parent


def fresh():
    return [dict(step) for step in MAJLIS_TYPE_SCALE]


class TestProposedScale(unittest.TestCase):
    def test_proposed_scale_valid_and_strictly_increasing(self):
        steps = validate_scale(fresh())
        sizes = [s["size"] for s in steps]
        self.assertEqual(sizes, [12.0, 13.0, 15.0, 17.0, 22.0])
        self.assertEqual(sizes, sorted(set(sizes)))

    def test_line_heights_from_m005_ratios(self):
        steps = validate_scale(fresh())
        self.assertEqual(
            [round(s["line_height"], 2) for s in steps],
            [19.2, 20.8, 24.0, 22.95, 29.7],
        )

    def test_json_twin_matches_code_scale(self):
        document = json.loads((HERE / "majlis_type_scale.json").read_text())
        steps = validate_document(document)
        self.assertEqual(
            [(s["name"], s["size"]) for s in steps],
            [(s["name"], s["size"]) for s in validate_scale(fresh())],
        )

    def test_get_step_exact_name(self):
        self.assertEqual(get_step("body")["size"], 15.0)
        self.assertEqual(get_step("screenTitle")["weight"], 700)


class TestFailClosed(unittest.TestCase):
    def test_unknown_name_rejected(self):
        for bad in ("display", "Body", " body", "", None, True, 15):
            with self.assertRaises(ValueError):
                get_step(bad)

    def test_bool_string_none_nan_inf_size_rejected(self):
        for bad in (True, "15", None, math.nan, math.inf, -math.inf):
            scale = fresh()
            scale[2]["size"] = bad
            with self.assertRaises(ValueError):
                validate_scale(scale)

    def test_bool_string_none_nan_inf_ratio_rejected(self):
        for bad in (True, "1.6", None, math.nan, math.inf):
            scale = fresh()
            scale[2]["line_height_ratio"] = bad
            with self.assertRaises(ValueError):
                validate_scale(scale)

    def test_extra_and_missing_keys_rejected(self):
        scale = fresh()
        scale[0]["color"] = "gold"
        with self.assertRaises(ValueError):
            validate_scale(scale)
        scale = fresh()
        del scale[0]["weight"]
        with self.assertRaises(ValueError):
            validate_scale(scale)

    def test_case_insensitive_duplicate_names_rejected(self):
        scale = fresh()
        scale[1]["name"] = "BODY"
        with self.assertRaises(ValueError):
            validate_scale(scale)

    def test_below_floor_and_above_max_rejected_boundaries_ok(self):
        scale = fresh()
        scale[0]["size"] = 11.99
        with self.assertRaises(ValueError):
            validate_scale(scale)
        scale = fresh()
        scale[-1]["size"] = 22.01
        with self.assertRaises(ValueError):
            validate_scale(scale)
        validate_scale(fresh())  # 12 and 22 exactly are accepted.

    def test_non_increasing_and_step_ratio_bounds(self):
        scale = fresh()
        scale[1]["size"] = 12.0
        with self.assertRaises(ValueError):
            validate_scale(scale)
        scale = fresh()
        scale[1]["size"] = 12.5  # ratio 1.0417 < 1.05
        with self.assertRaises(ValueError):
            validate_scale(scale)
        scale = fresh()
        scale[-1]["size"] = 22.0
        scale[-2]["size"] = 16.0  # ratio 1.375 > 1.35, order kept
        with self.assertRaises(ValueError):
            validate_scale(scale)

    def test_role_ratio_and_weight_contract(self):
        scale = fresh()
        scale[2]["line_height_ratio"] = 1.35  # heading ratio on body text
        with self.assertRaises(ValueError):
            validate_scale(scale)
        scale = fresh()
        scale[3]["line_height_ratio"] = 1.6  # text ratio on a heading
        with self.assertRaises(ValueError):
            validate_scale(scale)
        scale = fresh()
        scale[3]["weight"] = 400
        with self.assertRaises(ValueError):
            validate_scale(scale)
        scale = fresh()
        scale[0]["weight"] = True
        with self.assertRaises(ValueError):
            validate_scale(scale)
        scale = fresh()
        scale[0]["role"] = "caption"
        with self.assertRaises(ValueError):
            validate_scale(scale)

    def test_document_contract(self):
        document = json.loads((HERE / "majlis_type_scale.json").read_text())
        bad = copy.deepcopy(document)
        bad["official_tokens"] = True
        with self.assertRaises(ValueError):
            validate_document(bad)
        bad = copy.deepcopy(document)
        bad["extra"] = 1
        with self.assertRaises(ValueError):
            validate_document(bad)


class TestTextScale(unittest.TestCase):
    def test_boundaries_one_and_two(self):
        self.assertEqual(apply_text_scale(fresh(), 1.0)[0]["size"], 12.0)
        scaled = apply_text_scale(fresh(), 2.0)
        self.assertEqual(scaled[0]["size"], 24.0)
        self.assertEqual(scaled[-1]["size"], 44.0)
        sizes = [s["size"] for s in scaled]
        self.assertEqual(sizes, sorted(set(sizes)))

    def test_below_one_rejected_to_hold_caption_floor(self):
        for bad in (0.99, 0.85, 0, -1):
            with self.assertRaises(ValueError):
                apply_text_scale(fresh(), bad)

    def test_bad_factor_types_rejected(self):
        for bad in (True, "1.5", None, math.nan, math.inf, 2.01):
            with self.assertRaises(ValueError):
                apply_text_scale(fresh(), bad)


if __name__ == "__main__":
    unittest.main()
