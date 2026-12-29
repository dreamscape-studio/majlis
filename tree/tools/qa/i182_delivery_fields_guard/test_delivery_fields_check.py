"""Behaviour tests for delivery_fields_check."""

import tempfile
import unittest
from pathlib import Path

from delivery_fields_check import check_documents, missing_fields, run

COMPLETE = (
    "# I-182 delivery\n"
    "Package I182-example.zip 8192 bytes, SHA-256 "
    + "a" * 64 + ".\nTests: 9/9 OK.\nNOT TESTED: the I-00 gate.\n")


class MissingFieldTests(unittest.TestCase):
    def test_complete_report(self):
        self.assertEqual(missing_fields(COMPLETE), [])

    def test_each_field_required(self):
        variants = {
            "task-id": COMPLETE.replace("I-182", "the task").replace("I-00", "the gate"),
            "package-name": COMPLETE.replace("I182-example.zip", "the zip"),
            "package-size-bytes": COMPLETE.replace("8192 bytes", "small"),
            "package-sha256": COMPLETE.replace("a" * 64, "abc123"),
            "test-results": COMPLETE.replace("Tests: 9/9 OK.", "Checked."),
            "not-tested": COMPLETE.replace("NOT TESTED", "Untested"),
        }
        for field, text in variants.items():
            self.assertIn(field, missing_fields(text), field)

    def test_arabic_size_and_tests(self):
        text = ("# I-182\nحزمة I182-example.zip ‏8192 بايت، SHA-256 "
                + "b" * 64 + ".\nاختبارات 9/9 OK.\nNOT TESTED: الدمج.\n")
        self.assertEqual(missing_fields(text), [])

    def test_bare_date_is_not_test_results(self):
        # R1 regression: a date such as 12/28 must not satisfy the
        # test-results field.
        text = COMPLETE.replace("Tests: 9/9 OK.", "Date: 12/28.")
        self.assertIn("test-results", missing_fields(text))

    def test_fraction_with_test_word_but_no_outcome_refused(self):
        text = COMPLETE.replace("Tests: 9/9 OK.", "Tests: 12/28.")
        self.assertIn("test-results", missing_fields(text))

    def test_fraction_and_outcome_without_test_context_refused(self):
        text = COMPLETE.replace("Tests: 9/9 OK.", "Result: 9/9 OK.")
        self.assertIn("test-results", missing_fields(text))

    def test_short_hash_refused(self):
        text = COMPLETE.replace("a" * 64, "a" * 63)
        self.assertIn("package-sha256", missing_fields(text))

    def test_empty_report(self):
        self.assertEqual(len(missing_fields("")), 6)

    def test_bundled_example_complete(self):
        folder = Path(__file__).parent / "examples"
        text = (folder / "delivery-report.md").read_text(encoding="utf-8")
        self.assertEqual(missing_fields(text), [])

    def test_documents_labelled(self):
        problems = check_documents({"r.md": "# I-1 only"})
        self.assertTrue(all(p.startswith("MISSING r.md: ")
                            for p in problems))
        self.assertEqual(len(problems), 5)


class CommandLineTests(unittest.TestCase):
    def test_example_passes(self):
        folder = Path(__file__).parent / "examples"
        self.assertEqual(run([str(folder / "delivery-report.md")]), 0)

    def test_no_arguments(self):
        self.assertEqual(run([]), 2)

    def test_non_utf8_report_returns_2_without_traceback(self):
        # R2 regression: unreadable input returns 2, as README promises.
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "report.md"
            path.write_bytes(b"\xff\xfe not utf-8 \x80\x81")
            self.assertEqual(run([str(path)]), 2)


if __name__ == "__main__":
    unittest.main()
