import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sha_tag_lint as lint

VALID = "a" * 64
VALID2 = "0123456789abcdef" * 4


def codes(text):
    findings, malformed = lint.lint_text(text)
    return findings + malformed


class TagTests(unittest.TestCase):
    def test_valid_tag_ok(self):
        self.assertEqual(codes(f"SHA-256 {VALID}\n"), [])

    def test_valid_tag_colon_backtick_uppercase(self):
        self.assertEqual(codes(f"SHA-256: `{VALID.upper()}`\n"), [])

    def test_valid_tag_equals_and_sha256_label(self):
        self.assertEqual(codes(f"SHA256={VALID2}\n"), [])

    def test_valid_tag_value_next_line(self):
        self.assertEqual(codes(f"ZIP SHA-256\n{VALID}\n"), [])

    def test_valid_tag_next_line_rtl_mark(self):
        self.assertEqual(codes(f"ZIP SHA-256\n\u200f{VALID2}\n"), [])

    def test_malformed_tag_fails_despite_valid_elsewhere(self):
        text = f"SHA-256 abc123\nchecksum {VALID}\n"
        self.assertEqual(codes(text), ["MALFORMED_SHA_TAG"])

    def test_malformed_tag_fails_despite_valid_tag(self):
        text = f"SHA-256 {VALID}\nSHA-256 abc123\n"
        self.assertEqual(codes(text), ["MALFORMED_SHA_TAG"])

    def test_63_and_65_hex_malformed(self):
        self.assertEqual(codes("SHA-256 " + "a" * 63),
                         ["MALFORMED_SHA_TAG"])
        self.assertEqual(codes("SHA-256 " + "a" * 65),
                         ["MALFORMED_SHA_TAG"])

    def test_non_hex_64_malformed(self):
        self.assertEqual(codes("SHA-256 " + "g" * 63 + "1"),
                         ["MALFORMED_SHA_TAG"])

    def test_missing_tag(self):
        self.assertEqual(codes("no hash here\n"), ["MISSING_SHA_TAG"])

    def test_unlabelled_valid_hash_alone_missing(self):
        self.assertEqual(codes(f"checksum {VALID}\n"),
                         ["MISSING_SHA_TAG"])

    def test_prose_mention_is_not_a_tag(self):
        text = f"a SHA-256 value of exactly 64 hex\nSHA-256 {VALID}\n"
        self.assertEqual(codes(text), [])

    def test_prose_mention_alone_missing(self):
        self.assertEqual(codes("a SHA-256 value of exactly 64 hex\n"),
                         ["MISSING_SHA_TAG"])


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
                 str(Path(__file__).resolve().parent / "sha_tag_lint.py"),
                 *paths], capture_output=True, text=True)
            return proc.returncode, proc.stdout

    def test_cli_exit_0_1_2(self):
        self.assertEqual(self.run_cli(f"SHA-256 {VALID}")[0], 0)
        self.assertEqual(self.run_cli("nothing")[0], 1)
        self.assertEqual(
            self.run_cli(f"SHA-256 abc123\nchecksum {VALID}")[0], 2)

    def test_cli_bad_input_exit_2(self):
        self.assertEqual(self.run_cli(b"")[0], 2)
        self.assertEqual(self.run_cli(b"a\x00b")[0], 2)
        self.assertEqual(self.run_cli(b"\xff\xfe")[0], 2)

    def test_cli_missing_file_exit_2(self):
        proc = subprocess.run(
            [sys.executable,
             str(Path(__file__).resolve().parent / "sha_tag_lint.py"),
             "/nonexistent/report.md"], capture_output=True, text=True)
        self.assertEqual(proc.returncode, 2)

    def test_batch_malformed_dominates(self):
        code, _ = self.run_cli("nothing", "SHA-256 abc123")
        self.assertEqual(code, 2)


if __name__ == "__main__":
    unittest.main()
