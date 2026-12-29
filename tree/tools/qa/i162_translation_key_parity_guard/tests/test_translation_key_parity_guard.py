"""Tests for the I-162 translation-key parity guard (stdlib only)."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import translation_key_parity_guard as guard  # noqa: E402

BASE_KEYS = {"appName": "Majlis", "homeTitle": "Home", "settings": "Settings"}


def write_catalog(directory, locale, keys=None, extra=None, raw=None):
    path = Path(directory) / f"app_{locale}.arb"
    if raw is not None:
        path.write_bytes(raw)
        return path
    data = {"@@locale": locale}
    data.update(BASE_KEYS if keys is None else keys)
    if extra:
        data.update(extra)
    path.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
    return path


def write_all(directory, mutate=None):
    for locale in guard.EXPECTED_LOCALES:
        if mutate and locale in mutate:
            mutate[locale](directory, locale)
        else:
            write_catalog(directory, locale)


class ParityGuardTest(unittest.TestCase):
    def run_guard(self, directory, **kw):
        return guard.check_directory(Path(directory), **kw)

    def codes(self, issues):
        return [i.code for i in issues]

    def test_complete_fourteen_locales_pass(self):
        with tempfile.TemporaryDirectory() as d:
            write_all(d)
            issues, fatal, counts = self.run_guard(d)
            self.assertEqual(issues, [])
            self.assertFalse(fatal)
            self.assertEqual(len(counts), 14)
            self.assertTrue(all(v == 3 for v in counts.values()))

    def test_missing_key_fails(self):
        with tempfile.TemporaryDirectory() as d:
            def drop(directory, locale):
                keys = dict(BASE_KEYS)
                del keys["settings"]
                write_catalog(directory, locale, keys=keys)
            write_all(d, {"fr": drop})
            issues, fatal, _ = self.run_guard(d)
            self.assertFalse(fatal)
            self.assertEqual(self.codes(issues), ["TKP-MISSING-KEY"])
            self.assertEqual(issues[0].locale, "fr")
            self.assertIn("settings", issues[0].detail)

    def test_extra_key_fails(self):
        with tempfile.TemporaryDirectory() as d:
            def add(directory, locale):
                keys = dict(BASE_KEYS, onlyHere="x")
                write_catalog(directory, locale, keys=keys)
            write_all(d, {"ja": add})
            issues, fatal, _ = self.run_guard(d)
            self.assertFalse(fatal)
            self.assertEqual(self.codes(issues), ["TKP-EXTRA-KEY"])
            self.assertEqual(issues[0].locale, "ja")

    def test_missing_and_extra_in_same_locale_both_reported(self):
        with tempfile.TemporaryDirectory() as d:
            def swap(directory, locale):
                write_catalog(directory, locale,
                              keys={"appName": "x", "homeTitle": "y", "bogus": "z"})
            write_all(d, {"ru": swap})
            issues, _, _ = self.run_guard(d)
            self.assertEqual(sorted(self.codes(issues)),
                             ["TKP-EXTRA-KEY", "TKP-MISSING-KEY"])

    def test_missing_locale_file_is_fatal(self):
        with tempfile.TemporaryDirectory() as d:
            write_all(d, {"ko": lambda directory, locale: None})
            issues, fatal, _ = self.run_guard(d)
            self.assertTrue(fatal)
            self.assertIn("TKP-MISSING-LOCALE", self.codes(issues))

    def test_unexpected_variant_file_fails_closed(self):
        with tempfile.TemporaryDirectory() as d:
            write_all(d)
            write_catalog(d, "pt_BR")
            issues, fatal, _ = self.run_guard(d)
            self.assertFalse(fatal)
            self.assertEqual(self.codes(issues), ["TKP-UNEXPECTED-FILE"])

    def test_locale_declaration_mismatch(self):
        with tempfile.TemporaryDirectory() as d:
            def wrong(directory, locale):
                path = Path(directory) / f"app_{locale}.arb"
                data = {"@@locale": "en", **BASE_KEYS}
                path.write_text(json.dumps(data), encoding="utf-8")
            write_all(d, {"de": wrong})
            issues, _, _ = self.run_guard(d)
            self.assertEqual(self.codes(issues), ["TKP-LOCALE"])

    def test_orphan_metadata_and_non_string_value(self):
        with tempfile.TemporaryDirectory() as d:
            def bad(directory, locale):
                write_catalog(directory, locale,
                              keys={**BASE_KEYS, "count": 3},
                              extra={"@ghost": {"description": "x"}})
            write_all(d, {"es": bad})
            issues, _, _ = self.run_guard(d)
            self.assertIn("TKP-ORPHAN-METADATA", self.codes(issues))
            self.assertIn("TKP-VALUE-TYPE", self.codes(issues))
            self.assertIn("TKP-EXTRA-KEY", self.codes(issues))

    def test_duplicate_json_key_is_fatal(self):
        with tempfile.TemporaryDirectory() as d:
            def dupe(directory, locale):
                write_catalog(directory, locale,
                              raw=b'{"@@locale":"tr","appName":"a","appName":"b",'
                                  b'"homeTitle":"h","settings":"s"}')
            write_all(d, {"tr": dupe})
            issues, fatal, _ = self.run_guard(d)
            self.assertTrue(fatal)
            self.assertIn("TKP-PARSE", self.codes(issues))

    def test_invalid_json_and_non_utf8_are_fatal(self):
        with tempfile.TemporaryDirectory() as d:
            write_all(d, {
                "hi": lambda directory, locale: write_catalog(
                    directory, locale, raw=b"{not json"),
                "ur": lambda directory, locale: write_catalog(
                    directory, locale, raw=b'{"appName":"\xff"}'),
            })
            issues, fatal, _ = self.run_guard(d)
            self.assertTrue(fatal)
            self.assertIn("TKP-PARSE", self.codes(issues))
            self.assertIn("TKP-ENCODING", self.codes(issues))

    def test_template_locale_is_configurable(self):
        with tempfile.TemporaryDirectory() as d:
            write_all(d)
            issues, fatal, counts = self.run_guard(d, template="ar")
            self.assertEqual(issues, [])
            self.assertFalse(fatal)
            self.assertEqual(counts["ar"], 3)

    def test_unknown_template_is_fatal(self):
        with tempfile.TemporaryDirectory() as d:
            write_all(d)
            issues, fatal, _ = self.run_guard(d, template="xx")
            self.assertTrue(fatal)
            self.assertEqual(self.codes(issues), ["TKP-TEMPLATE"])

    def test_cli_exit_codes(self):
        script = Path(__file__).resolve().parents[1] / "translation_key_parity_guard.py"
        with tempfile.TemporaryDirectory() as d:
            write_all(d)
            ok = subprocess.run([sys.executable, str(script), d],
                                capture_output=True, text=True)
            self.assertEqual(ok.returncode, 0, ok.stdout + ok.stderr)
            self.assertIn("PASS", ok.stdout)
            keys = dict(BASE_KEYS)
            del keys["appName"]
            write_catalog(d, "id", keys=keys)
            bad = subprocess.run([sys.executable, str(script), d],
                                 capture_output=True, text=True)
            self.assertEqual(bad.returncode, 1, bad.stdout + bad.stderr)
            self.assertIn("TKP-MISSING-KEY", bad.stdout)
            Path(d, "app_id.arb").write_bytes(b"{broken")
            fatal = subprocess.run([sys.executable, str(script), d],
                                   capture_output=True, text=True)
            self.assertEqual(fatal.returncode, 2, fatal.stdout + fatal.stderr)


if __name__ == "__main__":
    unittest.main()
