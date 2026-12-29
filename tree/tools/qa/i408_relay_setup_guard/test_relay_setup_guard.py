#!/usr/bin/env python3
"""Planted-violation tests for the I-408 relay-setup guard."""

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
GUARD = HERE / "relay_setup_guard.py"
sys.path.insert(0, str(HERE))
from relay_setup_guard import check_text  # noqa: E402


def codes(name, text):
    return {v["code"] for v in check_text(name, text)}


CLEAN_JSON = json.dumps({
    "relay": {"url": "https://relay.example.test/setup"},
    "permission": {"granted": True},
})


class RelaySetupGuardTests(unittest.TestCase):
    def test_clean_json_passes(self):
        self.assertEqual(codes("clean.json", CLEAN_JSON), set())

    def test_clean_code_with_env_secret_passes(self):
        text = (
            'RELAY_URL = "https://relay.example.test/setup"\n'
            "relay_permission_granted = True\n"
            'token = os.environ["RELAY_TOKEN"]\n'
        )
        self.assertEqual(codes("setup.py", text), set())

    def test_http_rejected(self):
        text = CLEAN_JSON.replace("https://", "http://")
        self.assertIn("INSECURE_SCHEME", codes("x.json", text))

    def test_ws_and_wss_rejected(self):
        for scheme in ("ws", "wss"):
            text = CLEAN_JSON.replace("https://", f"{scheme}://")
            self.assertIn("INSECURE_SCHEME", codes("x.json", text), scheme)

    def test_missing_url_fails_closed(self):
        text = json.dumps({"permission_granted": True})
        self.assertIn("MISSING_RELAY_URL", codes("x.json", text))

    def test_url_userinfo_rejected(self):
        text = CLEAN_JSON.replace(
            "https://relay", "https://user:planted-pass@relay")
        self.assertIn("URL_CREDENTIALS", codes("x.json", text))

    def test_secret_query_param_rejected(self):
        text = CLEAN_JSON.replace("/setup", "/setup?token=planted")
        self.assertIn("SECRET_IN_URL_QUERY", codes("x.json", text))

    def test_literal_secret_rejected(self):
        text = CLEAN_JSON + '\napi_key = "planted-secret-value"\n'
        # appended text makes it code-shaped; use a .py name for that path
        self.assertIn("SECRET_IN_CODE", codes("setup.py", text))

    def test_literal_bearer_rejected(self):
        text = (
            'RELAY_URL = "https://relay.example.test"\n'
            "relay_permission_granted = True\n"
            'Authorization: Bearer planted-token-value\n'
        )
        self.assertIn("SECRET_IN_CODE", codes("setup.txt", text))

    def test_pem_block_rejected(self):
        text = (
            'RELAY_URL = "https://relay.example.test"\n'
            "relay_permission_granted = True\n"
            "-----BEGIN PRIVATE KEY-----\nplanted\n"
        )
        self.assertIn("SECRET_IN_CODE", codes("setup.txt", text))

    def test_placeholder_secret_allowed(self):
        text = (
            'RELAY_URL = "https://relay.example.test"\n'
            "relay_permission_granted = True\n"
            'api_key = "<from-vault>"\n'
        )
        self.assertEqual(codes("setup.py", text), set())

    def test_missing_permission_fails_closed(self):
        text = json.dumps({"relay": {"url": "https://relay.example.test"}})
        self.assertIn("PERMISSION_MISSING", codes("x.json", text))

    def test_denied_permission_rejected(self):
        text = json.dumps({
            "relay": {"url": "https://relay.example.test"},
            "permission_granted": False,
        })
        self.assertIn("PERMISSION_DENIED", codes("x.json", text))

    def test_code_without_permission_fails_closed(self):
        text = 'RELAY_URL = "https://relay.example.test"\n'
        self.assertIn("PERMISSION_MISSING", codes("setup.py", text))

    def test_secret_value_never_echoed(self):
        text = (
            'RELAY_URL = "https://relay.example.test"\n'
            "relay_permission_granted = True\n"
            'password = "planted-secret-value"\n'
        )
        violations = check_text("setup.py", text)
        self.assertNotIn("planted-secret-value", json.dumps(violations))

    def test_cli_exit_codes(self):
        with tempfile.TemporaryDirectory() as tmp:
            clean = Path(tmp) / "clean.json"
            clean.write_text(CLEAN_JSON, encoding="utf-8")
            planted = Path(tmp) / "planted.json"
            planted.write_text(
                CLEAN_JSON.replace("https://", "http://"), encoding="utf-8")
            for path, expected in ((clean, 0), (planted, 1),
                                   (Path(tmp) / "missing.json", 2)):
                result = subprocess.run(
                    [sys.executable, str(GUARD), str(path)],
                    capture_output=True, text=True)
                self.assertEqual(result.returncode, expected, path)


if __name__ == "__main__":
    unittest.main()
