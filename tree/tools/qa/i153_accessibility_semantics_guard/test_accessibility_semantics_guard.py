import json
import tempfile
import unittest
from pathlib import Path

import accessibility_semantics_guard as guard


def codes_for_manifest(elements):
    issues, seen = [], {}
    guard.check_manifest(elements, "m.json", issues, seen)
    return [i.code for i in issues]


def codes_for_dart(text):
    issues, seen = [], {}
    guard.check_dart(text, "a.dart", issues, seen)
    return [i.code for i in issues]


class ManifestTests(unittest.TestCase):
    def test_clean_manifest(self):
        self.assertEqual(codes_for_manifest([
            {"id": "save", "label": "حفظ", "role": "button",
             "interactive": True},
            {"id": "logo", "decorative": True},
        ]), [])

    def test_interactive_without_label(self):
        self.assertIn("MISSING_LABEL", codes_for_manifest(
            [{"interactive": True, "role": "button"}]))

    def test_empty_and_placeholder_and_long(self):
        codes = codes_for_manifest([
            {"label": "  "}, {"label": "TODO label"},
            {"label": "x" * 81}])
        self.assertIn("EMPTY_LABEL", codes)
        self.assertIn("PLACEHOLDER_LABEL", codes)
        self.assertIn("LABEL_TOO_LONG", codes)

    def test_duplicate_normalized(self):
        codes = codes_for_manifest(
            [{"label": "Save  now"}, {"label": "save now"}])
        self.assertEqual(codes, ["DUPLICATE_LABEL"])

    def test_redundant_role_word(self):
        self.assertIn("REDUNDANT_ROLE_WORD", codes_for_manifest(
            [{"label": "Save button"}]))

    def test_unknown_role_and_decorative_label(self):
        codes = codes_for_manifest(
            [{"label": "Logo", "role": "banner", "decorative": True}])
        self.assertIn("UNKNOWN_ROLE", codes)
        self.assertIn("DECORATIVE_WITH_LABEL", codes)

    def test_hint_duplicates_and_empty_hint(self):
        self.assertIn("HINT_DUPLICATES_LABEL", codes_for_manifest(
            [{"label": "حفظ", "hint": " حفظ "}]))
        self.assertIn("EMPTY_HINT", codes_for_manifest(
            [{"label": "حفظ", "hint": ""}]))

    def test_non_string_label_and_bad_records(self):
        codes = codes_for_manifest([{"label": 3}, "nope"])
        self.assertIn("NON_STRING_LABEL", codes)
        self.assertIn("INVALID_RECORD", codes)

    def test_object_manifest_and_invalid(self):
        issues, seen = [], {}
        guard.check_manifest({"elements": [{"label": "فتح"}]},
                             "m.json", issues, seen)
        self.assertEqual(issues, [])
        self.assertIn("INVALID_MANIFEST", codes_for_manifest({"x": 1}))


class DartTests(unittest.TestCase):
    def test_clean_dart(self):
        self.assertEqual(codes_for_dart(
            "Semantics(label: 'حفظ', child: x);\n"
            "IconButton(tooltip: 'رجوع', onPressed: f);\n"), [])

    def test_semantics_without_any_label(self):
        self.assertEqual(codes_for_dart("Semantics(child: x);"),
                         ["MISSING_SEMANTICS_LABEL"])

    def test_semantics_hint_only_and_excluded_pass(self):
        self.assertEqual(codes_for_dart(
            "Semantics(hint: 'يفتح القائمة', child: x);\n"
            "Semantics(excludeSemantics: true, child: y);"), [])

    def test_icon_button_missing_tooltip(self):
        self.assertEqual(codes_for_dart(
            "IconButton(icon: Icon(Icons.add), onPressed: f);"),
            ["MISSING_TOOLTIP"])

    def test_empty_and_duplicate_dart_labels(self):
        codes = codes_for_dart(
            "Semantics(label: '', child: a);\n"
            "Semantics(label: 'حفظ', child: b);\n"
            "IconButton(tooltip: 'حفظ', onPressed: f);")
        self.assertIn("EMPTY_LABEL", codes)
        self.assertIn("DUPLICATE_LABEL", codes)

    def test_non_literal_and_dynamic_labels(self):
        codes = codes_for_dart(
            "Semantics(label: someVar, child: a);\n"
            "Semantics(label: 'عدد $count', child: b);")
        self.assertIn("NON_LITERAL_LABEL", codes)
        self.assertIn("DYNAMIC_LABEL", codes)

    def test_nested_parens_and_quoted_paren(self):
        self.assertEqual(codes_for_dart(
            "Semantics(label: 'حفظ (الآن)', child: Row(children: [x]));"),
            [])


class CliTests(unittest.TestCase):
    def test_run_directory_and_invalid_json(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "ok.dart").write_text(
                "Semantics(label: 'حفظ', child: x);", encoding="utf-8")
            (root / "bad.json").write_text("{oops", encoding="utf-8")
            issues, error = guard.run([str(root)])
            self.assertIsNone(error)
            self.assertEqual([i.code for i in issues], ["INVALID_JSON"])

    def test_main_exit_codes(self):
        with tempfile.TemporaryDirectory() as tmp:
            good = Path(tmp) / "m.json"
            good.write_text(json.dumps([{"label": "حفظ"}]),
                            encoding="utf-8")
            bad = Path(tmp) / "b.json"
            bad.write_text(json.dumps([{"interactive": True}]),
                           encoding="utf-8")
            self.assertEqual(guard.main([str(good)]), 0)
            self.assertEqual(guard.main([str(bad)]), 1)
            self.assertEqual(guard.main([str(Path(tmp) / "x.txt")]), 2)


class R1TopLevelArgsTests(unittest.TestCase):
    """R1: nested arguments are never attributed to the parent widget."""

    def test_clean_nesting_no_false_duplicate(self):
        self.assertEqual(codes_for_dart(
            "Semantics(label: 'حفظ', child: "
            "Semantics(label: 'فتح', child: x));"), [])
        self.assertEqual(codes_for_dart(
            "Semantics(explicitChildNodes: true, child: "
            "Semantics(label: 'حفظ', child: x));"), [])

    def test_inner_label_not_stolen_by_outer(self):
        # Outer has no label of its own: exactly one missing-label issue,
        # and the inner label is registered once (no DUPLICATE_LABEL).
        self.assertEqual(codes_for_dart(
            "Semantics(child: Semantics(label: 'حفظ', child: x));"),
            ["MISSING_SEMANTICS_LABEL"])
        self.assertEqual(codes_for_dart(
            "Semantics(child: Foo(label: 'حفظ'));"),
            ["MISSING_SEMANTICS_LABEL"])

    def test_child_exclude_semantics_does_not_silence_parent(self):
        self.assertEqual(codes_for_dart(
            "Semantics(child: Semantics(excludeSemantics: true, "
            "child: x));"), ["MISSING_SEMANTICS_LABEL"])

    def test_nested_tooltip_not_stolen(self):
        self.assertEqual(codes_for_dart(
            "IconButton(icon: Foo(tooltip: 'حفظ'), onPressed: f);"),
            ["MISSING_TOOLTIP"])


class R2HintValueTests(unittest.TestCase):
    """R2: hint/value checked like label; explicitChildNodes must be true."""

    def test_empty_hint_and_value_are_issues(self):
        self.assertEqual(codes_for_dart(
            "Semantics(hint: '', child: x);"), ["EMPTY_LABEL"])
        self.assertEqual(codes_for_dart(
            "Semantics(value: '  ', child: x);"), ["EMPTY_LABEL"])

    def test_non_literal_hint_and_value(self):
        self.assertEqual(codes_for_dart(
            "Semantics(hint: someVar, child: x);"),
            ["NON_LITERAL_LABEL"])
        self.assertEqual(codes_for_dart(
            "Semantics(label: 'حفظ', value: someVar, child: x);"),
            ["NON_LITERAL_LABEL"])

    def test_valid_hint_or_value_alone_passes(self):
        self.assertEqual(codes_for_dart(
            "Semantics(hint: 'يفتح القائمة', child: x);\n"
            "Semantics(value: '٥٠٪', child: y);"), [])

    def test_explicit_child_nodes_must_be_true(self):
        self.assertEqual(codes_for_dart(
            "Semantics(explicitChildNodes: false, child: x);"),
            ["MISSING_SEMANTICS_LABEL"])
        self.assertEqual(codes_for_dart(
            "Semantics(explicitChildNodes: someFlag, child: x);"),
            ["MISSING_SEMANTICS_LABEL"])
        self.assertEqual(codes_for_dart(
            "Semantics(explicitChildNodes: true, child: x);"), [])


class R3NamedConstructorTests(unittest.TestCase):
    """R3: IconButton.* and FloatingActionButton.extended are checked."""

    def test_icon_button_named_constructors_need_tooltip(self):
        for ctor in ("filled", "filledTonal", "outlined"):
            self.assertEqual(codes_for_dart(
                f"IconButton.{ctor}(icon: i, onPressed: f);"),
                ["MISSING_TOOLTIP"], ctor)
        self.assertEqual(codes_for_dart(
            "IconButton.filled(tooltip: 'حفظ', icon: i, onPressed: f);"),
            [])

    def test_fab_extended_needs_label_or_tooltip(self):
        self.assertEqual(codes_for_dart(
            "FloatingActionButton.extended(icon: i, onPressed: f);"),
            ["MISSING_TOOLTIP"])
        self.assertEqual(codes_for_dart(
            "FloatingActionButton.extended(label: Text('حفظ'), "
            "icon: i, onPressed: f);"), [])
        self.assertEqual(codes_for_dart(
            "FloatingActionButton.extended(tooltip: 'حفظ', "
            "icon: i, onPressed: f);"), [])

    def test_fab_other_named_constructors_need_tooltip(self):
        self.assertEqual(codes_for_dart(
            "FloatingActionButton.small(child: i, onPressed: f);"),
            ["MISSING_TOOLTIP"])


class R4CommentTests(unittest.TestCase):
    """R4: comments are stripped (respecting strings) before scanning."""

    def test_commented_out_widget_is_not_flagged(self):
        self.assertEqual(codes_for_dart(
            "// Semantics(child: x);\n"
            "/* IconButton(icon: i, onPressed: f); */\n"
            "Semantics(label: 'حفظ', child: x);"), [])

    def test_label_inside_comment_does_not_count(self):
        self.assertEqual(codes_for_dart(
            "Semantics(/* label: 'حفظ' */ child: x);"),
            ["MISSING_SEMANTICS_LABEL"])
        self.assertEqual(codes_for_dart(
            "Semantics(\n  // label: 'حفظ'\n  child: x);"),
            ["MISSING_SEMANTICS_LABEL"])

    def test_comment_markers_inside_strings_are_kept(self):
        self.assertEqual(codes_for_dart(
            "Semantics(label: 'افتح // القائمة', child: x);\n"
            "Semantics(label: 'أغلق /* الآن */', child: y);"), [])

    def test_nested_block_comment_and_widget_in_string(self):
        self.assertEqual(codes_for_dart(
            "/* outer /* Semantics(child: x) */ still comment */\n"
            "var s = 'Semantics(child: x)';\n"
            "Semantics(label: 'حفظ', child: x);"), [])


class R5PathHandlingTests(unittest.TestCase):
    """R5: empty directory, de-duplication, extension case, config JSON."""

    def test_empty_directory_is_error_exit_2(self):
        with tempfile.TemporaryDirectory() as tmp:
            issues, error = guard.run([tmp])
            self.assertIsNone(issues)
            self.assertIsNotNone(error)
            self.assertEqual(guard.main([tmp]), 2)

    def test_directory_without_scannable_files_is_error(self):
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / "notes.txt").write_text("hi", encoding="utf-8")
            self.assertEqual(guard.main([tmp]), 2)

    def test_repeated_path_scanned_once(self):
        with tempfile.TemporaryDirectory() as tmp:
            f = Path(tmp) / "a.dart"
            f.write_text("Semantics(label: 'حفظ', child: x);",
                         encoding="utf-8")
            issues, error = guard.run([str(f), str(f)])
            self.assertIsNone(error)
            self.assertEqual(issues, [])
            # Same file via its directory and explicitly: still once.
            issues, error = guard.run([tmp, str(f)])
            self.assertIsNone(error)
            self.assertEqual(issues, [])

    def test_extension_case_insensitive(self):
        with tempfile.TemporaryDirectory() as tmp:
            f = Path(tmp) / "A.DART"
            f.write_text("Semantics(child: x);", encoding="utf-8")
            issues, error = guard.run([str(f)])
            self.assertIsNone(error)
            self.assertEqual([i.code for i in issues],
                             ["MISSING_SEMANTICS_LABEL"])
            issues, error = guard.run([tmp])  # found in directory scan too
            self.assertIsNone(error)
            self.assertEqual([i.code for i in issues],
                             ["MISSING_SEMANTICS_LABEL"])

    def test_non_manifest_json_in_directory_is_skipped(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "config.json").write_text(
                json.dumps({"name": "majlis", "version": 1}),
                encoding="utf-8")
            (root / "ok.dart").write_text(
                "Semantics(label: 'حفظ', child: x);", encoding="utf-8")
            issues, error = guard.run([tmp])
            self.assertIsNone(error)
            self.assertEqual(issues, [])
            # The same file passed explicitly is strict.
            issues, error = guard.run([str(root / "config.json")])
            self.assertIsNone(error)
            self.assertEqual([i.code for i in issues],
                             ["INVALID_MANIFEST"])

    def test_directory_with_only_non_manifest_json_is_error(self):
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / "config.json").write_text(
                json.dumps({"name": "majlis"}), encoding="utf-8")
            self.assertEqual(guard.main([tmp]), 2)

    def test_manifest_json_in_directory_still_checked(self):
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / "labels.json").write_text(
                json.dumps({"elements": [{"interactive": True}]}),
                encoding="utf-8")
            issues, error = guard.run([tmp])
            self.assertIsNone(error)
            self.assertEqual([i.code for i in issues], ["MISSING_LABEL"])


if __name__ == "__main__":
    unittest.main()
