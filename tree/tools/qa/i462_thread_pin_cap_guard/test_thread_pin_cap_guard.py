#!/usr/bin/env python3
"""I-462 tests — thread pin cap guard (TDD: written before the guard)."""
import copy
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
from thread_pin_cap_guard import validate  # noqa: E402

CLEAN = {
    "threads": [
        {
            "thread_id": "th-1",
            "pin_cap": 2,
            "authorized_pinners": ["mod-1", "owner-1"],
            "pinned": [
                {"message_id": "m-1", "pinned_by": "mod-1"},
                {"message_id": "m-2", "pinned_by": "owner-1"},
            ],
        },
        {
            "thread_id": "th-2",
            "pin_cap": 5,
            "authorized_pinners": ["mod-2"],
            "pinned": [],
        },
    ]
}


def mutated(fn):
    data = copy.deepcopy(CLEAN)
    fn(data["threads"][0], data)
    return validate(data)


class ThreadPinCapGuardTests(unittest.TestCase):
    def test_clean_at_cap_passes(self):
        self.assertEqual(validate(copy.deepcopy(CLEAN)), [])

    def test_empty_list(self):
        self.assertIn("THREAD_PIN_EMPTY", validate({"threads": []}))

    def test_not_object(self):
        self.assertIn("THREAD_PIN_NOT_OBJECT", validate("nope"))

    def test_missing_thread_id(self):
        self.assertIn("THREAD_WITHOUT_ID",
                      mutated(lambda t, d: t.pop("thread_id")))

    def test_placeholder_thread_id(self):
        for bad in ("tbd", "*", "TODO", " th-1 "):
            codes = mutated(lambda t, d, b=bad: t.update(thread_id=b))
            self.assertTrue(
                "THREAD_ID_PLACEHOLDER" in codes or "THREAD_WITHOUT_ID" in codes,
                (bad, codes))

    def test_duplicate_thread(self):
        codes = mutated(lambda t, d: d["threads"].append(copy.deepcopy(t)))
        self.assertIn("THREAD_DUPLICATE", codes)

    def test_missing_cap(self):
        self.assertIn("THREAD_PIN_WITHOUT_CAP",
                      mutated(lambda t, d: t.pop("pin_cap")))

    def test_null_cap_unlimited_rejected(self):
        self.assertIn("THREAD_PIN_WITHOUT_CAP",
                      mutated(lambda t, d: t.update(pin_cap=None)))

    def test_invalid_cap(self):
        for bad in (0, -1, True, 2.5, "2", float("inf"), float("nan")):
            codes = mutated(lambda t, d, b=bad: t.update(pin_cap=b))
            self.assertIn("THREAD_PIN_INVALID_CAP", codes, bad)

    def test_cap_exceeded(self):
        codes = mutated(lambda t, d: t["pinned"].append(
            {"message_id": "m-3", "pinned_by": "mod-1"}))
        self.assertIn("THREAD_PIN_CAP_EXCEEDED", codes)

    def test_missing_pinned_list(self):
        self.assertIn("THREAD_PIN_WITHOUT_PINNED_LIST",
                      mutated(lambda t, d: t.pop("pinned")))

    def test_pinned_not_list(self):
        self.assertIn("THREAD_PIN_PINNED_NOT_LIST",
                      mutated(lambda t, d: t.update(pinned="m-1")))

    def test_missing_message_id(self):
        codes = mutated(lambda t, d: t["pinned"][0].pop("message_id"))
        self.assertIn("PINNED_MESSAGE_WITHOUT_ID", codes)

    def test_placeholder_message_id(self):
        for bad in ("tbd", "*", "TODO"):
            codes = mutated(
                lambda t, d, b=bad: t["pinned"][0].update(message_id=b))
            self.assertIn("PINNED_MESSAGE_ID_PLACEHOLDER", codes, bad)

    def test_duplicate_message_in_thread(self):
        codes = mutated(lambda t, d: t["pinned"][1].update(message_id="m-1"))
        self.assertIn("PINNED_MESSAGE_DUPLICATE", codes)

    def test_duplicate_message_across_threads(self):
        def fn(t, d):
            d["threads"][1]["pinned"] = [
                {"message_id": "m-1", "pinned_by": "mod-2"}]
        self.assertIn("PINNED_MESSAGE_DUPLICATE", mutated(fn))

    def test_missing_pinner(self):
        codes = mutated(lambda t, d: t["pinned"][0].pop("pinned_by"))
        self.assertIn("PIN_WITHOUT_PINNER", codes)

    def test_placeholder_pinner(self):
        codes = mutated(lambda t, d: t["pinned"][0].update(pinned_by="tbd"))
        self.assertIn("PIN_PINNER_PLACEHOLDER", codes)

    def test_missing_authorized_pinners(self):
        codes = mutated(lambda t, d: t.pop("authorized_pinners"))
        self.assertIn("THREAD_PIN_WITHOUT_AUTHORIZED_PINNERS", codes)

    def test_empty_authorized_pinners(self):
        codes = mutated(lambda t, d: t.update(authorized_pinners=[]))
        self.assertIn("THREAD_PIN_WITHOUT_AUTHORIZED_PINNERS", codes)

    def test_invalid_authorized_pinner_not_silently_dropped(self):
        # R1 (Muse 5 review): a valid entry must not launder bad ones.
        for bad in ("tbd", "*", " mod-9 ", "", 123, None, True):
            codes = mutated(lambda t, d, b=bad: t.update(
                authorized_pinners=["mod-1", "owner-1", b]))
            self.assertIn("AUTHORIZED_PINNER_INVALID", codes, bad)

    def test_duplicate_authorized_pinner(self):
        codes = mutated(lambda t, d: t.update(
            authorized_pinners=["mod-1", "owner-1", "mod-1"]))
        self.assertIn("AUTHORIZED_PINNER_DUPLICATE", codes)

    def test_secret_field_names_r1(self):
        for field in ("passwd", "authToken", "auth_token", "bearer",
                      "token"):
            codes = mutated(lambda t, d, f=field: t.update(
                **{f: "live-value-123"}))
            self.assertIn("SECRET_LITERAL_IN_THREAD_PIN", codes, field)

    def test_unauthorized_pinner(self):
        codes = mutated(lambda t, d: t["pinned"][0].update(pinned_by="guest-9"))
        self.assertIn("PIN_BY_UNAUTHORIZED", codes)

    def test_secret_literal_nested(self):
        codes = mutated(lambda t, d: t["pinned"][0].update(
            meta={"accessToken": "live-value-123"}))
        self.assertIn("SECRET_LITERAL_IN_THREAD_PIN", codes)

    def test_secret_numeric_value(self):
        codes = mutated(lambda t, d: t.update(api_key=12345678))
        self.assertIn("SECRET_LITERAL_IN_THREAD_PIN", codes)

    def test_redacted_placeholder_allowed(self):
        codes = mutated(lambda t, d: t.update(api_key="[redacted]"))
        self.assertNotIn("SECRET_LITERAL_IN_THREAD_PIN", codes)

    def test_bearer_pattern(self):
        codes = mutated(lambda t, d: t["pinned"][0].update(
            note="Bearer abcdefgh1234"))
        self.assertIn("SECRET_LITERAL_IN_THREAD_PIN", codes)

    def test_cli_clean_planted_missing(self):
        guard = HERE / "thread_pin_cap_guard.py"
        for name, want in (("clean.json", 0), ("planted.json", 1)):
            r = subprocess.run([sys.executable, str(guard),
                                str(HERE / name)],
                               capture_output=True, text=True)
            self.assertEqual(r.returncode, want, (name, r.stdout, r.stderr))
            json.loads(r.stdout)
        with tempfile.TemporaryDirectory() as tmp:
            r = subprocess.run([sys.executable, str(guard),
                                str(Path(tmp) / "missing.json")],
                               capture_output=True, text=True)
            self.assertEqual(r.returncode, 2)
            self.assertIn("INPUT_UNREADABLE", r.stdout)

    def test_cli_duplicate_json_key_rejected(self):
        guard = HERE / "thread_pin_cap_guard.py"
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "dup.json"
            p.write_text('{"threads": [], "threads": []}', encoding="utf-8")
            r = subprocess.run([sys.executable, str(guard), str(p)],
                               capture_output=True, text=True)
            self.assertEqual(r.returncode, 2)


if __name__ == "__main__":
    unittest.main()
