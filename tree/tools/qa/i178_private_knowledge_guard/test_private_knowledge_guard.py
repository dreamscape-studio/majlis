#!/usr/bin/env python3
"""Tests for private_knowledge_guard (stdlib unittest only)."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from private_knowledge_guard import check_text, InvalidInput  # noqa: E402

CLEAN = (
    "Delivery I-178\n"
    "Private knowledge file: muse13-private-knowledge.md\n"
    "Size: 12345 bytes\n"
    "Stamp: 2026-12-28T00:30:00Z\n"
    "Status file: muse13-status.md\n"
)


def run_cli(args, stdin=b""):
    return subprocess.run(
        [sys.executable, str(HERE / "private_knowledge_guard.py"), *args],
        input=stdin, capture_output=True, timeout=30,
    )


class CheckTextTests(unittest.TestCase):
    def test_clean_pass(self):
        self.assertEqual(check_text(CLEAN), [])

    def test_clean_one_line_proof(self):
        text = "Private knowledge: agent-private.md 4096 bytes 2026-12-28\n"
        self.assertEqual(check_text(text), [])

    def test_arabic_labels_and_digits(self):
        text = ("ملف المعرفة الخاصة: agent-private.md\n"
                "الحجم: ٤٠٩٦ بايت\n"
                "الختم: 2026-12-28\n")
        self.assertEqual(check_text(text), [])

    def test_missing_name(self):
        text = "Size: 123 bytes\nStamp: 2026-12-28\n"
        self.assertIn("MISSING_PRIVATE_NAME", check_text(text))

    def test_missing_size(self):
        text = "Private knowledge file: a-private.md\nStamp: 2026-12-28\n"
        self.assertIn("MISSING_SIZE_BYTES", check_text(text))

    def test_missing_stamp(self):
        text = "Private knowledge file: a-private.md\nSize: 123 bytes\n"
        self.assertIn("MISSING_STAMP", check_text(text))

    def test_empty_text_fails_closed(self):
        issues = check_text("")
        self.assertIn("MISSING_PRIVATE_NAME", issues)
        self.assertIn("MISSING_SIZE_BYTES", issues)
        self.assertIn("MISSING_STAMP", issues)

    def test_size_without_unit(self):
        text = CLEAN.replace("12345 bytes", "12345")
        self.assertIn("SIZE_WITHOUT_BYTES_UNIT", check_text(text))

    def test_size_in_kb_not_bytes(self):
        text = CLEAN.replace("12345 bytes", "12 KB")
        self.assertIn("SIZE_WITHOUT_BYTES_UNIT", check_text(text))

    def test_size_decimal_rejected(self):
        text = CLEAN.replace("12345 bytes", "12.5 bytes")
        self.assertNotEqual(check_text(text), [])

    def test_size_zero_invalid(self):
        text = CLEAN.replace("12345 bytes", "0 bytes")
        self.assertIn("SIZE_INVALID", check_text(text))

    def test_size_commas_and_b_unit(self):
        text = CLEAN.replace("12345 bytes", "12,345 B")
        self.assertEqual(check_text(text), [])

    def test_zip_size_does_not_count(self):
        text = ("Private knowledge file: a-private.md\n"
                "Zip size: 9999 bytes\nStamp: 2026-12-28\n")
        self.assertIn("MISSING_SIZE_BYTES", check_text(text))

    def test_stamp_formats(self):
        for stamp in ("2026-12-28", "2026-12-28T00:30:00Z",
                      "2026-12-28 00:30", "2026-12-28T00:30:00+02:00",
                      "2026/12/28", "28-12-2026", "1766964600"):
            with self.subTest(stamp=stamp):
                text = CLEAN.replace("2026-12-28T00:30:00Z", stamp)
                self.assertEqual(check_text(text), [])

    def test_stamp_invalid_date(self):
        text = CLEAN.replace("2026-12-28T00:30:00Z", "2026-13-40")
        self.assertIn("STAMP_INVALID", check_text(text))

    def test_stamp_garbage_labelled(self):
        text = CLEAN.replace("2026-12-28T00:30:00Z", "recently")
        self.assertIn("STAMP_INVALID", check_text(text))

    def test_unlabelled_date_elsewhere_not_stamp(self):
        text = ("Private knowledge file: a-private.md\nSize: 10 bytes\n"
                "Meeting on 2026-12-28 was fine.\n")
        self.assertIn("MISSING_STAMP", check_text(text))

    def test_equals_status_in_text(self):
        text = CLEAN.replace("muse13-status.md", "muse13-private-knowledge.md")
        self.assertIn("PRIVATE_EQUALS_STATUS", check_text(text))

    def test_equals_status_case_insensitive(self):
        text = CLEAN.replace("muse13-status.md", "MUSE13-Private-Knowledge.MD")
        self.assertIn("PRIVATE_EQUALS_STATUS", check_text(text))

    def test_equals_status_via_argument(self):
        self.assertIn(
            "PRIVATE_EQUALS_STATUS",
            check_text(CLEAN, status_name="muse13-private-knowledge.md"))

    def test_status_path_basename_compared(self):
        self.assertIn(
            "PRIVATE_EQUALS_STATUS",
            check_text(CLEAN, status_name="notes/muse13-private-knowledge.md"))

    def test_expected_private_name_present(self):
        self.assertEqual(
            check_text(CLEAN, private_name="muse13-private-knowledge.md"), [])

    def test_expected_private_name_absent(self):
        self.assertIn("MISSING_PRIVATE_NAME",
                      check_text(CLEAN, private_name="other-private.md"))

    def test_conflicting_names(self):
        text = CLEAN + "Private knowledge file: another-private.md\n"
        self.assertIn("CONFLICTING_PRIVATE_NAME", check_text(text))

    def test_conflicting_sizes(self):
        text = CLEAN + "Size: 999 bytes\n"
        self.assertIn("CONFLICTING_SIZE_BYTES", check_text(text))

    def test_same_size_repeated_ok(self):
        self.assertEqual(check_text(CLEAN + "Size: 12345 bytes\n"), [])

    def test_conflicting_stamps(self):
        text = CLEAN + "Stamp: 2026-12-29\n"
        self.assertIn("CONFLICTING_STAMP", check_text(text))

    def test_same_day_stamp_forms_ok(self):
        self.assertEqual(check_text(CLEAN + "Stamp: 2026-12-28\n"), [])

    def test_deep_nesting_invalid(self):
        with self.assertRaises(InvalidInput):
            check_text("[" * 500 + CLEAN)

    def test_nul_byte_invalid(self):
        with self.assertRaises(InvalidInput):
            check_text(CLEAN + "\x00")

    def test_no_untrusted_echo_in_issues(self):
        issues = check_text("Private knowledge file: SECRETNAME-private.md\n")
        self.assertTrue(all("SECRETNAME" not in i for i in issues))


class CliTests(unittest.TestCase):
    def test_stdin_clean_exit0(self):
        r = run_cli(["-"], CLEAN.encode())
        self.assertEqual(r.returncode, 0)
        self.assertEqual(r.stdout.decode().strip(), "PASS")

    def test_stdin_broken_exit1_codes_only(self):
        r = run_cli(["-"], b"Private knowledge file: secret-private.md\n")
        self.assertEqual(r.returncode, 1)
        out = r.stdout.decode()
        self.assertIn("MISSING_SIZE_BYTES", out)
        self.assertNotIn("secret-private", out)
        self.assertEqual(r.stderr, b"")

    def test_file_argument(self):
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "delivery.txt"
            p.write_text(CLEAN, encoding="utf-8")
            r = run_cli([str(p)])
            self.assertEqual(r.returncode, 0)

    def test_non_utf8_exit2_no_traceback(self):
        r = run_cli(["-"], b"\xff\xfe\x00bad")
        self.assertEqual(r.returncode, 2)
        self.assertIn(b"INVALID_INPUT", r.stdout)
        self.assertNotIn(b"Traceback", r.stderr)

    def test_huge_input_exit2(self):
        r = run_cli(["--max-bytes", "100", "-"], b"x" * 5000)
        self.assertEqual(r.returncode, 2)
        self.assertIn(b"INPUT_TOO_LARGE", r.stdout)

    def test_missing_file_exit2(self):
        r = run_cli(["/nonexistent/definitely-not-here.txt"])
        self.assertEqual(r.returncode, 2)
        self.assertNotIn(b"Traceback", r.stderr)

    def test_bad_argument_exit2_no_echo(self):
        r = run_cli(["--bogus-secret-flag"])
        self.assertEqual(r.returncode, 2)
        self.assertNotIn(b"bogus-secret", r.stdout + r.stderr)

    def test_json_mode(self):
        r = run_cli(["--json", "-"], CLEAN.encode())
        self.assertEqual(r.returncode, 0)
        self.assertEqual(json.loads(r.stdout), {"result": "pass", "issues": []})

    def test_examples(self):
        clean = run_cli([str(HERE / "examples" / "clean-delivery.txt")])
        self.assertEqual(clean.returncode, 0)
        broken = run_cli([str(HERE / "examples" / "broken-delivery.txt")])
        self.assertEqual(broken.returncode, 1)


if __name__ == "__main__":
    unittest.main()
