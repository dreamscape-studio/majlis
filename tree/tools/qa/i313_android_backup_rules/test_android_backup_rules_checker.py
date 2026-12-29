#!/usr/bin/env python3
"""Tests for I-313 android_backup_rules_checker (stdlib unittest)."""
import unittest

from android_backup_rules_checker import validate

NS = 'xmlns:android="http://schemas.android.com/apk/res/android"'


def manifest(attrs):
    return f'<manifest {NS}><application {attrs}/></manifest>'


def just(scope, domain, path, reason="recorded product decision 2026-12-28"):
    return {"justifications": [{"scope": scope, "domain": domain,
                                "path": path, "reason": reason}]}


NARROW = ('<data-extraction-rules><cloud-backup>'
          '<include domain="file" path="prefs/ui.json"/>'
          '<exclude domain="sharedpref" path="secrets.xml"/>'
          '</cloud-backup><device-transfer>'
          '<include domain="file" path="prefs/ui.json"/>'
          '</device-transfer></data-extraction-rules>')
FULL_NARROW = ('<full-backup-content>'
               '<include domain="file" path="prefs/ui.json"/>'
               '</full-backup-content>')


class ManifestTests(unittest.TestCase):
    def test_backup_off_no_rules_ok(self):
        self.assertEqual(validate(manifest('android:allowBackup="false"')), [])

    def test_missing_allow_backup_fails(self):
        self.assertTrue(validate(manifest('android:label="x"')))

    def test_allow_true_no_rules_needs_justification(self):
        self.assertTrue(validate(manifest('android:allowBackup="true"')))
        cfg = just("manifest", "*", "allowBackup")
        self.assertEqual(
            validate(manifest('android:allowBackup="true"'), {}, cfg), [])

    def test_allow_value_must_be_literal_bool(self):
        self.assertTrue(validate(manifest('android:allowBackup="yes"')))

    def test_unnamespaced_attr_fails(self):
        self.assertTrue(validate(manifest('allowBackup="false"')))

    def test_rules_ref_must_be_xml_ref(self):
        m = manifest('android:allowBackup="true" '
                     'android:dataExtractionRules="@raw/rules"')
        self.assertTrue(validate(m, {"r": NARROW}))

    def test_referenced_rules_must_be_supplied(self):
        m = manifest('android:allowBackup="true" '
                     'android:dataExtractionRules="@xml/rules"')
        self.assertTrue(validate(m, {}))

    def test_dead_rules_with_backup_off_fail(self):
        m = manifest('android:allowBackup="false" '
                     'android:fullBackupContent="@xml/rules"')
        self.assertTrue(validate(m, {"r": FULL_NARROW}))

    def test_narrow_rules_ok(self):
        m = manifest('android:allowBackup="true" '
                     'android:dataExtractionRules="@xml/rules" '
                     'android:fullBackupContent="@xml/old"')
        self.assertEqual(validate(m, {"a": NARROW, "b": FULL_NARROW}), [])


class RulesTests(unittest.TestCase):
    M = manifest('android:allowBackup="true" '
                 'android:dataExtractionRules="@xml/rules"')

    def check(self, rules, config=None):
        return validate(self.M, {"rules.xml": rules}, config)

    def test_unknown_element_fails(self):
        r = ('<data-extraction-rules><cloud-backup>'
             '<allow domain="file" path="x"/></cloud-backup>'
             '</data-extraction-rules>')
        self.assertTrue(self.check(r))

    def test_unknown_domain_fails(self):
        r = ('<data-extraction-rules><cloud-backup>'
             '<include domain="keystore" path="x"/></cloud-backup>'
             '</data-extraction-rules>')
        self.assertTrue(self.check(r))

    def test_unknown_attribute_fails(self):
        r = ('<data-extraction-rules><cloud-backup>'
             '<include domain="file" path="x" recursive="true"/>'
             '</cloud-backup></data-extraction-rules>')
        self.assertTrue(self.check(r))

    def test_unknown_root_fails(self):
        self.assertTrue(self.check('<backup><include domain="file" '
                                   'path="x"/></backup>'))

    def test_broad_include_needs_justification(self):
        r = ('<data-extraction-rules><cloud-backup>'
             '<include domain="file" path="."/></cloud-backup>'
             '</data-extraction-rules>')
        self.assertTrue(self.check(r))
        cfg = just("cloud-backup", "file", ".")
        self.assertEqual(self.check(r, cfg), [])

    def test_broad_wildcard_and_root_path_fail(self):
        for p in ("*", "/", "./"):
            r = ('<data-extraction-rules><device-transfer>'
                 f'<include domain="root" path="{p}"/>'
                 '</device-transfer></data-extraction-rules>')
            self.assertTrue(self.check(r), p)

    def test_sensitive_include_needs_justification(self):
        r = ('<data-extraction-rules><cloud-backup>'
             '<include domain="database" path="app.db"/>'
             '</cloud-backup></data-extraction-rules>')
        self.assertTrue(self.check(r))
        cfg = just("cloud-backup", "database", "app.db")
        self.assertEqual(self.check(r, cfg), [])

    def test_broad_exclude_is_safe(self):
        r = ('<data-extraction-rules><cloud-backup>'
             '<exclude domain="file" path="."/></cloud-backup>'
             '</data-extraction-rules>')
        self.assertEqual(self.check(r), [])

    def test_empty_section_needs_justification(self):
        r = '<data-extraction-rules><cloud-backup/></data-extraction-rules>'
        self.assertTrue(self.check(r))
        cfg = just("cloud-backup", "*", ".")
        self.assertEqual(self.check(r, cfg), [])

    def test_duplicate_and_conflict_fail(self):
        dup = ('<full-backup-content>'
               '<include domain="file" path="a"/>'
               '<include domain="file" path="a"/></full-backup-content>')
        self.assertTrue(self.check(dup))
        conflict = ('<full-backup-content>'
                    '<include domain="file" path="a"/>'
                    '<exclude domain="file" path="a"/>'
                    '</full-backup-content>')
        self.assertTrue(self.check(conflict))

    def test_traversal_and_backslash_fail(self):
        for p in ("../secret", "a\\b", "a/../b"):
            r = (f'<full-backup-content><include domain="file" '
                 f'path="{p}"/></full-backup-content>')
            self.assertTrue(self.check(r), p)

    def test_require_flags_known_only(self):
        ok = ('<data-extraction-rules><cloud-backup '
              'disableIfNoEncryptionCapabilities="true">'
              '<include domain="file" path="a" '
              'requireFlags="clientSideEncryption"/></cloud-backup>'
              '</data-extraction-rules>')
        self.assertEqual(self.check(ok), [])
        bad = ok.replace("clientSideEncryption", "anyEncryption")
        self.assertTrue(self.check(bad))

    def test_doctype_and_malformed_fail(self):
        self.assertTrue(self.check('<!DOCTYPE x><full-backup-content/>'))
        self.assertTrue(self.check('<full-backup-content><include'))

    def test_justification_must_be_recorded_and_fresh(self):
        r = ('<data-extraction-rules><cloud-backup>'
             '<include domain="external" path="exports/"/>'
             '</cloud-backup></data-extraction-rules>')
        self.assertTrue(self.check(r, just("cloud-backup", "external",
                                           "exports", reason="ok")))
        stale = just("cloud-backup", "file", "nowhere")
        self.assertTrue(self.check(NARROW, stale))

    def test_unknown_config_key_fails(self):
        self.assertTrue(self.check(NARROW, {"allow_all": True}))


if __name__ == "__main__":
    unittest.main()
