"""Behaviour tests for bidi_control_check."""

import unittest
from pathlib import Path

from bidi_control_check import is_control, run, scan_documents, scan_text

CONTROLS = [chr(c) for c in
            list(range(0x202A, 0x202F)) + list(range(0x2066, 0x206A))]


class ScanTests(unittest.TestCase):
    def test_every_control_detected(self):
        for character in CONTROLS:
            problems = scan_text("a.md", "x" + character + "y")
            self.assertEqual(len(problems), 1, hex(ord(character)))
            self.assertIn("U+%04X" % ord(character), problems[0])

    def test_line_and_column_named(self):
        problems = scan_text("lib/a.dart", "clean\nab" + chr(0x202E) + "c")
        self.assertEqual(len(problems), 1)
        self.assertIn("lib/a.dart:2:3", problems[0])
        self.assertIn("RIGHT-TO-LEFT OVERRIDE", problems[0])

    def test_clean_arabic_and_english(self):
        text = "مجلس Majlis 123 — نص نظيف بلا محارف تحكم."
        self.assertEqual(scan_text("a.md", text), [])

    def test_neighbouring_marks_allowed(self):
        # Arabic letter mark, zero-width joiner/non-joiner, and the
        # directional marks U+200E/U+200F are outside the banned set.
        text = "".join(chr(c) for c in
                       (0x061C, 0x200C, 0x200D, 0x200E, 0x200F))
        self.assertEqual(scan_text("a.arb", text), [])
        for character in text:
            self.assertFalse(is_control(character))

    def test_multiple_occurrences_all_named(self):
        text = chr(0x2066) + "a\n" + chr(0x2069) + chr(0x202A)
        self.assertEqual(len(scan_text("a.md", text)), 3)

    def test_unsupported_type_refused(self):
        with self.assertRaises(ValueError):
            scan_documents({"a.txt": "clean"})

    def test_bundled_example_clean(self):
        folder = Path(__file__).parent / "examples"
        text = (folder / "clean.md").read_text(encoding="utf-8")
        self.assertEqual(scan_documents({"clean.md": text}), [])


class CommandLineTests(unittest.TestCase):
    def test_example_passes(self):
        folder = Path(__file__).parent / "examples"
        self.assertEqual(run([str(folder / "clean.md")]), 0)

    def test_no_arguments(self):
        self.assertEqual(run([]), 2)


if __name__ == "__main__":
    unittest.main()
