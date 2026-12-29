#!/usr/bin/env python3
"""Tests for the I-519 ZIP path containment guard."""

import io
import stat
import tempfile
import unittest
import zipfile
from pathlib import Path

from zip_path_containment_guard import check_zip, main, normalize_exclusive

EXCL = "staging/muse5/i519-zip-path-containment-guard"
EXCL_T = tuple(EXCL.split("/"))


def make_zip(entries):
    """entries: list of (name, data) or (name, data, unix_mode)."""
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as zf:
        for entry in entries:
            name, data = entry[0], entry[1]
            info = zipfile.ZipInfo(name, date_time=(2026, 12, 28, 0, 0, 0))
            if len(entry) > 2:
                info.external_attr = entry[2] << 16
                info.create_system = 3
            zf.writestr(info, data)
    tmp = tempfile.NamedTemporaryFile(suffix=".zip", delete=False)
    tmp.write(buf.getvalue())
    tmp.close()
    return tmp.name


def run(entries, exclusive=EXCL_T):
    return check_zip(make_zip(entries), exclusive)


class CleanTests(unittest.TestCase):
    def test_clean_tree(self):
        code, lines = run([(f"{EXCL}/README.md", "x"),
                           (f"{EXCL}/examples/clean.zip", "y")])
        self.assertEqual(code, 0, lines)

    def test_directory_entries(self):
        code, _ = run([(f"{EXCL}/", ""), (f"{EXCL}/examples/", ""),
                       (f"{EXCL}/a.py", "x")])
        self.assertEqual(code, 0)

    def test_dot_components_normalized(self):
        code, _ = run([(f"{EXCL}/./a.py", "x")])
        self.assertEqual(code, 0)

    def test_unicode_name(self):
        code, _ = run([(f"{EXCL}/تقرير.md", "x")])
        self.assertEqual(code, 0)

    def test_internal_symlink_allowed(self):
        code, lines = run([(f"{EXCL}/real.md", "x"),
                           (f"{EXCL}/link.md", "real.md",
                            stat.S_IFLNK | 0o777)])
        self.assertEqual(code, 0, lines)

    def test_symlink_target_dotdot_staying_inside(self):
        code, lines = run([(f"{EXCL}/sub/link.md", "../real.md",
                            stat.S_IFLNK | 0o777),
                           (f"{EXCL}/real.md", "x")])
        self.assertEqual(code, 0, lines)


class EscapeTests(unittest.TestCase):
    def assert_code(self, entries, expected):
        code, lines = run(entries)
        self.assertEqual(code, 1, lines)
        self.assertTrue(any(expected in line for line in lines), lines)

    def test_dotdot_escape(self):
        self.assert_code([(f"{EXCL}/../../evil.py", "x")], "PATH_TRAVERSAL")

    def test_bare_dotdot(self):
        self.assert_code([("../evil.py", "x")], "PATH_TRAVERSAL")

    def test_dotdot_even_if_staying_inside(self):
        self.assert_code([(f"{EXCL}/sub/../a.py", "x")], "PATH_TRAVERSAL")

    def test_absolute_posix(self):
        self.assert_code([("/etc/passwd", "x")], "ABSOLUTE_PATH")

    def test_windows_drive(self):
        self.assert_code([("C:/evil.py", "x")], "ABSOLUTE_PATH")

    def test_windows_drive_relative(self):
        self.assert_code([("C:evil.py", "x")], "ABSOLUTE_PATH")

    def test_backslash_traversal(self):
        self.assert_code([(f"{EXCL}\\..\\..\\evil.py", "x")], "BACKSLASH_PATH")

    def test_unc_path(self):
        self.assert_code([("\\\\server\\share\\evil.py", "x")], "BACKSLASH_PATH")

    def test_outside_exclusive(self):
        self.assert_code([("staging/muse5/other/a.py", "x")],
                         "OUTSIDE_EXCLUSIVE_PATH")

    def test_sibling_prefix_trick(self):
        self.assert_code([(f"{EXCL}-evil/a.py", "x")],
                         "OUTSIDE_EXCLUSIVE_PATH")

    def test_root_file(self):
        self.assert_code([("README.md", "x")], "OUTSIDE_EXCLUSIVE_PATH")

    def test_symlink_absolute_target(self):
        self.assert_code([(f"{EXCL}/link", "/etc/passwd",
                           stat.S_IFLNK | 0o777)], "SYMLINK_ESCAPE")

    def test_symlink_relative_escape(self):
        self.assert_code([(f"{EXCL}/link", "../../../../etc/passwd",
                           stat.S_IFLNK | 0o777)], "SYMLINK_ESCAPE")

    def test_symlink_to_sibling(self):
        self.assert_code([(f"{EXCL}/link", "../i516-cited-seq-guard",
                           stat.S_IFLNK | 0o777)], "SYMLINK_ESCAPE")

    def test_entry_under_symlinked_dir(self):
        self.assert_code([(f"{EXCL}/dir", "realdir", stat.S_IFLNK | 0o777),
                          (f"{EXCL}/dir/a.py", "x"),
                          (f"{EXCL}/realdir/a.py", "x")],
                         "SYMLINK_PATH_COMPONENT")

    def test_duplicate_entry(self):
        self.assert_code([(f"{EXCL}/a.py", "x"), (f"{EXCL}/a.py", "y")],
                         "DUPLICATE_ENTRY")

    def test_special_file_fifo(self):
        self.assert_code([(f"{EXCL}/pipe", "", stat.S_IFIFO | 0o644)],
                         "SPECIAL_FILE")

    def test_mixed_clean_and_planted(self):
        self.assert_code([(f"{EXCL}/a.py", "x"), ("../evil.py", "x")],
                         "PATH_TRAVERSAL")


class FailClosedTests(unittest.TestCase):
    def test_empty_zip(self):
        code, lines = run([])
        self.assertEqual(code, 2, lines)

    def test_missing_file(self):
        code, _ = check_zip("/nonexistent/nope.zip", EXCL_T)
        self.assertEqual(code, 2)

    def test_not_a_zip(self):
        tmp = tempfile.NamedTemporaryFile(suffix=".zip", delete=False)
        tmp.write(b"not a zip")
        tmp.close()
        code, _ = check_zip(tmp.name, EXCL_T)
        self.assertEqual(code, 2)

    def test_invalid_exclusive_paths(self):
        for raw in ("", "/abs/path", "../up", "a/../b", "C:/x", "a\\b"):
            self.assertIsNone(normalize_exclusive(raw), raw)

    def test_exclusive_trailing_slash(self):
        self.assertEqual(normalize_exclusive(EXCL + "/"), EXCL_T)

    def test_main_missing_exclusive_arg_exits_2(self):
        with self.assertRaises(SystemExit) as ctx:
            main(["whatever.zip"])
        self.assertEqual(ctx.exception.code, 2)


if __name__ == "__main__":
    unittest.main()
