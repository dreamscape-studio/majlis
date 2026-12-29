import copy
import json
import os
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import accessibility_receipt_guard as guard

CLEAN = json.load(open(os.path.join(HERE, "samples_clean.json")))
PLANTED = json.load(open(os.path.join(HERE, "samples_planted.json")))


def codes(data):
    _, violations = guard.validate(copy.deepcopy(data))
    return {v["code"] for v in violations}


def one(**overrides):
    data = {"receipts": [copy.deepcopy(CLEAN["receipts"][0])]}
    data["receipts"][0].update(overrides)
    return data


class TestGuard(unittest.TestCase):
    def test_clean_sample_passes(self):
        checked, violations = guard.validate(copy.deepcopy(CLEAN))
        self.assertEqual(checked, 3)
        self.assertEqual(violations, [])

    def test_planted_sample_codes(self):
        self.assertEqual(codes(PLANTED), {
            "ID_PLACEHOLDER", "TEXT_ALTERNATIVE_PLACEHOLDER",
            "CONTRAST_BELOW_THRESHOLD", "TOUCH_TARGET_TOO_SMALL",
            "FOCUS_NOT_VISIBLE", "ELEMENT_DUPLICATE",
            "TEXT_ALTERNATIVE_EQUALS_ELEMENT_ID", "CONTRAST_RATIO_MISMATCH",
            "FOCUS_ORDER_DUPLICATE",
        })

    def test_contrast_boundaries(self):
        # 4.54 normal text passes (clean sample); 4.48 fails.
        self.assertIn("CONTRAST_BELOW_THRESHOLD", codes(one(
            contrast={"ratio": 4.48, "foreground": "#777777", "background": "#FFFFFF", "large_text": False})))
        # Same 3.03 ratio passes only as large text.
        self.assertNotIn("CONTRAST_BELOW_THRESHOLD", codes(one(
            contrast={"ratio": 3.03, "foreground": "#949494", "background": "#FFFFFF", "large_text": True})))
        self.assertIn("CONTRAST_BELOW_THRESHOLD", codes(one(
            contrast={"ratio": 3.03, "foreground": "#949494", "background": "#FFFFFF", "large_text": False})))

    def test_contrast_mismatch_and_same_colour(self):
        self.assertIn("CONTRAST_RATIO_MISMATCH", codes(one(
            contrast={"ratio": 9.9, "foreground": "#777777", "background": "#FFFFFF", "large_text": False})))
        self.assertIn("CONTRAST_SAME_COLOUR", codes(one(
            contrast={"ratio": 1.0, "foreground": "#FFFFFF", "background": "#ffffff", "large_text": False})))
        self.assertIn("CONTRAST_FOREGROUND_INVALID", codes(one(
            contrast={"ratio": 21.0, "foreground": "black", "background": "#FFFFFF", "large_text": False})))

    def test_touch_boundary(self):
        self.assertEqual(codes(one(touch_target={"width_dp": 44, "height_dp": 44})), set())
        self.assertIn("TOUCH_TARGET_TOO_SMALL", codes(one(touch_target={"width_dp": 43.9, "height_dp": 44})))
        self.assertIn("TOUCH_TARGET_INVALID", codes(one(touch_target={"width_dp": True, "height_dp": 44})))
        self.assertIn("TOUCH_TARGET_INVALID", codes(one(touch_target={"width_dp": "48", "height_dp": 44})))

    def test_text_alternative(self):
        self.assertIn("TEXT_ALTERNATIVE_PLACEHOLDER", codes(one(text_alternative={"kind": "alt", "value": " TODO "})))
        self.assertIn("TEXT_ALTERNATIVE_KIND_INVALID", codes(one(text_alternative={"kind": "title", "value": "Search"})))
        self.assertEqual(codes(one(text_alternative="Search the studio")), set())

    def test_identity_and_focus(self):
        dup = {"receipts": [copy.deepcopy(CLEAN["receipts"][0]), copy.deepcopy(CLEAN["receipts"][0])]}
        self.assertTrue({"ID_DUPLICATE", "ELEMENT_DUPLICATE", "FOCUS_ORDER_DUPLICATE"} <= codes(dup))
        self.assertIn("FOCUS_ORDER_INVALID", codes(one(focus_order=0)))
        self.assertIn("FOCUS_ORDER_INVALID", codes(one(focus_order=True)))
        self.assertIn("FOCUS_NOT_VISIBLE", codes(one(focus_visible=False)))
        # Same focus order on a different surface is fine (clean sample).
        self.assertNotIn("FOCUS_ORDER_DUPLICATE", codes(CLEAN))

    def test_unknown_and_missing_fields(self):
        self.assertIn("UNKNOWN_FIELD", codes(one(extra="x")))
        data = one()
        del data["receipts"][0]["contrast"]
        self.assertIn("MISSING_FIELD", codes(data))

    def test_secret_literal_not_echoed(self):
        data = one(text_alternative={"kind": "label", "value": "api_key=plantedsecretvalue"})
        _, violations = guard.validate(data)
        self.assertIn("SECRET_LITERAL", {v["code"] for v in violations})
        self.assertNotIn("plantedsecretvalue", json.dumps(violations))

    def test_r1_threshold_on_computed_ratio(self):
        # Declared 4.50 but computed 4.478: must fail (Muse 5 R1-1).
        self.assertIn("CONTRAST_BELOW_THRESHOLD", codes(one(
            contrast={"ratio": 4.50, "foreground": "#777777", "background": "#FFFFFF", "large_text": False})))
        # Declared 3.0 large text but computed 2.995: must fail.
        self.assertIn("CONTRAST_BELOW_THRESHOLD", codes(one(
            contrast={"ratio": 3.0, "foreground": "#959595", "background": "#FFFFFF", "large_text": True})))

    def test_r1_large_text_required(self):
        data = one()
        del data["receipts"][0]["contrast"]["large_text"]
        self.assertIn("MISSING_FIELD", codes(data))

    def test_r1_secret_not_echoed_in_id_or_field(self):
        data = one(id="api_key=plantedsecretvalue")
        _, violations = guard.validate(data)
        self.assertIn("SECRET_LITERAL", {v["code"] for v in violations})
        self.assertNotIn("plantedsecretvalue", json.dumps(violations))
        data = one()
        data["receipts"][0]["password=plantedsecretvalue"] = "x"
        _, violations = guard.validate(data)
        self.assertIn("UNKNOWN_FIELD", {v["code"] for v in violations})
        self.assertNotIn("plantedsecretvalue", json.dumps(violations))

    def test_r1_alt_equals_element_case_insensitive(self):
        self.assertIn("TEXT_ALTERNATIVE_EQUALS_ELEMENT_ID", codes(one(
            text_alternative={"kind": "label", "value": "Search_Button"})))

    def test_r2_secret_token_forms(self):
        # Bare token forms (Muse 5 R2-1): each must raise SECRET_LITERAL
        # and never be echoed, as a value, as the receipt id, or as a
        # field name.
        for token in ("sk-plantedsecretvalue123",
                      "ghp_plantedsecretvalue123",
                      "Bearer plantedsecretvalue123"):
            for data in (
                one(text_alternative={"kind": "label", "value": token}),
                one(id=token),
            ):
                _, violations = guard.validate(data)
                self.assertIn("SECRET_LITERAL", {v["code"] for v in violations}, token)
                self.assertNotIn("plantedsecretvalue", json.dumps(violations), token)
            data = one()
            data["receipts"][0][token] = "x"
            _, violations = guard.validate(data)
            self.assertIn("SECRET_LITERAL", {v["code"] for v in violations}, token)
            self.assertIn("UNKNOWN_FIELD", {v["code"] for v in violations}, token)
            self.assertNotIn("plantedsecretvalue", json.dumps(violations), token)

    def test_r2_duplicate_json_keys_rejected(self):
        # Duplicate keys at any level (Muse 5 R2-2): exit 2 with an
        # explicit code, never silently merged.
        script = os.path.join(HERE, "accessibility_receipt_guard.py")
        for payload in (
            '{"receipts": [], "receipts": []}',
            '{"receipts": [{"id": "a", "id": "b"}]}',
        ):
            with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as fh:
                fh.write(payload)
                dup = fh.name
            try:
                r = subprocess.run([sys.executable, script, dup],
                                   capture_output=True, text=True)
                self.assertEqual(r.returncode, 2, payload)
                self.assertEqual(json.loads(r.stdout)["code"], "DUPLICATE_JSON_KEY", payload)
            finally:
                os.unlink(dup)

    def test_cli_exit_codes(self):
        script = os.path.join(HERE, "accessibility_receipt_guard.py")
        for name, expected in [("samples_clean.json", 0), ("samples_planted.json", 1)]:
            r = subprocess.run([sys.executable, script, os.path.join(HERE, name)],
                               capture_output=True, text=True)
            self.assertEqual(r.returncode, expected, name)
            self.assertEqual(json.loads(r.stdout)["ok"], expected == 0)
        r = subprocess.run([sys.executable, script, os.path.join(HERE, "missing.json")],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 2)
        with tempfile.NamedTemporaryFile("wb", suffix=".json", delete=False) as fh:
            fh.write(b"\xff\xfe not utf8")
            bad = fh.name
        try:
            r = subprocess.run([sys.executable, script, bad], capture_output=True, text=True)
            self.assertEqual(r.returncode, 2)
            self.assertEqual(json.loads(r.stdout)["code"], "INPUT_UNREADABLE")
        finally:
            os.unlink(bad)
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as fh:
            fh.write('{"receipts": []}')
            empty = fh.name
        try:
            r = subprocess.run([sys.executable, script, empty], capture_output=True, text=True)
            self.assertEqual(r.returncode, 2)
        finally:
            os.unlink(empty)


if __name__ == "__main__":
    unittest.main()
