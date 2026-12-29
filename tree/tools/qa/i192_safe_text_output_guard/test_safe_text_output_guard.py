#!/usr/bin/env python3
"""Tests for safe_text_output_guard (I-192). Standard library only."""

import io
import json
import os
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
GUARD = os.path.join(HERE, "safe_text_output_guard.py")
sys.path.insert(0, HERE)
import safe_text_output_guard as guard  # noqa: E402


def run_cli(args, input_bytes=b""):
    proc = subprocess.run(
        [sys.executable, GUARD] + args,
        input=input_bytes,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )
    return proc.returncode, proc.stdout, proc.stderr


class GuardTestCase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)

    def write(self, name, data):
        path = os.path.join(self.tmp.name, name)
        with open(path, "wb") as handle:
            handle.write(data)
        return path


class CleanTests(GuardTestCase):
    def test_clean_ascii_file_exit_0(self):
        path = self.write("clean.txt", b"hello\nworld\n")
        code, out, err = run_cli([path])
        self.assertEqual(code, 0)
        self.assertIn(b"SUMMARY status=clean", out)
        self.assertEqual(err, b"")

    def test_clean_arabic_with_zwnj_zwj(self):
        # Arabic + Persian ZWNJ (U+200C) + emoji ZWJ (U+200D) sequence.
        text = "مرحبا بالعالم\nمی\u200cخواهم 👨\u200d👩\u200d👧\n"
        code, out, _ = run_cli([], text.encode("utf-8"))
        self.assertEqual(code, 0)
        self.assertIn(b"issues=0", out)

    def test_last_line_without_lf_allowed(self):
        code, _, _ = run_cli([], b"no trailing newline")
        self.assertEqual(code, 0)

    def test_examples_clean_txt_is_clean(self):
        path = os.path.join(HERE, "examples", "clean.txt")
        code, out, _ = run_cli([path])
        self.assertEqual(code, 0)
        self.assertIn(b"status=clean", out)


class IssueTests(GuardTestCase):
    def assert_issue(self, data, codepoint, category, args=()):
        code, out, _ = run_cli(list(args), data)
        self.assertEqual(code, 1, out)
        self.assertIn(codepoint.encode(), out)
        self.assertIn(category.encode(), out)
        return out

    def test_ansi_csi(self):
        out = self.assert_issue(b"ok\x1b[31mRED\x1b[0m\n", "U+001B", "ansi-escape")
        self.assertNotIn(b"\x1b", out)  # raw ESC never echoed

    def test_ansi_osc(self):
        data = b"\x1b]8;;http://example.invalid\x07link\x1b]8;;\x07\n"
        out = self.assert_issue(data, "U+001B", "ansi-escape")
        self.assertIn(b"U+0007", out)  # BEL control reported separately
        self.assertNotIn(b"\x1b", out)
        self.assertNotIn(b"\x07", out)

    def test_cr_and_crlf_line_injection(self):
        self.assert_issue(b"a\rb\n", "U+000D", "line-injection")
        out = self.assert_issue(b"a\r\nb\r\n", "U+000D", "line-injection")
        self.assertIn(b"issues=2", out)
        self.assertNotIn(b"\r", out)

    def test_nel_ls_ps_line_injection(self):
        for ch, cp in (("\u0085", "U+0085"), ("\u2028", "U+2028"),
                       ("\u2029", "U+2029")):
            with self.subTest(cp=cp):
                self.assert_issue(("a" + ch + "b\n").encode("utf-8"),
                                  cp, "line-injection")

    def test_c0_controls(self):
        for byte, cp in ((0x00, "U+0000"), (0x07, "U+0007"),
                         (0x08, "U+0008"), (0x0B, "U+000B"),
                         (0x0C, "U+000C"), (0x1F, "U+001F")):
            with self.subTest(cp=cp):
                self.assert_issue(b"a" + bytes([byte]) + b"b\n", cp, "control")

    def test_del_and_c1_controls(self):
        self.assert_issue(b"a\x7fb\n", "U+007F", "control")
        for ch, cp in (("\u0080", "U+0080"), ("\u009b", "U+009B"),
                       ("\u009f", "U+009F")):
            with self.subTest(cp=cp):
                self.assert_issue(("a" + ch + "b\n").encode("utf-8"),
                                  cp, "control")

    def test_format_bidi_characters(self):
        chars = [0x00AD, 0x061C, 0x180E, 0x200B, 0x200E, 0x200F,
                 0x202A, 0x202B, 0x202C, 0x202D, 0x202E,
                 0x2060, 0x2061, 0x2062, 0x2063, 0x2064,
                 0x2066, 0x2067, 0x2068, 0x2069, 0xFEFF]
        for cp in chars:
            with self.subTest(cp=hex(cp)):
                self.assert_issue(("a" + chr(cp) + "b\n").encode("utf-8"),
                                  "U+%04X" % cp, "format/bidi")

    def test_bom_is_issue(self):
        self.assert_issue(b"\xef\xbb\xbfhello\n", "U+FEFF", "format/bidi")

    def test_tab_rejected_by_default_allowed_with_flag(self):
        self.assert_issue(b"a\tb\n", "U+0009", "control")
        code, out, _ = run_cli(["--allow-tab"], b"a\tb\n")
        self.assertEqual(code, 0)
        self.assertIn(b"status=clean", out)

    def test_single_line(self):
        code, _, _ = run_cli(["--single-line"], b"one line\n")
        self.assertEqual(code, 0)
        code, _, _ = run_cli(["--single-line"], b"one line")
        self.assertEqual(code, 0)
        code, out, _ = run_cli(["--single-line"], b"a\nb\n")
        self.assertEqual(code, 1)
        self.assertIn(b"U+000A", out)
        self.assertIn(b"issues=1", out)  # only the non-final LF
        code, out, _ = run_cli(["--single-line"], b"a\n\n")
        self.assertEqual(code, 1)
        self.assertIn(b"issues=1", out)

    def test_empty_input_is_issue_exit_1(self):
        code, out, _ = run_cli([], b"")
        self.assertEqual(code, 1)
        self.assertIn(b"EMPTY_INPUT", out)
        path = self.write("empty.txt", b"")
        code, out, _ = run_cli([path])
        self.assertEqual(code, 1)
        self.assertIn(b"EMPTY_INPUT", out)

    def test_positions_line_column(self):
        code, out, _ = run_cli([], "ab\ncd\u202ee\n".encode("utf-8"))
        self.assertEqual(code, 1)
        self.assertIn(b":2:3 U+202E format/bidi", out)

    def test_no_raw_line_echoed(self):
        secret_line = b"SECRET-VALUE\x1b[31m\n"
        code, out, err = run_cli([], secret_line)
        self.assertEqual(code, 1)
        self.assertNotIn(b"SECRET-VALUE", out + err)


class ErrorTests(GuardTestCase):
    def test_invalid_utf8_exit_2_no_traceback_no_raw(self):
        code, out, err = run_cli([], b"ok\xff\xfe\x1b[31m\n")
        self.assertEqual(code, 2)
        self.assertNotIn(b"Traceback", err)
        self.assertNotIn(b"\x1b", out + err)
        self.assertIn(b"invalid UTF-8", err)

    def test_directory_exit_2(self):
        code, _, err = run_cli([self.tmp.name])
        self.assertEqual(code, 2)
        self.assertNotIn(b"Traceback", err)

    def test_symlink_exit_2(self):
        target = self.write("real.txt", b"clean\n")
        link = os.path.join(self.tmp.name, "link.txt")
        os.symlink(target, link)
        code, _, _ = run_cli([link])
        self.assertEqual(code, 2)

    def test_missing_file_exit_2(self):
        code, _, err = run_cli([os.path.join(self.tmp.name, "nope.txt")])
        self.assertEqual(code, 2)
        self.assertNotIn(b"Traceback", err)

    def test_duplicate_paths_exit_2(self):
        path = self.write("a.txt", b"clean\n")
        code, _, _ = run_cli([path, path])
        self.assertEqual(code, 2)
        # Same resolved path via a different spelling.
        alt = os.path.join(self.tmp.name, ".", "a.txt")
        code, _, _ = run_cli([path, alt])
        self.assertEqual(code, 2)

    def test_stdin_dash_twice_exit_2(self):
        code, _, _ = run_cli(["-", "-"], b"clean\n")
        self.assertEqual(code, 2)

    def test_unknown_option_and_bad_format_exit_2(self):
        code, _, err = run_cli(["--bogus"], b"")
        self.assertEqual(code, 2)
        self.assertNotIn(b"Traceback", err)
        code, _, _ = run_cli(["--format", "yaml"], b"clean\n")
        self.assertEqual(code, 2)
        code, _, _ = run_cli(["--format"], b"clean\n")
        self.assertEqual(code, 2)

    def test_size_limit_small_simulated(self):
        path = self.write("big.txt", b"x" * 64)
        out, err = io.StringIO(), io.StringIO()
        code = guard.main([path], stdout=out, stderr=err, max_bytes=16)
        self.assertEqual(code, 2)
        self.assertIn("exceeds size limit", err.getvalue())
        # stdin over the (simulated) limit also fails closed.
        out, err = io.StringIO(), io.StringIO()
        code = guard.main([], stdin_buffer=io.BytesIO(b"x" * 64),
                          stdout=out, stderr=err, max_bytes=16)
        self.assertEqual(code, 2)
        # Exactly at the limit is accepted.
        out, err = io.StringIO(), io.StringIO()
        code = guard.main([], stdin_buffer=io.BytesIO(b"x" * 16),
                          stdout=out, stderr=err, max_bytes=16)
        self.assertEqual(code, 0)

    def test_default_limit_is_10_mib(self):
        self.assertEqual(guard.MAX_BYTES, 10 * 1024 * 1024)


class OutputSafetyTests(GuardTestCase):
    def test_json_output_safe_and_parseable(self):
        data = "a\x1b[31m\rb\u202e\n".encode("utf-8")
        code, out, _ = run_cli(["--format", "json"], data)
        self.assertEqual(code, 1)
        self.assertNotIn(b"\x1b", out)
        self.assertNotIn(b"\r", out)
        payload = json.loads(out.decode("ascii"))
        self.assertEqual(payload["status"], "issues")
        self.assertEqual(payload["summary"]["issues"], 3)
        categories = [i["category"] for i in payload["issues"]]
        self.assertEqual(categories,
                         ["ansi-escape", "line-injection", "format/bidi"])

    def test_json_clean(self):
        code, out, _ = run_cli(["--format=json"], "نظيف\n".encode("utf-8"))
        self.assertEqual(code, 0)
        payload = json.loads(out.decode("ascii"))
        self.assertEqual(payload["status"], "clean")
        self.assertEqual(payload["issues"], [])

    def test_control_char_in_filename_not_leaked(self):
        path = self.write("bad\x1b[31mname\r.txt", b"a\x07b\n")
        code, out, err = run_cli([path])
        self.assertEqual(code, 1)
        self.assertNotIn(b"\x1b", out + err)
        self.assertNotIn(b"\r", out + err)
        self.assertIn(b"\\u001b", out)
        code, out, err = run_cli(["--format", "json", path])
        self.assertEqual(code, 1)
        self.assertNotIn(b"\x1b", out + err)
        self.assertNotIn(b"\r", out + err)
        payload = json.loads(out.decode("ascii"))
        self.assertIn("\\u001b", payload["inputs"][0])

    def test_control_char_in_missing_filename_error_safe(self):
        path = os.path.join(self.tmp.name, "gone\x1b[31m.txt")
        code, out, err = run_cli([path])
        self.assertEqual(code, 2)
        self.assertNotIn(b"\x1b", out + err)

    def test_stdin_dash_and_mixed_inputs(self):
        path = self.write("f.txt", b"clean\n")
        code, out, _ = run_cli([path, "-"], b"also clean\n")
        self.assertEqual(code, 0)
        self.assertIn(b"inputs=2", out)

    def test_multiple_files_issue_count_total(self):
        p1 = self.write("one.txt", b"a\x07b\x07\n")
        p2 = self.write("two.txt", b"clean\n")
        code, out, _ = run_cli([p1, p2])
        self.assertEqual(code, 1)
        self.assertIn(b"issues=2", out)
        self.assertIn(b"clean_inputs=1", out)

    def test_sanitize_name_unit(self):
        self.assertEqual(guard.sanitize_name("a\x1bb\rc\nd\\e"),
                         "a\\u001bb\\u000dc\\u000ad\\\\e")
        self.assertEqual(guard.sanitize_name("ملف.txt"), "ملف.txt")


if __name__ == "__main__":
    unittest.main()
