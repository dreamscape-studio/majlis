import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from profile_display_name_guard import MAX_NAME_LENGTH, check

HERE = Path(__file__).parent


def one(name, pid="u1", **extra):
    entry = {"id": pid, "display_name": name}
    entry.update(extra)
    return {"profiles": [entry]}


class CheckTests(unittest.TestCase):
    def test_clean_arabic(self):
        self.assertEqual(check(one("نيوك المصمم")), set())

    def test_clean_english_with_emoji(self):
        self.assertEqual(check(one("Nyok 🎨")), set())

    def test_at_cap_ok(self):
        self.assertEqual(check(one("a" * MAX_NAME_LENGTH)), set())

    def test_over_cap(self):
        self.assertIn("DISPLAY_NAME_TOO_LONG",
                      check(one("a" * (MAX_NAME_LENGTH + 1))))

    def test_empty_and_whitespace(self):
        self.assertIn("DISPLAY_NAME_EMPTY", check(one("")))
        self.assertIn("DISPLAY_NAME_EMPTY", check(one("   ")))

    def test_missing_and_not_string(self):
        self.assertIn("DISPLAY_NAME_MISSING",
                      check({"profiles": [{"id": "u1"}]}))
        self.assertIn("DISPLAY_NAME_NOT_STRING", check(one(42)))
        self.assertIn("DISPLAY_NAME_NOT_STRING", check(one(True)))

    def test_padded_name(self):
        self.assertIn("DISPLAY_NAME_WHITESPACE", check(one(" Nyok ")))

    def test_multiline_and_control(self):
        self.assertIn("DISPLAY_NAME_MULTILINE", check(one("a\nb")))
        self.assertIn("DISPLAY_NAME_CONTROL_CHARS", check(one("a\tb")))
        self.assertIn("DISPLAY_NAME_CONTROL_CHARS", check(one("a\x7fb")))

    def test_bidi_and_invisible(self):
        self.assertIn("DISPLAY_NAME_BIDI_CONTROL", check(one("مرحبا\u202eخدعة")))
        self.assertIn("DISPLAY_NAME_INVISIBLE_CHARS", check(one("hi\u200bthere")))

    def test_link_and_html(self):
        self.assertIn("DISPLAY_NAME_LINK_PRESENT",
                      check(one("see https://example.org")))
        self.assertIn("DISPLAY_NAME_LINK_PRESENT", check(one("example.com")))
        self.assertIn("DISPLAY_NAME_HTML_PRESENT", check(one("<b>Nyok</b>")))

    def test_placeholder_name(self):
        for name in ("tbd", "TODO", "*", "unknown", "user"):
            self.assertIn("DISPLAY_NAME_PLACEHOLDER", check(one(name)), name)

    def test_reserved_impersonation(self):
        for name in ("admin", "Support", "المشرف", "majlis support"):
            self.assertIn("DISPLAY_NAME_RESERVED", check(one(name)), name)

    def test_leading_combining_mark(self):
        self.assertIn("DISPLAY_NAME_LEADING_MARK", check(one("\u064bنيوك")))

    def test_symbol_only(self):
        self.assertIn("DISPLAY_NAME_NO_LETTER_OR_DIGIT", check(one("🎨🎨")))
        self.assertIn("DISPLAY_NAME_NO_LETTER_OR_DIGIT", check(one("---")))

    def test_placeholder_and_padded_ids(self):
        self.assertIn("PROFILE_ID_PLACEHOLDER", check(one("Nyok", pid="tbd")))
        data = {"profiles": [{"id": "u1", "display_name": "A"},
                             {"id": " u1 ", "display_name": "B"}]}
        self.assertIn("DUPLICATE_PROFILE_ID", check(data))

    def test_numeric_secret(self):
        self.assertIn("SECRET_LITERAL", check(one("Nyok", api_key=12345678)))

    def test_secret_value_and_redacted(self):
        self.assertIn("SECRET_LITERAL", check(one("token sk-abcdefgh1234")))
        self.assertNotIn("SECRET_LITERAL",
                         check(one("Nyok", api_key="[redacted]")))

    def test_profiles_empty_and_entry_empty(self):
        self.assertIn("PROFILES_EMPTY", check({"profiles": []}))
        self.assertIn("PROFILE_ENTRY_EMPTY", check({"profiles": [{}]}))

    # --- R1 (Muse 11 review): four returned defects ---
    def test_r1_arabic_letter_mark_bidi(self):
        self.assertIn("DISPLAY_NAME_BIDI_CONTROL",
                      check(one("نيوك\u061cالمصمم")))

    def test_r1_invisible_format_chars(self):
        for ch in ("\u206a", "\ufff9", "\U000e0041", "\u034f",
                   "\u2060", "\ufeff", "\u00ad", "\u180e"):
            self.assertIn("DISPLAY_NAME_INVISIBLE_CHARS",
                          check(one("Ny" + ch + "ok")), hex(ord(ch)))

    def test_r1_zwnj_zwj_exceptions_stay_clean(self):
        self.assertEqual(check(one("می\u200cخواهم")), set())
        self.assertEqual(check(one("Nyok \U0001f468\u200d\U0001f3a8")), set())

    def test_r1_reserved_normalization_bypasses(self):
        for name in ("المش\u0640\u0640رف", "المشرف\u064b", "admin!",
                     "majlis  support", "Majlis-Support", "الدعم."):
            self.assertIn("DISPLAY_NAME_RESERVED", check(one(name)), name)

    def test_r1_bearer_and_token_secret_fields(self):
        self.assertIn("SECRET_LITERAL", check(one("Nyok", bearer="live-value")))
        self.assertIn("SECRET_LITERAL", check(one("Nyok", token="live-value")))
        self.assertIn("SECRET_LITERAL", check(one("Nyok", token=12345)))
        self.assertNotIn("SECRET_LITERAL",
                         check(one("Nyok", token="[redacted]")))

    # --- R2 (Muse 11 recheck R1): two returned defects ---
    def test_r2_reserved_zwnj_zwj_bypass(self):
        for name in ("ad\u200cmin", "ad\u200dmin",
                     "المش\u200cرف", "المش\u200dرف"):
            codes = check(one(name))
            self.assertIn("DISPLAY_NAME_RESERVED", codes, repr(name))
            # The ZWNJ/ZWJ invisible-check exception itself stays.
            self.assertNotIn("DISPLAY_NAME_INVISIBLE_CHARS", codes, repr(name))

    def test_r2_bearer_token_and_compound_secret_fields(self):
        self.assertIn("SECRET_LITERAL",
                      check(one("Nyok", bearerToken="live-value")))
        self.assertIn("SECRET_LITERAL",
                      check(one("Nyok", bearer_token=12345)))
        for key in ("apiToken", "idToken", "oauthToken", "csrfToken",
                    "jwt", "secretKey", "signingKey", "webhookSecret"):
            self.assertIn("SECRET_LITERAL",
                          check(one("Nyok", **{key: "live-value"})), key)
        self.assertNotIn("SECRET_LITERAL",
                         check(one("Nyok", bearerToken="[redacted]")))


class CliTests(unittest.TestCase):
    def run_cli(self, payload_text):
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False,
                                         encoding="utf-8") as fh:
            fh.write(payload_text)
            name = fh.name
        return subprocess.run(
            [sys.executable, str(HERE / "profile_display_name_guard.py"), name],
            capture_output=True, text=True)

    def test_cli_clean_exit0(self):
        r = self.run_cli(json.dumps(one("نيوك")))
        self.assertEqual(r.returncode, 0)
        self.assertEqual(json.loads(r.stdout), {"codes": [], "ok": True})

    def test_cli_planted_exit1_no_echo(self):
        r = self.run_cli(json.dumps(one("go https://example.org")))
        self.assertEqual(r.returncode, 1)
        self.assertNotIn("example", r.stdout)

    def test_cli_missing_exit2(self):
        r = subprocess.run(
            [sys.executable, str(HERE / "profile_display_name_guard.py"),
             str(HERE / "samples" / "missing.json")],
            capture_output=True, text=True)
        self.assertEqual(r.returncode, 2)
        self.assertIn("UNREADABLE_INPUT", r.stdout)

    def test_cli_duplicate_keys_exit2(self):
        r = self.run_cli('{"profiles": [], "profiles": []}')
        self.assertEqual(r.returncode, 2)


if __name__ == "__main__":
    unittest.main()
