import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import status_stamp_lint as lint


class TextTests(unittest.TestCase):
    def test_ok_iso_z_and_unread(self):
        self.assertEqual(
            lint.lint_text("stamp 2026-12-28T08:31:08.556Z unread 0"),
            [])

    def test_ok_space_separator_zone_name_arabic_unread(self):
        self.assertEqual(
            lint.lint_text("2026-12-28 10:35 EET غير المقروء ٠"), [])

    def test_ok_offset_and_no_seconds(self):
        self.assertEqual(
            lint.lint_text("2026-12-28T10:35+02:00 unread count: 3"),
            [])

    def test_missing_timestamp(self):
        self.assertEqual(lint.lint_text("unread 0"),
                         ["MISSING_TIMESTAMP"])

    def test_date_alone_is_missing_timestamp(self):
        self.assertEqual(lint.lint_text("2026-12-28 unread 0"),
                         ["MISSING_TIMESTAMP"])

    def test_malformed_timestamp_bad_month(self):
        self.assertEqual(
            lint.lint_text("2026-13-28T10:35:00Z unread 0"),
            ["MALFORMED_TIMESTAMP"])

    def test_malformed_timestamp_bad_day_and_hour(self):
        self.assertEqual(
            lint.lint_text("2026-02-30T25:35:00Z unread 0"),
            ["MALFORMED_TIMESTAMP"])

    def test_valid_stamp_beside_malformed_one_ok(self):
        text = "2026-13-01T00:00:00Z then 2026-12-28T10:35:00Z unread 1"
        self.assertEqual(lint.lint_text(text), [])

    def test_missing_unread(self):
        self.assertEqual(lint.lint_text("2026-12-28T10:35:00Z"),
                         ["MISSING_UNREAD_COUNT"])

    def test_unread_label_without_number_malformed(self):
        self.assertEqual(
            lint.lint_text("2026-12-28T10:35:00Z unread: none"),
            ["MALFORMED_UNREAD_COUNT"])

    def test_negative_unread_malformed(self):
        self.assertEqual(
            lint.lint_text("2026-12-28T10:35:00Z unread -1"),
            ["MALFORMED_UNREAD_COUNT"])

    def test_both_missing_named(self):
        self.assertEqual(lint.lint_text("status only"),
                         ["MISSING_TIMESTAMP", "MISSING_UNREAD_COUNT"])


class CliTests(unittest.TestCase):
    def run_cli(self, *texts):
        with tempfile.TemporaryDirectory() as td:
            paths = []
            for i, text in enumerate(texts):
                p = Path(td) / f"r{i}.md"
                if isinstance(text, bytes):
                    p.write_bytes(text)
                else:
                    p.write_text(text, encoding="utf-8")
                paths.append(str(p))
            proc = subprocess.run(
                [sys.executable,
                 str(Path(__file__).resolve().parent /
                     "status_stamp_lint.py"), *paths],
                capture_output=True, text=True)
            return proc.returncode

    def test_cli_exit_0_1_2(self):
        self.assertEqual(
            self.run_cli("2026-12-28T10:35:00Z unread 0"), 0)
        self.assertEqual(self.run_cli("unread 0"), 1)
        self.assertEqual(self.run_cli(b""), 2)

    def test_cli_bad_input_exit_2(self):
        self.assertEqual(self.run_cli(b"a\x00b"), 2)
        self.assertEqual(self.run_cli(b"\xff\xfe"), 2)

    def test_cli_missing_file_exit_2(self):
        proc = subprocess.run(
            [sys.executable,
             str(Path(__file__).resolve().parent / "status_stamp_lint.py"),
             "/nonexistent/report.md"], capture_output=True, text=True)
        self.assertEqual(proc.returncode, 2)

    def test_batch_malformed_dominates(self):
        self.assertEqual(self.run_cli("unread 0", b""), 2)


if __name__ == "__main__":
    unittest.main()
