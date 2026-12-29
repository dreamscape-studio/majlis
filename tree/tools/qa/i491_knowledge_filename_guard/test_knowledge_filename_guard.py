#!/usr/bin/env python3
"""Tests for I-491 knowledge_filename_guard (stdlib unittest)."""
import json
import os
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from knowledge_filename_guard import check_report  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
GUARD = os.path.join(HERE, "knowledge_filename_guard.py")

ABS = "KNOWLEDGE_FILENAME_ABSOLUTE_PATH"
DIS = "KNOWLEDGE_FILENAME_DISALLOWED_EXTENSION"
CON = "KNOWLEDGE_FILENAME_DUPLICATE_SIZE_CONFLICT"
MIS = "KNOWLEDGE_FILENAME_CLAIMS_MISSING"
PLA = "KNOWLEDGE_FILENAME_PLACEHOLDER"
TRA = "KNOWLEDGE_FILENAME_TRAVERSAL"


def run_cli(*paths):
    proc = subprocess.run([sys.executable, GUARD, *paths],
                          capture_output=True, text=True)
    return proc.returncode, json.loads(proc.stdout), proc.stderr


class CleanClaims(unittest.TestCase):
    def test_simple_delivery(self):
        self.assertEqual(check_report(
            "رفعت REPORT.md ‏2000 بايت وguard.py وMANIFEST.sha256 "
            "وحزمة BUNDLE.zip ‏12240 بايت."), [])

    def test_relative_path_and_arabic_name(self):
        self.assertEqual(check_report(
            "المسار tree/tools/qa/i491_knowledge_filename_guard/"
            "knowledge_filename_guard.py وROLE-11-رئيس-القسم.md"), [])

    def test_duplicate_same_size_and_one_sized(self):
        self.assertEqual(check_report(
            "README.md ‏2000 بايت ثم README.md ‏2,000 bytes وREADME.md"), [])

    def test_kb_rounding_tolerance(self):
        self.assertEqual(check_report(
            "BUNDLE.zip ‏12.24 KB أي BUNDLE.zip ‏12240 بايت"), [])

    def test_uppercase_extension(self):
        self.assertEqual(check_report("REPORT.MD وIMAGE.PNG"), [])

    def test_domain_url_email_version_ignored(self):
        self.assertEqual(check_report(
            "النطاق pachat.ai وhttps://pachat.ai/x وa@b.com "
            "وPython 3.11 مع REPORT.md"), [])

    def test_size_before_name(self):
        self.assertEqual(check_report(
            "‏2000 بايت REPORT.md و2000 بايت REPORT.md"), [])


class PlantedClaims(unittest.TestCase):
    def test_disallowed_extensions(self):
        for name in ("evil.exe", "script.sh", "page.html",
                     "report.md.exe", "archive.tar.gz", "data.db"):
            self.assertIn(DIS, check_report(f"ارفع {name}"), name)

    def test_absolute_paths(self):
        for claim in ("/etc/passwd.md", "~/secret.md",
                      r"C:\temp\evil.md", r"\\host\share\evil.md",
                      r"C:report.md", r"\report.md"):
            self.assertIn(ABS, check_report(f"انسخ {claim}"), claim)

    def test_traversal(self):
        for claim in ("../outside.md", r"..\outside.md",
                      "a/../../outside.md", "%2e%2e%2foutside.md",
                      "..%2foutside.md"):
            self.assertIn(TRA, check_report(f"اصعد {claim}"), claim)

    def test_duplicate_size_conflict_bytes(self):
        self.assertIn(CON, check_report(
            "README.md ‏2000 بايت ثم README.md ‏2500 بايت"))

    def test_duplicate_size_conflict_arabic_digits(self):
        self.assertIn(CON, check_report(
            "README.md ‏2000 بايت ثم README.md ‏٢٥٠٠ بايت"))

    def test_duplicate_size_conflict_case_insensitive(self):
        self.assertIn(CON, check_report(
            "README.md ‏2000 بايت ثم readme.md ‏2500 بايت"))

    def test_duplicate_size_conflict_json(self):
        self.assertIn(CON, check_report(
            '{"name": "README.md", "size": 2000} '
            '{"name": "README.md", "size": 2500}'))

    def test_duplicate_size_conflict_table_and_colon(self):
        self.assertIn(CON, check_report(
            "| README.md | 2000 |\nREADME.md: 2500\n"))

    def test_placeholder_and_wildcard(self):
        self.assertIn(PLA, check_report("ارفع I491__*.md"))
        self.assertIn(PLA, check_report("ارفع TODO.md"))

    def test_placeholder_wildcard_any_component(self):
        for claim in ("*/report.md", "TODO/report.md",
                      "dir?/report.md", "I491__*/report.md",
                      "a/TODO/report.md", "a/*/b/report.md"):
            self.assertIn(PLA, check_report(f"ارفع {claim}"), claim)

    def test_no_filename_claims(self):
        self.assertEqual(check_report("تسليم بلا أسماء ملفات."), [MIS])
        self.assertEqual(check_report(""), [MIS])

    def test_planted_fixture_all_codes(self):
        with open(os.path.join(HERE, "planted.txt"),
                  encoding="utf-8") as fh:
            self.assertEqual(check_report(fh.read()),
                             [ABS, DIS, CON, PLA, TRA])


class CliContract(unittest.TestCase):
    def test_clean_fixture_exit_0(self):
        code, out, _ = run_cli(os.path.join(HERE, "clean.txt"))
        self.assertEqual((code, out), (0, []))

    def test_planted_fixture_exit_1(self):
        code, out, _ = run_cli(os.path.join(HERE, "planted.txt"))
        self.assertEqual(code, 1)
        self.assertEqual(out, [ABS, DIS, CON, PLA, TRA])

    def test_no_filenames_fixture_exit_1(self):
        code, out, _ = run_cli(os.path.join(HERE, "no_filenames.txt"))
        self.assertEqual((code, out), (1, [MIS]))

    def test_absent_file_exit_2_no_traceback(self):
        code, out, err = run_cli(os.path.join(HERE, "absent.txt"))
        self.assertEqual((code, out), (2, ["INPUT_UNREADABLE"]))
        self.assertNotIn("Traceback", err)

    def test_corrupt_utf8_exit_2_no_traceback(self):
        with tempfile.NamedTemporaryFile("wb", suffix=".txt",
                                         delete=False) as fh:
            fh.write(b"REPORT.md \xff\xfe\x00bad")
            path = fh.name
        try:
            code, out, err = run_cli(path)
        finally:
            os.unlink(path)
        self.assertEqual((code, out), (2, ["INPUT_UNREADABLE"]))
        self.assertNotIn("Traceback", err)

    def test_no_input_exit_2(self):
        code, out, err = run_cli()
        self.assertEqual((code, out), (2, ["INPUT_UNREADABLE"]))
        self.assertNotIn("Traceback", err)

    def test_multiple_reports_aggregate_conflict(self):
        with tempfile.TemporaryDirectory() as tmp:
            a = os.path.join(tmp, "a.txt")
            b = os.path.join(tmp, "b.txt")
            with open(a, "w", encoding="utf-8") as fh:
                fh.write("README.md ‏2000 بايت")
            with open(b, "w", encoding="utf-8") as fh:
                fh.write("README.md ‏2500 بايت")
            code, out, _ = run_cli(a, b)
        self.assertEqual((code, out), (1, [CON]))


if __name__ == "__main__":
    unittest.main()
