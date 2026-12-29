#!/usr/bin/env python3
"""I-279 tests (extending I-272): planted violations must fail closed, clean manifests pass."""

import json
import os
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import android_manifest_permission_checker as gate

NS = 'xmlns:android="http://schemas.android.com/apk/res/android"'


def manifest(*permission_elements):
    return ('<manifest %s package="example.app">%s</manifest>'
            % (NS, "".join(permission_elements)))


def uses(name, extra=""):
    return '<uses-permission android:name="%s"%s/>' % (name, extra)


def purposes(mapping):
    return json.dumps({"permissions": mapping})


INTERNET = "android.permission.INTERNET"
CAMERA = "android.permission.CAMERA"
OVERLAY = "android.permission.SYSTEM_ALERT_WINDOW"


class GateTests(unittest.TestCase):
    def assertFails(self, manifest_text, purposes_text, needle):
        ok, violations, _ = gate.check(manifest_text, purposes_text)
        self.assertFalse(ok, violations)
        self.assertTrue(any(needle in v for v in violations), violations)

    def test_clean_manifest_passes(self):
        ok, violations, entries = gate.check(
            manifest(uses(INTERNET)),
            purposes({INTERNET: "relay transport for chat sync"}))
        self.assertTrue(ok, violations)
        self.assertEqual([e["class"] for e in entries], ["normal"])

    def test_no_permissions_passes(self):
        ok, violations, _ = gate.check(manifest(), purposes({}))
        self.assertTrue(ok, violations)

    def test_extra_permission_without_purpose_fails(self):
        self.assertFails(
            manifest(uses(INTERNET), uses(CAMERA)),
            purposes({INTERNET: "relay transport for chat sync"}),
            "no declared purpose")

    def test_dangerous_with_purpose_passes(self):
        ok, violations, entries = gate.check(
            manifest(uses(CAMERA)),
            purposes({CAMERA: "scan pairing QR code on user tap"}))
        self.assertTrue(ok, violations)
        self.assertEqual(entries[0]["class"], "dangerous")

    def test_high_risk_purpose_without_ack_fails(self):
        self.assertFails(
            manifest(uses(OVERLAY)),
            purposes({OVERLAY: "incoming-call banner overlay"}),
            "high_risk_ack")

    def test_high_risk_with_ack_passes(self):
        ok, violations, _ = gate.check(
            manifest(uses(OVERLAY)),
            purposes({OVERLAY: {"purpose": "incoming-call banner overlay",
                                "high_risk_ack": True}}))
        self.assertTrue(ok, violations)

    def test_unknown_permission_fails_even_with_purpose(self):
        name = "android.permission.SOME_FUTURE_POWER"
        self.assertFails(
            manifest(uses(name)),
            purposes({name: "some stated purpose here"}),
            "unknown permission")

    def test_unknown_permission_with_ack_passes(self):
        name = "com.example.CUSTOM_PERMISSION"
        ok, violations, _ = gate.check(
            manifest(uses(name)),
            purposes({name: {"purpose": "declared custom permission use",
                             "high_risk_ack": True}}))
        self.assertTrue(ok, violations)

    def test_duplicate_declaration_fails(self):
        self.assertFails(
            manifest(uses(INTERNET), uses(INTERNET)),
            purposes({INTERNET: "relay transport for chat sync"}),
            "duplicate")

    def test_malformed_xml_fails_closed(self):
        self.assertFails("<manifest><uses-permission", purposes({}),
                         "not well-formed")

    def test_wrong_root_fails_closed(self):
        self.assertFails("<application/>", purposes({}), "root element")

    def test_missing_android_name_fails(self):
        self.assertFails(
            manifest('<uses-permission name="%s"/>' % INTERNET),
            purposes({INTERNET: "relay transport for chat sync"}),
            "without android:name")

    def test_stale_purpose_fails(self):
        self.assertFails(
            manifest(uses(INTERNET)),
            purposes({INTERNET: "relay transport for chat sync",
                      CAMERA: "scan pairing QR code on user tap"}),
            "stale purpose")

    def test_empty_purpose_fails(self):
        self.assertFails(
            manifest(uses(INTERNET)), purposes({INTERNET: "  x "}),
            "too short")

    def test_sdk23_variant_and_max_sdk_recorded(self):
        text = manifest(
            '<uses-permission-sdk-23 android:name="%s" '
            'android:maxSdkVersion="32"/>' % CAMERA)
        ok, violations, entries = gate.check(
            text, purposes({CAMERA: "scan pairing QR code on user tap"}))
        self.assertTrue(ok, violations)
        self.assertEqual(entries[0]["element"], "uses-permission-sdk-23")
        self.assertEqual(entries[0]["max_sdk"], "32")

    def test_malformed_purposes_fails_closed(self):
        self.assertFails(manifest(uses(INTERNET)), "{not json",
                         "not valid JSON")

    def test_purposes_wrong_shape_fails_closed(self):
        self.assertFails(manifest(uses(INTERNET)), json.dumps([INTERNET]),
                         "'permissions' object")

    def test_purpose_entry_wrong_type_fails(self):
        self.assertFails(
            manifest(uses(INTERNET)), purposes({INTERNET: 42}),
            "must be a string")

    # --- I-279: maxSdkVersion value validation ---
    def test_max_sdk_valid_values_pass(self):
        for value in ("1", "32", "999"):
            ok, violations, entries = gate.check(
                manifest(uses(INTERNET, ' android:maxSdkVersion="%s"' % value)),
                purposes({INTERNET: "relay transport for chat sync"}))
            self.assertTrue(ok, (value, violations))
            self.assertEqual(entries[0]["max_sdk"], value)

    def test_max_sdk_invalid_values_fail_closed(self):
        for value in ("0", "-1", "+32", "032", "32.0", " 32", "32 ", "",
                      "abc", "1000", "999999999999999999999", "3e1",
                      "\u0663\u0662"):
            self.assertFails(
                manifest(uses(INTERNET,
                              ' android:maxSdkVersion="%s"' % value)),
                purposes({INTERNET: "relay transport for chat sync"}),
                "invalid android:maxSdkVersion")

    def test_max_sdk_without_android_namespace_fails_closed(self):
        self.assertFails(
            manifest(uses(INTERNET, ' maxSdkVersion="32"')),
            purposes({INTERNET: "relay transport for chat sync"}),
            "without the android:")

    # --- I-279: refreshed NORMAL list ---
    def test_refreshed_normal_permissions_pass_with_purpose_only(self):
        for name in ("android.permission.FOREGROUND_SERVICE_DATA_SYNC",
                     "android.permission.BLUETOOTH",
                     "android.permission.ACCESS_NOTIFICATION_POLICY",
                     "android.permission.DETECT_SCREEN_CAPTURE",
                     "android.permission.CALL_COMPANION_APP"):
            ok, violations, entries = gate.check(
                manifest(uses(name)),
                purposes({name: "declared normal permission purpose"}))
            self.assertTrue(ok, (name, violations))
            self.assertEqual(entries[0]["class"], "normal")

    # --- I-279: normal_ack for unlisted permissions ---
    def test_unknown_permission_with_normal_ack_passes(self):
        name = "android.permission.SOME_NEW_NORMAL"
        ok, violations, entries = gate.check(
            manifest(uses(name)),
            purposes({name: {"purpose": "new install-time capability",
                             "normal_ack": True}}))
        self.assertTrue(ok, violations)
        self.assertEqual(entries[0]["class"], "unknown")

    def test_unknown_permission_normal_ack_must_be_true_boolean(self):
        name = "android.permission.SOME_NEW_NORMAL"
        for ack in ("true", 1, False):
            self.assertFails(
                manifest(uses(name)),
                purposes({name: {"purpose": "new install-time capability",
                                 "normal_ack": ack}}),
                "normal_ack")

    def test_normal_ack_never_substitutes_for_high_risk_ack(self):
        self.assertFails(
            manifest(uses(OVERLAY)),
            purposes({OVERLAY: {"purpose": "incoming-call banner overlay",
                                "normal_ack": True}}),
            "does not substitute")


class CliTests(unittest.TestCase):
    def run_cli(self, manifest_text, purposes_text):
        with tempfile.TemporaryDirectory() as tmp:
            mpath = os.path.join(tmp, "AndroidManifest.xml")
            ppath = os.path.join(tmp, "purposes.json")
            with open(mpath, "w", encoding="utf-8") as fh:
                fh.write(manifest_text)
            with open(ppath, "w", encoding="utf-8") as fh:
                fh.write(purposes_text)
            script = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                  "android_manifest_permission_checker.py")
            return subprocess.run(
                [sys.executable, script, mpath, ppath],
                capture_output=True, text=True)

    def test_cli_exit_zero_on_clean(self):
        result = self.run_cli(
            manifest(uses(INTERNET)),
            purposes({INTERNET: "relay transport for chat sync"}))
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_cli_exit_one_on_violation(self):
        result = self.run_cli(manifest(uses(CAMERA)), purposes({}))
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("FAIL", result.stdout)

    def test_cli_exit_two_on_missing_file(self):
        script = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                              "android_manifest_permission_checker.py")
        result = subprocess.run(
            [sys.executable, script, "/nonexistent/AndroidManifest.xml",
             "/nonexistent/purposes.json"],
            capture_output=True, text=True)
        self.assertEqual(result.returncode, 2, result.stdout + result.stderr)


if __name__ == "__main__":
    unittest.main(verbosity=2)
