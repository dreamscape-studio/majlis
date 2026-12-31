#!/usr/bin/env python3
"""Unit tests for check_unused_keys.py (unused-key audit 2026-12-31)."""
import json
import tempfile
import unittest
from pathlib import Path

import check_unused_keys as gate


class CheckUnusedKeysTest(unittest.TestCase):
    def run_check(self, keys, dart_files):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        arb = root / "arb"
        lib = root / "lib"
        arb.mkdir()
        lib.mkdir()
        (arb / "app_en.arb").write_text(
            json.dumps({key: key for key in keys}), encoding="utf-8")
        for name, text in dart_files.items():
            path = lib / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text, encoding="utf-8")
        return gate.check(arb, lib)

    def test_all_used_via_local_and_direct_chain(self):
        keys, unused, missing = self.run_check(
            ["appName", "settings"],
            {"main.dart": "final l10n = AppLocalizations.of(context);\n"
                          "Text(l10n.settings);\n"
                          "Text(AppLocalizations.of(context).appName);\n"})
        self.assertEqual((len(keys), unused, missing), (2, [], {}))

    def test_unused_key_fails_by_name(self):
        _, unused, _ = self.run_check(
            ["appName", "signIn"],
            {"main.dart": "final l10n = AppLocalizations.of(context);\n"
                          "Text(l10n.appName);\n"})
        self.assertEqual(unused, ["signIn"])

    def test_referenced_but_missing_fails_by_name(self):
        _, unused, missing = self.run_check(
            ["appName"],
            {"main.dart": "final l10n = AppLocalizations.of(context);\n"
                          "Text(l10n.appName); Text(l10n.nope);\n"})
        self.assertEqual(unused, [])
        self.assertEqual(list(missing), ["nope"])

    def test_typed_parameter_receiver_counts(self):
        _, unused, missing = self.run_check(
            ["appName"],
            {"a.dart": "String label(AppLocalizations l10n) => l10n.appName;\n"})
        self.assertEqual((unused, missing), ([], {}))

    def test_lookalike_receiver_does_not_mask_dead_key(self):
        # KnowledgeStrings `strings.loading` must not count as usage of
        # the catalog `loading` key (the real 2026-12-31 false positive).
        _, unused, _ = self.run_check(
            ["loading"],
            {"router.dart": "Semantics(label: strings.loading);\n"})
        self.assertEqual(unused, ["loading"])

    def test_generated_files_are_not_usage(self):
        _, unused, _ = self.run_check(
            ["appName"],
            {"l10n/generated/app_localizations_en.dart":
             "String get appName => 'Majlis';\n"
             "final l10n = AppLocalizations.of(context);\n"
             "Text(l10n.appName);\n"})
        self.assertEqual(unused, ["appName"])

    def test_locale_name_is_allowed_non_key_member(self):
        _, unused, missing = self.run_check(
            ["appName"],
            {"a.dart": "final l10n = AppLocalizations.of(context);\n"
                       "Text(l10n.appName); print(l10n.localeName);\n"})
        self.assertEqual((unused, missing), ([], {}))


if __name__ == "__main__":
    unittest.main()
