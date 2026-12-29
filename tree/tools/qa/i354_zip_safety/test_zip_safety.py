#!/usr/bin/env python3
"""Tests for zip_safety.py: build every archive in a temp dir."""
import json
import stat
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import zip_safety  # noqa: E402

LIMITS = dict(zip_safety.DEFAULTS)


def codes(result):
    return sorted(v["code"] for v in result["violations"])


class ZipSafetyTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def make(self, name, entries, compression=zipfile.ZIP_DEFLATED):
        """entries: list of (arcname, data) or (ZipInfo, data)."""
        path = self.dir / name
        with zipfile.ZipFile(path, "w", compression) as zf:
            for arc, data in entries:
                zf.writestr(arc, data)
        return path

    def audit(self, path, **over):
        limits = dict(LIMITS, **over)
        return zip_safety.audit(str(path), limits)

    def test_clean_archive_ok(self):
        p = self.make("clean.zip", [("a/b.txt", b"hello"), ("c.txt", b"x")])
        r = self.audit(p)
        self.assertTrue(r["ok"], r)
        self.assertEqual(r["entries"], 2)
        self.assertEqual(r["total_uncompressed_bytes"], 6)

    def test_escaping_path_flagged(self):
        p = self.make("esc.zip", [("../evil.txt", b"x"),
                                  ("a/../../evil2.txt", b"x")])
        self.assertEqual(codes(self.audit(p)),
                         ["escaping_path", "escaping_path"])

    def test_absolute_and_drive_paths_flagged(self):
        p = self.make("abs.zip", [("/etc/passwd", b"x"), ("C:/win.txt", b"x")])
        self.assertIn("absolute_path", codes(self.audit(p)))
        self.assertEqual(codes(self.audit(p)).count("absolute_path"), 2)

    def test_backslash_flagged(self):
        p = self.make("bs.zip", [("a\\..\\evil.txt", b"x")])
        got = codes(self.audit(p))
        self.assertIn("backslash_in_name", got)
        self.assertIn("escaping_path", got)

    def test_dot_segment_flagged(self):
        p = self.make("dot.zip", [("./a.txt", b"x")])
        self.assertIn("dot_segment", codes(self.audit(p)))

    def test_symlink_flagged(self):
        info = zipfile.ZipInfo("link")
        info.create_system = 3
        info.external_attr = (stat.S_IFLNK | 0o777) << 16
        p = self.make("link.zip", [(info, b"/etc/passwd")])
        self.assertEqual(codes(self.audit(p)), ["symlink"])

    def test_special_file_flagged(self):
        info = zipfile.ZipInfo("fifo")
        info.create_system = 3
        info.external_attr = (stat.S_IFIFO | 0o644) << 16
        p = self.make("fifo.zip", [(info, b"")])
        self.assertEqual(codes(self.audit(p)), ["special_file"])

    def test_duplicate_name_flagged(self):
        p = self.make("dup.zip", [("a.txt", b"1"), ("a.txt", b"2")])
        self.assertEqual(codes(self.audit(p)), ["duplicate_name"])

    def test_entry_and_total_size_limits(self):
        p = self.make("big.zip", [("a.bin", b"x" * 500), ("b.bin", b"y" * 500)])
        r = self.audit(p, max_entry_bytes=400, max_total_bytes=900)
        got = codes(r)
        self.assertEqual(got.count("entry_too_large"), 2)
        self.assertIn("total_too_large", got)

    def test_suspicious_ratio_flagged(self):
        p = self.make("bomb.zip", [("zeros.bin", b"\0" * 200000)])
        r = self.audit(p, ratio_floor_bytes=1000, max_ratio=10.0)
        self.assertIn("suspicious_ratio", codes(r))

    def test_too_many_entries_flagged(self):
        p = self.make("many.zip", [(f"f{i}.txt", b"x") for i in range(5)])
        self.assertIn("too_many_entries",
                      codes(self.audit(p, max_entries=3)))

    def test_directory_entry_ok_but_directory_with_data_flagged(self):
        p = self.make("dirs.zip", [("sub/", b""), ("sub/a.txt", b"x")])
        self.assertTrue(self.audit(p)["ok"])
        p2 = self.make("dirs2.zip", [("sub/", b"data")])
        self.assertIn("directory_with_data", codes(self.audit(p2)))

    def test_missing_and_corrupt_are_errors(self):
        self.assertIn("error", self.audit(self.dir / "nope.zip"))
        bad = self.dir / "bad.zip"
        bad.write_bytes(b"not a zip at all")
        self.assertIn("error", self.audit(bad))

    def test_cli_exit_codes_and_json(self):
        clean = self.make("clean.zip", [("a.txt", b"hi")])
        dirty = self.make("dirty.zip", [("../evil.txt", b"x")])

        def run(*args):
            proc = subprocess.run(
                [sys.executable, str(HERE / "zip_safety.py"), *args],
                capture_output=True, text=True)
            return proc.returncode, json.loads(proc.stdout)

        code, out = run(str(clean))
        self.assertEqual((code, out["ok"]), (0, True))
        code, out = run(str(dirty))
        self.assertEqual((code, out["ok"]), (1, False))
        code, out = run(str(self.dir / "missing.zip"))
        self.assertEqual((code, out["ok"]), (2, False))
        code, out = run()
        self.assertEqual(code, 2)
        code, out = run("--max-entries", "0", str(clean))
        self.assertEqual(code, 2)


if __name__ == "__main__":
    unittest.main()
