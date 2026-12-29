#!/usr/bin/env python3
"""Tests for check_coverage.py. Run: python3 -m unittest test_check_coverage -v"""
import json
import tempfile
import unittest
from pathlib import Path

from check_coverage import CLDR_CATEGORIES, COMPLETE, SUPPORTED, check

EN = {"appName": "Majlis", "welcomeUser": "Welcome, {name}",
      "taskCount": "{count, plural, =0{No tasks} =1{1 task} one{1 task} other{{count} tasks}}",
      "@welcomeUser": {"description": "greeting",
                       "placeholders": {"name": {"type": "String"}}},
      "@taskCount": {"description": "tasks",
                     "placeholders": {"count": {"type": "int"}}}}
AR = {"appName": "مجلس", "welcomeUser": "أهلًا، {name}",
      "taskCount": "{count, plural, =0{لا مهام} =1{مهمة واحدة} =2{مهمتان} zero{لا مهام} one{مهمة واحدة} two{مهمتان} few{{count} مهام} many{{count} مهمة} other{{count} مهمة}}",
      "@welcomeUser": {"description": "greeting",
                       "placeholders": {"name": {"type": "String"}}},
      "@taskCount": {"description": "tasks",
                     "placeholders": {"count": {"type": "int"}}}}


def write_catalogs(root, overrides=None):
    overrides = overrides or {}
    for code in SUPPORTED:
        data = {"@@locale": code}
        if code not in COMPLETE:
            data["@@x-fallback"] = "en"
        if code != "ar":
            data.update(EN)
            # Slice 6: each locale's fixture plural carries exactly its
            # CLDR cardinal categories (plus required =0/=1).
            cats = " ".join(
                f"{c}{{{'{count} tasks'}}}" if c != "one" else "one{1 task}"
                for c in sorted(CLDR_CATEGORIES[code] - {"other"}))
            data["taskCount"] = ("{count, plural, =0{No tasks} =1{1 task} "
                                 + (cats + " " if cats else "")
                                 + "other{{count} tasks}}")
        elif code == "ar":
            data.update(AR)
        data.update(overrides.get(code, {}))
        (root / f"app_{code}.arb").write_text(
            json.dumps(data, ensure_ascii=False), encoding="utf-8")


class CoverageTest(unittest.TestCase):
    def run_check(self, overrides=None, drop=None, raw=None):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write_catalogs(root, overrides)
            if drop:
                (root / f"app_{drop}.arb").unlink()
            if raw:
                name, text = raw
                (root / name).write_text(text, encoding="utf-8")
            return check(root)

    def test_all_locales_complete_pass(self):
        errors, rows = self.run_check()
        self.assertEqual(errors, [])
        self.assertEqual(len(rows), 14)
        self.assertIn(("fr", 3, 3, 100.0, "complete"), rows)
        self.assertIn(("it", 3, 3, 100.0, "complete"), rows)
        self.assertIn(("ur", 3, 3, 100.0, "complete"), rows)
        self.assertIn(("ja", 3, 3, 100.0, "complete"), rows)
        self.assertTrue(all(row[4] == "complete" for row in rows))

    def test_missing_arabic_key_fails(self):
        errors, _ = self.run_check(raw=("app_ar.arb", '{"@@locale":"ar","appName":"مجلس"}'))
        self.assertTrue(any("ar: missing key 'welcomeUser'" in e for e in errors))

    def test_placeholder_mismatch_fails(self):
        errors, _ = self.run_check(
            raw=("app_ar.arb",
                 '{"@@locale":"ar","appName":"مجلس","welcomeUser":"أهلًا"}'))
        self.assertTrue(any("placeholders" in e for e in errors))

    def test_unknown_key_in_complete_locale_fails(self):
        errors, _ = self.run_check(overrides={"ur": {"nope": "x"}})
        self.assertTrue(any("unknown key" in e for e in errors))

    def test_missing_catalog_fails(self):
        errors, _ = self.run_check(drop="ja")
        self.assertTrue(any("missing catalog: app_ja.arb" in e for e in errors))

    def test_empty_complete_value_fails_and_not_counted(self):
        errors, rows = self.run_check(overrides={"ur": {"appName": "  "}})
        self.assertTrue(any("empty value" in e for e in errors))
        self.assertIn(("it", 3, 3, 100.0, "complete"), rows)
        self.assertIn(("ur", 2, 3, 200.0/3, "complete"), rows)

    def test_locale_tag_mismatch_fails(self):
        errors, _ = self.run_check(
            raw=("app_ur.arb", '{"@@locale":"de"}'))
        self.assertTrue(any("@@locale" in e and "does not match" in e
                            for e in errors))

    def test_complete_fallback_tag_must_be_en_if_present(self):
        # Slice 4: ur is complete, so no @@x-fallback is required, but a
        # declared fallback other than en is still an error.
        errors, _ = self.run_check(
            overrides={"ur": {"@@x-fallback": "ar"}})
        self.assertTrue(any("@@x-fallback" in e for e in errors))

    def test_plural_placeholder_arg_checked(self):
        errors, _ = self.run_check(
            overrides={"ur": {"taskCount":
                              "{n, plural, other{{n} taches}}"}})
        self.assertTrue(any("placeholders" in e for e in errors))

    def test_missing_french_key_fails(self):
        # I-03 slice 2: fr is complete, so a missing key is an error,
        # not scaffold fallback.
        errors, _ = self.run_check(
            raw=("app_fr.arb", '{"@@locale":"fr","appName":"Majlis"}'))
        self.assertTrue(any("fr: missing key 'welcomeUser'" in e
                            for e in errors))

    def test_missing_italian_key_fails(self):
        # I-03 slice 3: it is complete, so a missing key is an error,
        # not scaffold fallback.
        errors, _ = self.run_check(
            raw=("app_it.arb", '{"@@locale":"it","appName":"Majlis"}'))
        self.assertTrue(any("it: missing key 'welcomeUser'" in e
                            for e in errors))

    def test_missing_urdu_key_fails(self):
        # I-03 slice 4: ur is complete, so a missing key is an error,
        # not scaffold fallback.
        errors, _ = self.run_check(
            raw=("app_ur.arb", '{"@@locale":"ur","appName":"Majlis"}'))
        self.assertTrue(any("ur: missing key 'welcomeUser'" in e
                            for e in errors))

    def test_duplicate_key_fails(self):
        errors, _ = self.run_check(
            raw=("app_en.arb",
                 '{"@@locale":"en","appName":"A","appName":"B",'
                 '"welcomeUser":"Welcome, {name}"}'))
        self.assertTrue(any("duplicate key" in e for e in errors))

    # --- I-03 slice 5: placeholder metadata + ICU plural consistency ---
    def test_plural_missing_zero_branch_fails(self):
        errors, _ = self.run_check(overrides={"de": {"taskCount":
            "{count, plural, =1{1 Aufgabe} other{{count} Aufgaben}}"}})
        self.assertTrue(any("missing required '=0'" in e for e in errors))

    def test_plural_missing_one_branch_fails(self):
        errors, _ = self.run_check(overrides={"de": {"taskCount":
            "{count, plural, =0{Keine} other{{count} Aufgaben}}"}})
        self.assertTrue(any("missing required '=1'" in e for e in errors))

    def test_plural_missing_other_branch_fails(self):
        errors, _ = self.run_check(overrides={"de": {"taskCount":
            "{count, plural, =0{Keine} =1{1 Aufgabe}}"}})
        self.assertTrue(any("missing required 'other'" in e for e in errors))

    def test_plural_duplicate_selector_fails(self):
        errors, _ = self.run_check(overrides={"de": {"taskCount":
            "{count, plural, =0{Keine} =0{Keine} =1{1} "
            "other{{count} Aufgaben}}"}})
        self.assertTrue(any("duplicate plural selector" in e
                            for e in errors))

    def test_plural_unknown_selector_fails(self):
        errors, _ = self.run_check(overrides={"de": {"taskCount":
            "{count, plural, =0{Keine} =1{1} some{{count}} "
            "other{{count} Aufgaben}}"}})
        self.assertTrue(any("unknown plural selector" in e
                            for e in errors))

    def test_plural_other_must_use_count(self):
        errors, _ = self.run_check(overrides={"de": {"taskCount":
            "{count, plural, =0{Keine} =1{1 Aufgabe} other{Aufgaben}}"}})
        self.assertTrue(any("'other' branch" in e for e in errors))

    def test_plural_empty_branch_fails(self):
        errors, _ = self.run_check(overrides={"de": {"taskCount":
            "{count, plural, =0{} =1{1 Aufgabe} other{{count} Aufgaben}}"}})
        self.assertTrue(any("empty plural branch" in e for e in errors))

    def test_plain_value_for_plural_key_fails(self):
        errors, _ = self.run_check(overrides={"de": {"taskCount":
            "{count} Aufgaben"}})
        self.assertTrue(any("not an ICU plural" in e for e in errors))

    def test_plural_introduced_where_en_plain_fails(self):
        errors, _ = self.run_check(overrides={"de": {"welcomeUser":
            "{name, plural, other{Hallo {name}}}"}})
        self.assertTrue(any("introduces a plural/select" in e
                            for e in errors))

    def test_extra_cldr_categories_allowed(self):
        # ar fixture carries all six CLDR categories plus =2 and passes.
        errors, _ = self.run_check()
        self.assertEqual([e for e in errors if "plural" in e], [])

    def test_placeholder_metadata_missing_fails(self):
        errors, _ = self.run_check(overrides={"de": {"@taskCount": {}}})
        self.assertTrue(any("placeholder metadata" in e for e in errors))

    def test_placeholder_metadata_type_mismatch_fails(self):
        errors, _ = self.run_check(overrides={"de": {"@taskCount":
            {"description": "tasks",
             "placeholders": {"count": {"type": "String"}}}}})
        self.assertTrue(any("placeholder metadata" in e for e in errors))

    def test_placeholder_metadata_extra_name_fails(self):
        errors, _ = self.run_check(overrides={"de": {"@welcomeUser":
            {"description": "greeting",
             "placeholders": {"name": {"type": "String"},
                              "extra": {"type": "String"}}}}})
        self.assertTrue(any("placeholder metadata" in e for e in errors))

    def test_placeholder_metadata_where_en_has_none_fails(self):
        errors, _ = self.run_check(overrides={"de": {"@appName":
            {"description": "app",
             "placeholders": {"name": {"type": "String"}}}}})
        self.assertTrue(any("declared but en has no placeholders" in e
                            for e in errors))

    def test_unbalanced_braces_fail(self):
        errors, _ = self.run_check(overrides={"de": {"welcomeUser":
            "Hallo, {name"}})
        self.assertTrue(any("unbalanced braces" in e for e in errors))

    # --- I-03 slice 6: CLDR cardinal category completeness ---
    def test_missing_cldr_many_fr_fails(self):
        errors, _ = self.run_check(overrides={"fr": {"taskCount":
            "{count, plural, =0{Aucune} =1{1} one{1} "
            "other{{count} tâches}}"}})
        self.assertTrue(any("missing CLDR category 'many'" in e
                            for e in errors))

    def test_missing_cldr_one_ru_fails(self):
        errors, _ = self.run_check(overrides={"ru": {"taskCount":
            "{count, plural, =0{Нет} =1{1} few{{count}} many{{count}} "
            "other{{count}}}"}})
        self.assertTrue(any("missing CLDR category 'one'" in e
                            for e in errors))

    def test_missing_cldr_two_ar_fails(self):
        errors, _ = self.run_check(overrides={"ar": {"taskCount":
            "{count, plural, =0{لا} =1{واحدة} =2{اثنتان} zero{لا} "
            "one{واحدة} few{{count}} many{{count}} other{{count}}}"}})
        self.assertTrue(any("missing CLDR category 'two'" in e
                            for e in errors))

    def test_invalid_cldr_category_ja_fails(self):
        errors, _ = self.run_check(overrides={"ja": {"taskCount":
            "{count, plural, =0{なし} =1{1} one{1} other{{count}}}"}})
        self.assertTrue(any("not a CLDR cardinal category" in e
                            and "'one'" in e for e in errors))

    def test_invalid_cldr_category_en_few_fails(self):
        errors, _ = self.run_check(overrides={"en": {"taskCount":
            "{count, plural, =0{No} =1{1} one{1} few{{count}} "
            "other{{count} tasks}}"}})
        self.assertTrue(any("not a CLDR cardinal category" in e
                            and "'few'" in e for e in errors))

    def test_explicit_n_does_not_substitute_named_category(self):
        # de =1 present but named one absent: still missing CLDR one.
        errors, _ = self.run_check(overrides={"de": {"taskCount":
            "{count, plural, =0{Keine} =1{1 Aufgabe} "
            "other{{count} Aufgaben}}"}})
        self.assertTrue(any("missing CLDR category 'one'" in e
                            for e in errors))

    def test_cldr_table_covers_all_supported(self):
        self.assertEqual(sorted(CLDR_CATEGORIES), sorted(SUPPORTED))
        self.assertTrue(all("other" in cats
                            for cats in CLDR_CATEGORIES.values()))


if __name__ == "__main__":
    unittest.main()
