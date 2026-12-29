import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from profile_intro_guard import MAX_INTRO_LENGTH, check

HERE = Path(__file__).parent


def one(intro, pid="u1"):
    return {"profiles": [{"id": pid, "intro": intro}]}


class CheckTests(unittest.TestCase):
    def test_clean_arabic(self):
        self.assertEqual(check(one("مصمم واجهات وتجربة استخدام")), set())

    def test_clean_english_multiline(self):
        self.assertEqual(check(one("Designer\nMajlis member")), set())

    def test_empty_intro_is_clearing(self):
        self.assertEqual(check(one("")), set())

    def test_at_cap_ok(self):
        self.assertEqual(check(one("a" * MAX_INTRO_LENGTH)), set())

    def test_over_cap(self):
        self.assertIn("INTRO_TOO_LONG", check(one("a" * (MAX_INTRO_LENGTH + 1))))

    def test_whitespace_only(self):
        self.assertIn("INTRO_WHITESPACE_ONLY", check(one("   ")))

    def test_missing_intro(self):
        self.assertIn("INTRO_MISSING", check({"profiles": [{"id": "u1"}]}))

    def test_intro_not_string(self):
        self.assertIn("INTRO_NOT_STRING", check(one(42)))
        self.assertIn("INTRO_NOT_STRING", check(one(True)))

    def test_missing_id(self):
        self.assertIn("PROFILE_ID_MISSING", check({"profiles": [{"intro": "hi"}]}))

    def test_duplicate_id(self):
        data = {"profiles": [{"id": "u1", "intro": "a"}, {"id": "u1", "intro": "b"}]}
        self.assertIn("DUPLICATE_PROFILE_ID", check(data))

    def test_profiles_empty(self):
        self.assertIn("PROFILES_EMPTY", check({"profiles": []}))
        self.assertIn("PROFILES_EMPTY", check({}))

    def test_entry_empty(self):
        self.assertIn("PROFILE_ENTRY_EMPTY", check({"profiles": [{}]}))

    def test_control_chars(self):
        self.assertIn("INTRO_CONTROL_CHARS", check(one("hi\x07there")))
        self.assertIn("INTRO_CONTROL_CHARS", check(one("hi\tthere")))
        self.assertIn("INTRO_CONTROL_CHARS", check(one("hi\x7f")))

    def test_bidi_control(self):
        self.assertIn("INTRO_BIDI_CONTROL", check(one("مرحبا\u202eخدعة")))

    def test_invisible(self):
        self.assertIn("INTRO_INVISIBLE_CHARS", check(one("hi\u200bthere")))
        self.assertIn("INTRO_INVISIBLE_CHARS", check(one("\ufeffhi")))

    def test_too_many_lines(self):
        self.assertIn("INTRO_TOO_MANY_LINES", check(one("a\nb\nc\nd")))

    def test_link_https(self):
        self.assertIn("INTRO_LINK_PRESENT", check(one("see https://example.org/x")))

    def test_link_www(self):
        self.assertIn("INTRO_LINK_PRESENT", check(one("visit www.example.org")))

    def test_link_bare_domain(self):
        self.assertIn("INTRO_LINK_PRESENT", check(one("my site example.com here")))

    def test_link_markdown(self):
        self.assertIn("INTRO_LINK_PRESENT", check(one("[click](/path)")))

    def test_link_scheme(self):
        self.assertIn("INTRO_LINK_PRESENT", check(one("javascript:alert(1)")))

    def test_plain_sentence_no_link(self):
        self.assertEqual(check(one("I work on design. Systems and research.")), set())

    def test_html_present(self):
        self.assertIn("INTRO_HTML_PRESENT", check(one("<b>bold</b>")))
        self.assertIn("INTRO_HTML_PRESENT", check(one("&lt;script&gt;")))

    def test_secret_field(self):
        data = {"profiles": [{"id": "u1", "intro": "hi", "accessToken": "abc123"}]}
        self.assertIn("SECRET_LITERAL", check(data))

    def test_secret_value(self):
        self.assertIn("SECRET_LITERAL", check(one("token sk-abcdefgh1234")))

    def test_redacted_placeholder_ok(self):
        data = {"profiles": [{"id": "u1", "intro": "hi", "api_key": "[redacted]"}]}
        self.assertNotIn("SECRET_LITERAL", check(data))


class CliTests(unittest.TestCase):
    def run_cli(self, payload_text):
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False,
                                         encoding="utf-8") as fh:
            fh.write(payload_text)
            name = fh.name
        return subprocess.run([sys.executable, str(HERE / "profile_intro_guard.py"), name],
                              capture_output=True, text=True)

    def test_cli_clean_exit0(self):
        r = self.run_cli(json.dumps(one("مصمم")))
        self.assertEqual(r.returncode, 0)
        self.assertEqual(json.loads(r.stdout), {"codes": [], "ok": True})

    def test_cli_planted_exit1_no_echo(self):
        r = self.run_cli(json.dumps(one("go https://example.org \x07")))
        self.assertEqual(r.returncode, 1)
        self.assertNotIn("example", r.stdout)

    def test_cli_missing_file_exit2(self):
        r = subprocess.run([sys.executable, str(HERE / "profile_intro_guard.py"),
                            str(HERE / "samples" / "missing.json")],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 2)
        self.assertIn("UNREADABLE_INPUT", r.stdout)

    def test_cli_duplicate_keys_exit2(self):
        r = self.run_cli('{"profiles": [], "profiles": []}')
        self.assertEqual(r.returncode, 2)



class R1Tests(unittest.TestCase):
    """Muse 11 review seq 22122: three fail-open defects."""

    def test_placeholder_ids(self):
        for pid in ("tbd", "TODO", "*", "?", "unknown", "<id>", " xxx "):
            self.assertIn("PROFILE_ID_PLACEHOLDER", check(one("hi", pid=pid)), pid)

    def test_padded_duplicate_id(self):
        data = {"profiles": [{"id": "u1", "intro": "a"},
                             {"id": " u1 ", "intro": "b"}]}
        codes = check(data)
        self.assertIn("DUPLICATE_PROFILE_ID", codes)
        self.assertIn("PROFILE_ID_WHITESPACE", codes)

    def test_padded_id_alone_rejected(self):
        self.assertIn("PROFILE_ID_WHITESPACE", check(one("hi", pid=" u9 ")))

    def test_numeric_secret(self):
        data = {"profiles": [{"id": "u1", "intro": "hi", "api_key": 12345678}]}
        self.assertIn("SECRET_LITERAL", check(data))

    def test_bool_and_container_secret(self):
        for value in (True, ["x"], {"nested": "x"}):
            data = {"profiles": [{"id": "u1", "intro": "hi", "secret": value}]}
            self.assertIn("SECRET_LITERAL", check(data), repr(value))

    def test_empty_secret_values_ok(self):
        for value in (None, "", [], {}, "[redacted]", "***"):
            data = {"profiles": [{"id": "u1", "intro": "hi", "api_key": value}]}
            self.assertNotIn("SECRET_LITERAL", check(data), repr(value))


if __name__ == "__main__":
    unittest.main()
