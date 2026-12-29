#!/usr/bin/env python3
"""Tests for arb_placeholder_parity.py (I-166). Stdlib unittest only."""

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from arb_placeholder_parity import (  # noqa: E402
    PlaceholderError, compare, extract_placeholders, load_arb, run,
    safe_text)

CLI = HERE / "arb_placeholder_parity.py"
EXAMPLES = HERE / "examples"
SECRET = "SECRET-VALUE-DO-NOT-PRINT"


class ExtractTests(unittest.TestCase):
    def test_simple(self):
        self.assertEqual(extract_placeholders("Hi {name}, {count} new"),
                         {"name", "count"})

    def test_no_placeholders(self):
        self.assertEqual(extract_placeholders("plain text"), set())

    def test_repeated_placeholder_is_one_name(self):
        self.assertEqual(extract_placeholders("{name} and {name}"), {"name"})

    def test_typed_and_styled(self):
        self.assertEqual(
            extract_placeholders("{n, number} on {d, date, yyyy-MM-dd}"),
            {"n", "d"})

    def test_plural_branch_words_not_extracted(self):
        msg = "{count, plural, =0 {none} one {one} few {few} other {{count}}}"
        self.assertEqual(extract_placeholders(msg), {"count"})

    def test_select_branch_words_not_extracted(self):
        msg = "{gender, select, female {she} male {he} other {they}}"
        self.assertEqual(extract_placeholders(msg), {"gender"})

    def test_nested_placeholder_in_branch(self):
        msg = "{count, plural, other {{name} has {count}}}"
        self.assertEqual(extract_placeholders(msg), {"count", "name"})

    def test_nested_plural_inside_select(self):
        msg = ("{gender, select, female {{count, plural, other {her {count}}}}"
               " other {{count, plural, other {their {count}}}}}")
        self.assertEqual(extract_placeholders(msg), {"gender", "count"})

    def test_plural_offset_and_hash(self):
        msg = "{count, plural, offset:1 =0 {none} other {# more}}"
        self.assertEqual(extract_placeholders(msg), {"count"})

    def test_selectordinal(self):
        msg = "{rank, selectordinal, one {#st} other {#th}}"
        self.assertEqual(extract_placeholders(msg), {"rank"})

    def test_doubled_apostrophe_is_literal(self):
        self.assertEqual(extract_placeholders("it''s {name}"), {"name"})

    def test_quoted_braces_are_literal(self):
        self.assertEqual(extract_placeholders("use '{name}' literally"), set())
        self.assertEqual(extract_placeholders("literal '{}' braces"), set())

    def test_lone_apostrophe_before_letter_is_literal(self):
        self.assertEqual(extract_placeholders("l'utilisateur {name}"),
                         {"name"})

    def test_quoted_hash_inside_plural(self):
        msg = "{count, plural, other {'#' means {count}}}"
        self.assertEqual(extract_placeholders(msg), {"count"})

    def assert_kind(self, msg, kind):
        with self.assertRaises(PlaceholderError) as ctx:
            extract_placeholders(msg)
        self.assertEqual(ctx.exception.kind, kind)

    def test_bare_empty_braces_rejected(self):
        self.assert_kind("value {}", "invalid-placeholder-name")

    def test_digit_name_rejected(self):
        self.assert_kind("{1abc}", "invalid-placeholder-name")

    def test_unbalanced_open(self):
        self.assert_kind("Hi {name", "unbalanced-open-brace")

    def test_unbalanced_close(self):
        self.assert_kind("Hi name}", "unbalanced-close-brace")

    def test_unterminated_quote(self):
        self.assert_kind("'{name}", "unterminated-quoted-literal")

    def test_missing_other_branch(self):
        self.assert_kind("{c, plural, one {x}}", "missing-other-branch")
        self.assert_kind("{g, select, female {x}}", "missing-other-branch")

    def test_duplicate_selector(self):
        self.assert_kind("{c, plural, one {x} one {y} other {z}}",
                         "duplicate-branch-selector")

    def test_invalid_plural_selector(self):
        self.assert_kind("{c, plural, some {x} other {y}}",
                         "invalid-plural-selector")

    def test_unknown_type(self):
        self.assert_kind("{x, frobnicate}", "unknown-placeholder-type")

    def test_branch_type_without_branches(self):
        self.assert_kind("{c, plural}", "missing-branches")


class FileCase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def write(self, name, content):
        path = self.dir / name
        path.write_text(content, encoding="utf-8")
        return str(path)

    def write_json(self, name, obj):
        return self.write(name, json.dumps(obj, ensure_ascii=False))

    def kinds(self, issues):
        return sorted(i.kind for i in issues)


class LoadTests(FileCase):
    def test_duplicate_top_level_key(self):
        path = self.write("a.arb", '{"greeting": "hi", "greeting": "yo"}')
        result = load_arb(path)
        self.assertEqual(self.kinds(result.issues), ["duplicate-key"])
        self.assertEqual(result.issues[0].key, "greeting")

    def test_duplicate_nested_metadata_key(self):
        path = self.write(
            "a.arb",
            '{"greeting": "hi {name}", "@greeting": {"placeholders":'
            ' {"name": {"type": "String"}, "name": {"type": "int"}}}}')
        self.assertIn("duplicate-key", self.kinds(load_arb(path).issues))

    def test_invalid_json_is_input_error(self):
        result = load_arb(self.write("a.arb", "{not json"))
        self.assertTrue(result.input_error.startswith("invalid-json"))

    def test_nan_and_infinity_rejected(self):
        for token in ("NaN", "Infinity", "-Infinity"):
            result = load_arb(self.write("a.arb", '{"x": %s}' % token))
            self.assertEqual(result.input_error,
                             f"non-json-constant:{token}", token)

    def test_top_level_not_object(self):
        result = load_arb(self.write("a.arb", '["x"]'))
        self.assertEqual(result.input_error, "top-level-not-object")

    def test_missing_file_is_input_error(self):
        result = load_arb(str(self.dir / "nope.arb"))
        self.assertTrue(result.input_error.startswith("unreadable-file"))

    def test_invalid_utf8_is_input_error(self):
        path = self.dir / "a.arb"
        path.write_bytes(b'{"x": "\xff"}')
        self.assertTrue(load_arb(str(path)).input_error
                        .startswith("invalid-utf8"))

    def test_non_string_values(self):
        path = self.write_json("a.arb",
                               {"a": 1, "b": True, "c": None, "d": ["x"],
                                "e": {"x": 1}, "ok": "fine"})
        result = load_arb(path)
        self.assertEqual(self.kinds(result.issues),
                         ["non-string-value"] * 5)

    def test_locale_metadata_type_checked_and_excluded(self):
        path = self.write_json("a.arb", {"@@locale": 7, "greeting": "hi"})
        result = load_arb(path)
        self.assertEqual(self.kinds(result.issues), ["metadata-type"])
        self.assertEqual(set(result.messages), {"greeting"})

    def test_metadata_excluded_from_messages(self):
        path = self.write_json("a.arb", {
            "@@locale": "ar", "@@last_modified": "2026-12-28",
            "greeting": "hi {name}",
            "@greeting": {"description": "d",
                          "placeholders": {"name": {"type": "String"}}}})
        result = load_arb(path)
        self.assertEqual(result.issues, [])
        self.assertEqual(result.messages, {"greeting": {"name"}})

    def test_metadata_wrong_types(self):
        path = self.write_json("a.arb", {
            "greeting": "hi", "@greeting": "not-an-object",
            "other": "x", "@other": {"description": 3,
                                     "placeholders": ["name"]}})
        self.assertEqual(self.kinds(load_arb(path).issues),
                         ["metadata-type"] * 3)

    def test_orphan_metadata(self):
        path = self.write_json("a.arb",
                               {"greeting": "hi", "@ghost": {"description": "d"}})
        self.assertEqual(self.kinds(load_arb(path).issues),
                         ["orphan-metadata"])

    def test_metadata_placeholder_mismatch(self):
        path = self.write_json("a.arb", {
            "greeting": "hi {name} {count}",
            "@greeting": {"placeholders": {"name": {"type": "String"},
                                           "extra": {"type": "String"}}}})
        issues = load_arb(path).issues
        self.assertEqual(self.kinds(issues),
                         ["metadata-placeholder-mismatch"])
        self.assertIn("undeclared=[count]", issues[0].detail)
        self.assertIn("unused=[extra]", issues[0].detail)

    def test_invalid_key_name(self):
        path = self.write_json("a.arb", {"not a key": "hi", "9lives": "x"})
        self.assertEqual(self.kinds(load_arb(path).issues),
                         ["invalid-key"] * 2)

    def test_placeholder_syntax_issue_names_key_only(self):
        path = self.write_json("a.arb", {"greeting": SECRET + " {name"})
        issues = load_arb(path).issues
        self.assertEqual(self.kinds(issues), ["placeholder-syntax"])
        self.assertNotIn(SECRET, issues[0].line())


class CompareTests(FileCase):
    def test_missing_extra_and_placeholder_mismatch(self):
        ref = load_arb(self.write_json("ar.arb", {
            "a": "x {name}", "b": "y", "c": "z {count}"}))
        other = load_arb(self.write_json("en.arb", {
            "a": "x {username}", "c": "z", "d": "extra"}))
        issues = compare(ref, other)
        self.assertEqual(self.kinds(issues),
                         ["extra-key", "missing-key", "placeholder-mismatch",
                          "placeholder-mismatch"])
        by_key = {i.key: i for i in issues
                  if i.kind == "placeholder-mismatch"}
        self.assertIn("missing=[name] extra=[username]", by_key["a"].detail)
        self.assertIn("missing=[count] extra=[-]", by_key["c"].detail)

    def test_clean_parity_with_metadata_only_in_reference(self):
        ref = load_arb(self.write_json("ar.arb", {
            "@@locale": "ar", "a": "x {name}",
            "@a": {"placeholders": {"name": {"type": "String"}}}}))
        other = load_arb(self.write_json("en.arb",
                                         {"@@locale": "en", "a": "x {name}"}))
        self.assertEqual(compare(ref, other), [])

    def test_run_clean_exit_0(self):
        ref = self.write_json("ar.arb", {"a": "x {name}"})
        en = self.write_json("en.arb", {"a": "y {name}"})
        fr = self.write_json("fr.arb", {"a": "z {name}"})
        code, errors, issues = run(ref, [en, fr])
        self.assertEqual((code, errors, issues), (0, [], []))

    def test_run_issues_exit_1(self):
        ref = self.write_json("ar.arb", {"a": "x"})
        en = self.write_json("en.arb", {"b": "y"})
        code, _, issues = run(ref, [en])
        self.assertEqual(code, 1)
        self.assertEqual(self.kinds(issues), ["extra-key", "missing-key"])

    def test_run_input_error_exit_2_beats_issues(self):
        ref = self.write_json("ar.arb", {"a": "x"})
        bad = self.write("en.arb", "{broken")
        code, errors, _ = run(ref, [bad])
        self.assertEqual(code, 2)
        self.assertEqual(len(errors), 1)

    def test_run_empty_reference_exit_2(self):
        ref = self.write_json("ar.arb", {"@@locale": "ar"})
        en = self.write_json("en.arb", {"a": "y"})
        code, errors, _ = run(ref, [en])
        self.assertEqual(code, 2)
        self.assertIn("empty-reference", errors[0])

    def test_run_duplicate_file_argument_exit_2(self):
        ref = self.write_json("ar.arb", {"a": "x"})
        code, errors, _ = run(ref, [ref])
        self.assertEqual(code, 2)
        self.assertIn("duplicate-file-argument", errors[0])

    def test_run_missing_comparison_file_exit_2(self):
        ref = self.write_json("ar.arb", {"a": "x"})
        code, _, _ = run(ref, [str(self.dir / "gone.arb")])
        self.assertEqual(code, 2)

    def test_values_never_in_output(self):
        ref = self.write_json("ar.arb", {"a": SECRET + " {name}"})
        en = self.write_json("en.arb", {"a": SECRET, "b": SECRET})
        _, errors, issues = run(ref, [en])
        blob = "\n".join(errors + [i.line() for i in issues])
        self.assertNotIn(SECRET, blob)


class CliTests(FileCase):
    def cli(self, *args):
        return subprocess.run([sys.executable, str(CLI), *args],
                              capture_output=True, text=True, timeout=60)

    def test_cli_clean_examples_exit_0(self):
        proc = self.cli("--reference", str(EXAMPLES / "clean/app_ar.arb"),
                        str(EXAMPLES / "clean/app_en.arb"),
                        str(EXAMPLES / "clean/app_fr.arb"))
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertIn("OK ", proc.stdout)

    def test_cli_broken_examples_exit_1(self):
        proc = self.cli("--reference", str(EXAMPLES / "broken/app_ar.arb"),
                        str(EXAMPLES / "broken/app_en.arb"))
        self.assertEqual(proc.returncode, 1)
        self.assertIn("missing-key key=unreadCount", proc.stdout)
        self.assertIn("extra-key key=extraKey", proc.stdout)
        self.assertIn("placeholder-mismatch key=greeting", proc.stdout)

    def test_cli_zero_comparisons_exit_2(self):
        proc = self.cli("--reference", str(EXAMPLES / "clean/app_ar.arb"))
        self.assertEqual(proc.returncode, 2)

    def test_cli_missing_reference_arg_exit_2(self):
        proc = self.cli(str(EXAMPLES / "clean/app_en.arb"))
        self.assertEqual(proc.returncode, 2)

    def test_cli_missing_file_exit_2(self):
        proc = self.cli("--reference", str(EXAMPLES / "clean/app_ar.arb"),
                        str(self.dir / "gone.arb"))
        self.assertEqual(proc.returncode, 2)
        self.assertIn("INPUT-ERROR", proc.stdout)

    def test_cli_json_format(self):
        proc = self.cli("--format", "json",
                        "--reference", str(EXAMPLES / "broken/app_ar.arb"),
                        str(EXAMPLES / "broken/app_en.arb"))
        self.assertEqual(proc.returncode, 1)
        payload = json.loads(proc.stdout)
        self.assertEqual(payload["exit_code"], 1)
        self.assertEqual(len(payload["issues"]), 3)
        self.assertEqual(payload["input_errors"], [])


def nested_icu(levels):
    return "{n, plural, other {" * levels + "x" + "}}" * levels


class DepthTests(FileCase):
    """R1: deep ICU / deep JSON fail closed, never a traceback."""

    def test_icu_nesting_500_is_placeholder_syntax_issue(self):
        with self.assertRaises(PlaceholderError) as ctx:
            extract_placeholders(nested_icu(500))
        self.assertEqual(ctx.exception.kind, "nesting-too-deep")
        ref = self.write_json("ar.arb", {"a": nested_icu(500)})
        en = self.write_json("en.arb", {"a": "x"})
        code, errors, issues = run(ref, [en])
        self.assertEqual(code, 1)
        self.assertEqual(errors, [])
        self.assertEqual(self.kinds(issues), ["placeholder-syntax"])
        self.assertIn("error=nesting-too-deep", issues[0].detail)

    def test_icu_nesting_at_limit_still_parses(self):
        self.assertEqual(extract_placeholders(nested_icu(100)), {"n"})
        with self.assertRaises(PlaceholderError):
            extract_placeholders(nested_icu(101))

    def test_json_nesting_10000_is_input_error(self):
        deep = '{"a":' * 10000 + '"x"' + "}" * 10000
        result = load_arb(self.write("deep.arb", deep))
        self.assertTrue(result.input_error.startswith("json-nesting-too-deep"),
                        result.input_error)
        ref = self.write_json("ar.arb", {"a": "x"})
        code, errors, _ = run(ref, [self.write("deep2.arb", deep)])
        self.assertEqual(code, 2)
        self.assertTrue(any("json-nesting-too-deep" in e for e in errors))

    def test_braces_inside_strings_do_not_count_as_json_depth(self):
        path = self.write_json("a.arb", {"a": "{" * 500 + "}" * 500})
        self.assertIsNone(load_arb(path).input_error)

    def cli(self, *args):
        return subprocess.run([sys.executable, str(CLI), *args],
                              capture_output=True, text=True, timeout=60)

    def test_cli_deep_icu_json_format_is_valid_json(self):
        ref = self.write_json("ar.arb", {"a": nested_icu(500)})
        en = self.write_json("en.arb", {"a": "x"})
        proc = self.cli("--format", "json", "--reference", ref, en)
        self.assertEqual(proc.returncode, 1, proc.stdout + proc.stderr)
        self.assertNotIn("Traceback", proc.stderr)
        payload = json.loads(proc.stdout)  # must be valid JSON
        self.assertEqual(payload["exit_code"], 1)
        self.assertEqual([i["kind"] for i in payload["issues"]],
                         ["placeholder-syntax"])

    def test_cli_deep_json_json_format_is_valid_json(self):
        ref = self.write_json("ar.arb", {"a": "x"})
        deep = self.write("deep.arb", '{"a":' * 10000 + '"x"' + "}" * 10000)
        proc = self.cli("--format", "json", "--reference", ref, deep)
        self.assertEqual(proc.returncode, 2, proc.stdout + proc.stderr)
        self.assertNotIn("Traceback", proc.stderr)
        payload = json.loads(proc.stdout)
        self.assertEqual(payload["exit_code"], 2)
        self.assertTrue(any("json-nesting-too-deep" in e
                            for e in payload["input_errors"]))


class SafeTextTests(FileCase):
    """R2: unsafe key/file names cannot forge lines or inject ANSI."""

    def test_safe_text_escapes_unsafe_and_keeps_safe(self):
        self.assertEqual(safe_text("greeting"), "greeting")
        self.assertEqual(safe_text("examples/clean/app_ar.arb"),
                         "examples/clean/app_ar.arb")
        self.assertEqual(safe_text(""), '""')
        self.assertEqual(safe_text("a\nb"), '"a\\nb"')
        self.assertEqual(safe_text("\x1b[31mred"), '"\\u001b[31mred"')
        self.assertEqual(safe_text("a\rb\tc\x7fd"), '"a\\rb\\tc\\u007fd"')
        self.assertEqual(safe_text("a b"), '"a b"')
        self.assertNotIn("\x1b", safe_text("\x1b[31m"))
        self.assertNotIn("\n", safe_text("x\nOK reference=fake"))

    def test_cli_newline_and_ansi_keys_cannot_forge_ok_line(self):
        forged = "evil\nOK reference=fake compared=1 issues=0"
        ref = self.write_json("ar.arb", {"a": "x"})
        en = self.write_json("en.arb",
                             {"a": "x", forged: SECRET, "\x1b[31mred": "y"})
        proc = subprocess.run(
            [sys.executable, str(CLI), "--reference", ref, en],
            capture_output=True, text=True, timeout=60)
        self.assertEqual(proc.returncode, 1)
        self.assertNotIn("\x1b", proc.stdout)
        self.assertNotIn(SECRET, proc.stdout)
        lines = proc.stdout.splitlines()
        self.assertFalse(any(line.startswith("OK ") for line in lines),
                         proc.stdout)
        self.assertIn("\\nOK reference=fake", proc.stdout)
        self.assertIn("\\u001b[31mred", proc.stdout)
        self.assertTrue(lines[-1].startswith("FAIL exit=1"), proc.stdout)

    def test_cli_unsafe_file_name_in_input_error_is_escaped(self):
        ref = self.write_json("ar.arb", {"a": "x"})
        gone = str(self.dir / "gone\nOK reference=fake.arb")
        proc = subprocess.run(
            [sys.executable, str(CLI), "--reference", ref, gone],
            capture_output=True, text=True, timeout=60)
        self.assertEqual(proc.returncode, 2)
        lines = proc.stdout.splitlines()
        self.assertFalse(any(line.startswith("OK ") for line in lines),
                         proc.stdout)
        self.assertIn("\\nOK reference=fake", proc.stdout)


class HardlinkTests(FileCase):
    """R3: the same file via hardlink is a duplicate-file input error."""

    def test_run_hardlink_duplicate_exit_2(self):
        ref = self.write_json("ar.arb", {"a": "x {name}"})
        link = str(self.dir / "en.arb")
        try:
            os.link(ref, link)
        except (OSError, NotImplementedError) as exc:
            self.skipTest(f"hardlinks unsupported here: {exc}")
        code, errors, _ = run(ref, [link])
        self.assertEqual(code, 2)
        self.assertIn("duplicate-file-argument", errors[0])

    def test_run_distinct_files_same_content_still_clean(self):
        ref = self.write_json("ar.arb", {"a": "x {name}"})
        en = self.write_json("en.arb", {"a": "x {name}"})
        self.assertEqual(run(ref, [en])[0], 0)


class NumericSelectorTests(unittest.TestCase):
    """R4: =1 / =1.0 / =01 are the same plural selector."""

    def assert_duplicate(self, msg):
        with self.assertRaises(PlaceholderError) as ctx:
            extract_placeholders(msg)
        self.assertEqual(ctx.exception.kind, "duplicate-branch-selector")

    def test_equal_one_and_one_point_zero_collide(self):
        self.assert_duplicate("{n, plural, =1 {a} =1.0 {b} other {c}}")

    def test_equal_zero_padded_collides(self):
        self.assert_duplicate("{n, plural, =01 {a} =1 {b} other {c}}")
        self.assert_duplicate("{n, plural, =0 {a} =0.0 {b} other {c}}")
        self.assert_duplicate(
            "{n, selectordinal, =2 {a} =2.00 {b} other {c}}")

    def test_distinct_numeric_selectors_still_parse(self):
        msg = "{n, plural, =0 {a} =1 {b} =1.5 {c} =10 {d} other {e}}"
        self.assertEqual(extract_placeholders(msg), {"n"})


class BomTests(FileCase):
    """A leading UTF-8 BOM is accepted (documented in README)."""

    def test_bom_file_loads_clean(self):
        path = self.dir / "bom.arb"
        path.write_bytes(b"\xef\xbb\xbf" +
                         json.dumps({"a": "x {name}"}).encode("utf-8"))
        result = load_arb(str(path))
        self.assertIsNone(result.input_error)
        self.assertEqual(result.issues, [])
        self.assertEqual(result.messages, {"a": {"name"}})


if __name__ == "__main__":
    unittest.main(verbosity=2)
