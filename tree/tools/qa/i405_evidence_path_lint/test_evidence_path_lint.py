#!/usr/bin/env python3
"""Tests for evidence_path_lint. Run: python3 -m unittest -v"""

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import evidence_path_lint as lint  # noqa: E402


def run_cli(*args, cwd=None):
    proc = subprocess.run(
        [sys.executable, str(HERE / "evidence_path_lint.py"), *args],
        capture_output=True, text=True, cwd=cwd)
    return proc.returncode, json.loads(proc.stdout)


class ExtractPathsTests(unittest.TestCase):
    def test_extracts_backticked_paths_in_order(self):
        text = "see `a/b.py` and `README.md` then `a/b.py` again"
        self.assertEqual(lint.extract_paths(text), ["a/b.py", "README.md"])

    def test_ignores_urls_globs_placeholders_and_prose(self):
        text = ("`https://example.com/x.py` `tools/*` `<path>/x.py` "
                "`just a phrase` `NOT TESTED`")
        self.assertEqual(lint.extract_paths(text), [])

    def test_strips_dot_slash_and_trailing_punctuation(self):
        self.assertEqual(lint.extract_paths("`./a/b.txt`."), ["a/b.txt"])


class CheckPathsTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def test_existing_nonempty_file_passes(self):
        (self.root / "e.txt").write_text("evidence", encoding="utf-8")
        checked, violations = lint.check_paths(["e.txt"], self.root)
        self.assertEqual((checked, violations), (1, []))

    def test_missing_file_is_violation(self):
        _, violations = lint.check_paths(["gone.txt"], self.root)
        self.assertEqual(violations[0]["code"], "MISSING_EVIDENCE_PATH")

    def test_empty_file_is_violation(self):
        (self.root / "e.txt").write_bytes(b"")
        _, violations = lint.check_paths(["e.txt"], self.root)
        self.assertEqual(violations[0]["code"], "EMPTY_EVIDENCE_PATH")

    def test_non_utf8_text_evidence_is_violation(self):
        (self.root / "e.md").write_bytes(b"\xff\xfe\x00bad")
        _, violations = lint.check_paths(["e.md"], self.root)
        self.assertEqual(violations[0]["code"], "EVIDENCE_NOT_UTF8")

    def test_binary_evidence_need_not_be_utf8(self):
        (self.root / "e.zip").write_bytes(b"PK\x03\x04\xff\xfe")
        _, violations = lint.check_paths(["e.zip"], self.root)
        self.assertEqual(violations, [])

    def test_empty_directory_is_violation_nonempty_passes(self):
        (self.root / "empty").mkdir()
        (self.root / "full").mkdir()
        (self.root / "full" / "x.txt").write_text("x", encoding="utf-8")
        _, violations = lint.check_paths(["empty", "full"], self.root)
        self.assertEqual([v["path"] for v in violations], ["empty"])


class CliTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        (self.root / "evidence.txt").write_text("ok", encoding="utf-8")

    def tearDown(self):
        self.tmp.cleanup()

    def write_report(self, text, name="report.md"):
        path = self.root / name
        path.write_text(text, encoding="utf-8")
        return path

    def test_clean_report_exit_0(self):
        report = self.write_report("evidence: `evidence.txt`")
        code, out = run_cli(str(report), "--root", str(self.root))
        self.assertEqual(code, 0)
        self.assertTrue(out["ok"])
        self.assertEqual(out["checked"], 1)

    def test_planted_missing_exit_1(self):
        report = self.write_report("evidence: `missing.txt`")
        code, out = run_cli(str(report), "--root", str(self.root))
        self.assertEqual(code, 1)
        self.assertEqual(out["violations"][0]["code"],
                         "MISSING_EVIDENCE_PATH")

    def test_no_paths_named_exit_1(self):
        report = self.write_report("no evidence named here")
        code, out = run_cli(str(report), "--root", str(self.root))
        self.assertEqual((code, out["code"]), (1, "NO_EVIDENCE_PATHS"))

    def test_missing_report_exit_2(self):
        code, out = run_cli(str(self.root / "nope.md"))
        self.assertEqual((code, out["code"]), (2, "FILE_NOT_FOUND"))

    def test_empty_report_exit_2(self):
        report = self.root / "empty.md"
        report.write_bytes(b"")
        code, out = run_cli(str(report))
        self.assertEqual((code, out["code"]), (2, "EMPTY_FILE"))

    def test_non_utf8_report_exit_2(self):
        report = self.root / "bad.md"
        report.write_bytes(b"\xff\xfe`evidence.txt`")
        code, out = run_cli(str(report))
        self.assertEqual((code, out["code"]), (2, "NOT_UTF8"))

    def test_directory_report_exit_2(self):
        code, out = run_cli(str(self.root))
        self.assertEqual((code, out["code"]), (2, "IS_DIRECTORY"))

    def test_report_text_not_echoed(self):
        secret = "UNIQUE-REPORT-TEXT-12345"
        report = self.write_report(secret + " `missing.txt`")
        proc = subprocess.run(
            [sys.executable, str(HERE / "evidence_path_lint.py"),
             str(report), "--root", str(self.root)],
            capture_output=True, text=True)
        self.assertNotIn(secret, proc.stdout)

    def test_read_only(self):
        report = self.write_report("evidence: `evidence.txt`")
        before = (report.read_bytes(), report.stat().st_mtime_ns)
        run_cli(str(report), "--root", str(self.root))
        after = (report.read_bytes(), report.stat().st_mtime_ns)
        self.assertEqual(before, after)

    def test_sample_clean_and_planted(self):
        code, out = run_cli("samples/clean.txt", cwd=HERE)
        self.assertEqual((code, out["ok"]), (0, True))
        code, out = run_cli("samples/planted.txt", cwd=HERE)
        self.assertEqual(code, 1)
        self.assertEqual(out["violations"][0]["code"],
                         "MISSING_EVIDENCE_PATH")


if __name__ == "__main__":
    unittest.main()
