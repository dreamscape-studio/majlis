import json
import os
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
GUARD = os.path.join(HERE, "manifest_size_parity_guard.py")


def run(*args):
    proc = subprocess.run([sys.executable, GUARD, *args],
                          capture_output=True, text=True)
    return proc.returncode, json.loads(proc.stdout)


class GuardTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.base = self.tmp.name
        self.write("alpha.txt", b"alpha sample\n")          # 13
        self.write("beta.md", b"# Beta\nsample beta file.\n")  # 25
        os.mkdir(os.path.join(self.base, "sub"))
        self.write("sub/deep.txt", b"deep\n")               # 5

    def tearDown(self):
        self.tmp.cleanup()

    def write(self, name, data):
        path = os.path.join(self.base, name)
        with open(path, "wb") as fh:
            fh.write(data if isinstance(data, bytes) else data.encode())
        return path

    def report(self, text, name="report.md"):
        return self.write(name, text)

    def codes(self, findings):
        return [f["code"] for f in findings]

    def test_clean_arabic(self):
        rc, out = run(self.report("- alpha.txt ‏13 بايت\n- beta.md ‏25 بايت\n"))
        self.assertEqual((rc, out), (0, []))

    def test_clean_english_and_backticks(self):
        rc, out = run(self.report("- `alpha.txt` (13 bytes)\n"))
        self.assertEqual((rc, out), (0, []))

    def test_mismatch(self):
        rc, out = run(self.report("- alpha.txt ‏99 بايت\n"))
        self.assertEqual(rc, 1)
        self.assertEqual(out[0]["code"], "MANIFEST_SIZE_PARITY_GUARD_SIZE_MISMATCH")
        self.assertEqual((out[0]["declared"], out[0]["actual"]), (99, 13))

    def test_missing(self):
        rc, out = run(self.report("- ghost.md ‏10 بايت\n"))
        self.assertEqual(rc, 1)
        self.assertIn("MANIFEST_SIZE_PARITY_GUARD_FILE_MISSING", self.codes(out))

    def test_no_declarations(self):
        rc, out = run(self.report("لا أحجام هنا\n"))
        self.assertEqual(rc, 1)
        self.assertIn("MANIFEST_SIZE_PARITY_GUARD_NO_DECLARATIONS", self.codes(out))

    def test_absent_input_exit2(self):
        rc, out = run(os.path.join(self.base, "absent.md"))
        self.assertEqual(rc, 2)
        self.assertEqual(out[0]["code"], "INPUT_UNREADABLE")

    def test_no_input_exit2(self):
        rc, out = run()
        self.assertEqual(rc, 2)

    def test_bad_utf8_exit2(self):
        rc, out = run(self.write("bad.md", b"\xff\xfe alpha.txt 13"))
        self.assertEqual(rc, 2)

    def test_arabic_indic_digits(self):
        rc, out = run(self.report("- alpha.txt ‏١٣ بايت\n"))
        self.assertEqual((rc, out), (0, []))

    def test_thousands_separator(self):
        self.write("big.bin", b"x" * 1234)
        rc, out = run(self.report("- big.bin ‏1,234 بايت\n"))
        self.assertEqual((rc, out), (0, []))

    def test_subdir_path(self):
        rc, out = run(self.report("- sub/deep.txt ‏5 بايت\n"))
        self.assertEqual((rc, out), (0, []))

    def test_table_row(self):
        rc, out = run(self.report("| alpha.txt | 13 |\n"))
        self.assertEqual((rc, out), (0, []))

    def test_table_row_mismatch(self):
        rc, out = run(self.report("| alpha.txt | 14 |\n"))
        self.assertEqual(rc, 1)
        self.assertIn("MANIFEST_SIZE_PARITY_GUARD_SIZE_MISMATCH", self.codes(out))

    def test_two_files_one_line(self):
        rc, out = run(self.report("alpha.txt ‏13 بايت وbeta.md ‏25 بايت\n"))
        self.assertEqual((rc, out), (0, []))

    def test_size_before_file(self):
        rc, out = run(self.report("‏13 بايت: alpha.txt\n"))
        self.assertEqual((rc, out), (0, []))

    def test_conflicting_duplicates(self):
        rc, out = run(self.report("- alpha.txt ‏13 بايت\n- alpha.txt ‏14 بايت\n"))
        self.assertEqual(rc, 1)
        self.assertIn("MANIFEST_SIZE_PARITY_GUARD_CONFLICTING_DECLARATIONS",
                      self.codes(out))

    def test_same_duplicate_ok(self):
        rc, out = run(self.report("- alpha.txt ‏13 بايت\n- alpha.txt ‏13 بايت\n"))
        self.assertEqual((rc, out), (0, []))

    def test_fenced_declaration_ignored(self):
        rc, out = run(self.report("```\nalpha.txt ‏99 بايت\n```\n- alpha.txt ‏13 بايت\n"))
        self.assertEqual((rc, out), (0, []))

    def test_unclosed_fence_hides_rest(self):
        rc, out = run(self.report("- alpha.txt ‏13 بايت\n```\nalpha.txt ‏99 بايت\n"))
        self.assertEqual((rc, out), (0, []))

    def test_quote_and_comment_ignored(self):
        rc, out = run(self.report(
            "> alpha.txt ‏99 بايت\n<!-- alpha.txt ‏98 بايت -->\n- alpha.txt ‏13 بايت\n"))
        self.assertEqual((rc, out), (0, []))

    def test_path_escape(self):
        rc, out = run(self.report("- ../outside.txt ‏3 بايت\n"))
        self.assertEqual(rc, 1)
        self.assertIn("MANIFEST_SIZE_PARITY_GUARD_PATH_ESCAPES_BASE", self.codes(out))

    def test_absolute_path_escape_alone(self):
        # R1 (Muse 20 review seq 23452): absolute declaration was not
        # recognised at all, yielding NO_DECLARATIONS instead of escape.
        rc, out = run(self.report("- /tmp/a.txt ‏5 بايت\n"))
        self.assertEqual(rc, 1)
        self.assertEqual(self.codes(out),
                         ["MANIFEST_SIZE_PARITY_GUARD_PATH_ESCAPES_BASE"])
        self.assertEqual(out[0]["file"], "/tmp/a.txt")

    def test_absolute_path_escape_beside_valid(self):
        # R1: beside a valid declaration the report passed exit 0 [].
        rc, out = run(self.report(
            "- alpha.txt ‏13 بايت\n- /tmp/a.txt ‏5 بايت\n"))
        self.assertEqual(rc, 1)
        self.assertEqual(self.codes(out),
                         ["MANIFEST_SIZE_PARITY_GUARD_PATH_ESCAPES_BASE"])

    def test_home_path_escape(self):
        rc, out = run(self.report("- ~/a.txt ‏5 بايت\n"))
        self.assertEqual(rc, 1)
        self.assertIn("MANIFEST_SIZE_PARITY_GUARD_PATH_ESCAPES_BASE",
                      self.codes(out))

    def test_directory_is_missing(self):
        rc, out = run(self.report("- sub ‏5 بايت\n- alpha.txt ‏13 بايت\n"))
        # "sub" has no extension, so only alpha declares: clean.
        self.assertEqual((rc, out), (0, []))

    def test_base_flag(self):
        elsewhere = self.write("else/report.md", "- alpha.txt ‏13 بايت\n") \
            if os.path.isdir(os.path.join(self.base, "else")) else None
        os.mkdir(os.path.join(self.base, "else"))
        elsewhere = self.write("else/report.md", "- alpha.txt ‏13 بايت\n")
        rc, out = run("--base", self.base, elsewhere)
        self.assertEqual((rc, out), (0, []))

    def test_bad_base_exit2(self):
        rc, out = run("--base", os.path.join(self.base, "nope"),
                       self.report("- alpha.txt ‏13 بايت\n"))
        self.assertEqual(rc, 2)

    def test_version_number_not_a_file(self):
        rc, out = run(self.report("Python 3.12 وalpha.txt ‏13 بايت\n"))
        self.assertEqual((rc, out), (0, []))

    def test_wrapped_declaration(self):
        rc, out = run(self.report("- alpha.txt\n  ‏13 بايت\n"))
        self.assertEqual((rc, out), (0, []))

    def test_samples(self):
        rc, out = run(os.path.join(HERE, "samples", "clean.md"))
        self.assertEqual((rc, out), (0, []))
        rc, out = run(os.path.join(HERE, "samples", "planted.md"))
        self.assertEqual(rc, 1)
        self.assertEqual(len(out), 2)


if __name__ == "__main__":
    unittest.main()
