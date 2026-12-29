#!/usr/bin/env python3
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from placeholder_parity import check, placeholders

REF = {"greeting": "Hello {name}", "inbox": "{count} messages for {name}",
       "nested": {"bye": "Bye {name}"}, "plain": "No placeholders"}


class ParityTests(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.dir.cleanup)
        self.ref = self.write("en.json", REF)

    def write(self, name, data):
        p = Path(self.dir.name) / name
        p.write_text(data if isinstance(data, str)
                     else json.dumps(data, ensure_ascii=False), encoding="utf-8")
        return str(p)

    def kinds(self, report):
        return [(i["path"], i["kind"]) for i in report.get("issues", [])]

    def test_clean_locale_passes(self):
        ar = self.write("ar.json", {"greeting": "مرحبًا {name}",
            "inbox": "{count} رسالة لـ{name}", "nested": {"bye": "وداعًا {name}"},
            "plain": "بلا عناصر"})
        report, code = check(self.ref, [ar])
        self.assertEqual((code, report["ok"], report["issue_count"]), (0, True, 0))

    def test_missing_placeholder(self):
        ar = self.write("ar.json", {**REF, "greeting": "مرحبًا"})
        report, code = check(self.ref, [ar])
        self.assertEqual(code, 1)
        self.assertIn(("greeting", "missing_placeholder"), self.kinds(report))

    def test_extra_placeholder(self):
        ar = self.write("ar.json", {**REF, "plain": "مرحبًا {name}"})
        report, code = check(self.ref, [ar])
        self.assertEqual(code, 1)
        self.assertIn(("plain", "extra_placeholder"), self.kinds(report))

    def test_missing_and_extra_key(self):
        data = {k: v for k, v in REF.items() if k != "plain"}
        data["surprise"] = "x"
        report, code = check(self.ref, [self.write("ar.json", data)])
        self.assertEqual(code, 1)
        self.assertIn(("plain", "missing_key"), self.kinds(report))
        self.assertIn(("surprise", "extra_key"), self.kinds(report))

    def test_nested_missing_placeholder_path(self):
        ar = self.write("ar.json", {**REF, "nested": {"bye": "وداعًا"}})
        report, code = check(self.ref, [ar])
        self.assertEqual(code, 1)
        self.assertIn(("nested.bye", "missing_placeholder"), self.kinds(report))

    def test_duplicate_key_in_target_rejected(self):
        ar = self.write("ar.json", '{"greeting": "a {name}", "greeting": "b"}')
        report, code = check(self.ref, [ar])
        self.assertEqual((code, report["error"]["kind"]), (2, "duplicate_key"))

    def test_duplicate_key_in_reference_rejected(self):
        ref = self.write("ref.json", '{"a": "{x}", "a": "{y}"}')
        report, code = check(ref, [self.ref])
        self.assertEqual((code, report["error"]["kind"]), (2, "duplicate_key"))

    def test_broken_json_rejected(self):
        ar = self.write("ar.json", '{"greeting": ')
        report, code = check(self.ref, [ar])
        self.assertEqual((code, report["error"]["kind"]), (2, "invalid_json"))

    def test_missing_file_rejected(self):
        report, code = check(self.ref, [str(Path(self.dir.name) / "nope.json")])
        self.assertEqual((code, report["error"]["kind"]), (2, "unreadable_file"))

    def test_top_level_array_rejected(self):
        report, code = check(self.ref, [self.write("ar.json", '["{name}"]')])
        self.assertEqual((code, report["error"]["kind"]), (2, "top_level_not_object"))

    def test_repeated_placeholder_count_matters(self):
        ref = self.write("ref.json", {"a": "{name} and {name}"})
        ar = self.write("ar.json", {"a": "{name}"})
        report, code = check(ref, [ar])
        self.assertEqual(code, 1)
        issue = report["issues"][0]
        self.assertEqual((issue["kind"], issue["reference_count"],
                          issue["target_count"]), ("missing_placeholder", 2, 1))

    def test_malformed_braces_reported(self):
        ar = self.write("ar.json", {**REF, "greeting": "مرحبًا {name"})
        report, code = check(self.ref, [ar])
        self.assertEqual(code, 1)
        self.assertIn(("greeting", "malformed_placeholder"), self.kinds(report))

    def test_escaped_braces_are_literals(self):
        names, malformed = placeholders("Use {{name}} literally, {real} here")
        self.assertEqual((dict(names), malformed), ({"real": 1}, 0))

    def test_type_mismatch_reported(self):
        ar = self.write("ar.json", {**REF, "greeting": 42})
        report, code = check(self.ref, [ar])
        self.assertEqual(code, 1)
        self.assertIn(("greeting", "type_mismatch"), self.kinds(report))

    def test_multiple_targets_one_bad_fails_closed(self):
        good = self.write("ar.json", REF)
        bad = self.write("fr.json", {**REF, "greeting": "Bonjour"})
        report, code = check(self.ref, [good, bad])
        self.assertEqual((code, report["files_checked"]), (1, 2))
        self.assertTrue(all(i["file"] == bad for i in report["issues"]))

    def test_cli_exit_codes(self):
        script = str(Path(__file__).resolve().parent / "placeholder_parity.py")
        good = self.write("ar.json", REF)
        bad = self.write("fr.json", {**REF, "greeting": "Bonjour"})
        broken = self.write("de.json", "{oops")
        for targets, expected in (([good], 0), ([bad], 1), ([broken], 2)):
            proc = subprocess.run([sys.executable, script, self.ref, *targets],
                                  capture_output=True, text=True)
            self.assertEqual(proc.returncode, expected, proc.stdout + proc.stderr)
            self.assertIn("ok", json.loads(proc.stdout))


if __name__ == "__main__":
    unittest.main()
