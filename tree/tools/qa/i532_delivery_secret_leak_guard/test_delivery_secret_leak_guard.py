import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from delivery_secret_leak_guard import check_text

FAKE = "synth9f8e7d6c5b4a3210fedcba"  # synthetic, not a real secret


def kinds(text):
    return [k for _, k in check_text(text)]


class Labelled(unittest.TestCase):
    def test_api_key_colon(self):
        self.assertIn("labelled-secret", kinds(f"api_key: {FAKE}"))

    def test_api_key_json(self):
        self.assertIn("labelled-secret", kinds(f'{{"api_key": "{FAKE}"}}'))

    def test_password_equals(self):
        self.assertIn("labelled-secret", kinds("password=hunter2synthetic"))

    def test_token_backticks(self):
        self.assertIn("labelled-secret", kinds(f"token: `{FAKE}`"))

    def test_bold_label(self):
        self.assertIn("labelled-secret", kinds(f"**secret**: {FAKE}"))

    def test_arabic_password(self):
        self.assertIn("labelled-secret", kinds(f"كلمة المرور: {FAKE}"))

    def test_arabic_key(self):
        self.assertIn("labelled-secret", kinds(f"المفتاح = {FAKE}"))

    def test_env_style(self):
        self.assertIn("labelled-secret", kinds(f"MY_SERVICE_TOKEN={FAKE}"))

    def test_client_secret_quoted(self):
        self.assertIn("labelled-secret", kinds(f"client_secret: '{FAKE}'"))

    def test_short_password_with_digit(self):
        self.assertIn("labelled-secret", kinds("password: abc123"))

    # R1-1 regression: colon inside the bold/italic markup.
    def test_bold_colon_inside_en(self):
        self.assertIn("labelled-secret", kinds(f"**secret:** {FAKE}"))
        self.assertIn("labelled-secret", kinds(f"**api_key:** {FAKE}"))
        self.assertIn("labelled-secret", kinds(f"- **secret:** `{FAKE}`"))
        self.assertIn("labelled-secret", kinds(f"*secret:* {FAKE}"))
        self.assertIn("labelled-secret", kinds(f"__secret:__ {FAKE}"))
        self.assertIn("labelled-secret", kinds(f"**secret: ** {FAKE}"))

    def test_bold_colon_inside_ar(self):
        self.assertIn("labelled-secret", kinds(f"**كلمة المرور:** {FAKE}"))
        self.assertIn("labelled-secret", kinds(f"**المفتاح:** {FAKE}"))

    # R1-2 regression: plural credentials label.
    def test_credentials_plural(self):
        self.assertIn("labelled-secret", kinds(f"credentials: {FAKE}"))
        self.assertIn("labelled-secret", kinds(f"**credentials:** {FAKE}"))
        self.assertIn("labelled-secret", kinds(f"بيانات الاعتماد: {FAKE}"))


class Patterns(unittest.TestCase):
    def test_bearer(self):
        self.assertIn("bearer-token", kinds(f"Authorization: Bearer {FAKE}"))

    def test_basic(self):
        self.assertIn("basic-auth", kinds("Authorization: Basic c3ludGhldGljOnBhc3M="))

    def test_known_prefix(self):
        self.assertIn("known-prefix", kinds("key sk-live-synthetic0123456789"))

    def test_github_prefix(self):
        self.assertIn("known-prefix", kinds("ghp_synthetic0123456789abcd"))

    def test_aws_prefix(self):
        self.assertIn("known-prefix", kinds("AKIASYNTHETIC0123456"))

    def test_private_key_header(self):
        self.assertIn("private-key-header",
                      kinds("-----BEGIN PRIVATE KEY-----"))

    def test_jwt(self):
        jwt = "eyJsynthetic1.eyJsynthetic2.synthetic_signature1"
        self.assertIn("jwt", kinds(jwt))

    def test_url_password(self):
        self.assertIn("url-embedded-password",
                      kinds("https://user:syntheticpass@example.invalid/x"))

    def test_inside_code_fence_still_flags(self):
        self.assertIn("labelled-secret", kinds(f"```\napi_key: {FAKE}\n```"))


class Safe(unittest.TestCase):
    def test_sha256_alone(self):
        sha = "a" * 64
        self.assertEqual([], kinds(f"SHA-256 {sha}"))
        self.assertEqual([], kinds(f'"sha256": "{sha}"'))
        self.assertEqual([], kinds(sha))

    def test_safe_reference_en(self):
        self.assertEqual([], kinds("The api key is in secure storage; value withheld."))
        self.assertEqual([], kinds("api_key: [REDACTED]"))
        self.assertEqual([], kinds("token: ${SERVICE_TOKEN}"))
        self.assertEqual([], kinds("password: <your-password>"))
        self.assertEqual([], kinds("secret: none"))
        self.assertEqual([], kinds("token: required"))
        self.assertEqual([], kinds("API_KEY=***"))

    def test_safe_reference_ar(self):
        self.assertEqual([], kinds("كلمة السر محفوظة في التخزين الآمن دون قيمتها."))
        self.assertEqual([], kinds("المفتاح: محذوف"))

    def test_bold_colon_safe_values_pass(self):
        self.assertEqual([], kinds("**secret:** [REDACTED]"))
        self.assertEqual([], kinds("**secret:** none"))
        self.assertEqual([], kinds("**secret:** in secure storage"))
        self.assertEqual([], kinds("**المفتاح:** محذوف"))
        self.assertEqual([], kinds("credentials: required"))
        self.assertEqual([], kinds("**credentials:** [REDACTED]"))
        self.assertEqual([], kinds("credentials policy: rotate every 90 days"))

    def test_prose_not_flagged(self):
        self.assertEqual([], kinds("password policy: rotate every 90 days"))
        self.assertEqual([], kinds("token_count: 12345"))
        self.assertEqual([], kinds("secretary: synthetic name"))

    def test_uuid_alone(self):
        self.assertEqual([], kinds("id 123e4567-e89b-12d3-a456-426614174000"))

    def test_url_without_password(self):
        self.assertEqual([], kinds("https://example.invalid/path"))


class Cli(unittest.TestCase):
    def run_guard(self, *args):
        here = Path(__file__).parent
        return subprocess.run(
            [sys.executable, str(here / "delivery_secret_leak_guard.py"), *args],
            capture_output=True, text=True)

    def test_clean_exit_0(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "clean.md"
            p.write_text("SHA-256 " + "b" * 64 + "\napi_key: [REDACTED]\n")
            self.assertEqual(0, self.run_guard(str(p)).returncode)

    def test_planted_exit_1_and_value_withheld(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "planted.md"
            p.write_text(f"api_key: {FAKE}\n")
            r = self.run_guard(str(p))
            self.assertEqual(1, r.returncode)
            self.assertNotIn(FAKE, r.stdout + r.stderr)

    def test_absent_exit_2(self):
        self.assertEqual(2, self.run_guard("/nonexistent/nope.md").returncode)

    def test_no_arg_exit_2(self):
        self.assertEqual(2, self.run_guard().returncode)


if __name__ == "__main__":
    unittest.main()
