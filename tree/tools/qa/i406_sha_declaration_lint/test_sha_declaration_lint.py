#!/usr/bin/env python3
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from sha_declaration_lint import check_file, check_text, main

SHA = "a" * 64
SHA2 = "0123456789abcdef" * 4
GOOD = f"ZIP 4546 بايت SHA-256 {SHA}\n"


class CheckText(unittest.TestCase):
    def test_good_arabic(self):
        self.assertEqual(check_text(GOOD), [])

    def test_good_english_variants(self):
        self.assertEqual(check_text(f"ZIP 1,234 bytes\nSHA256: `{SHA2}`"), [])
        self.assertEqual(check_text(f"ZIP size: 99\nSHA-256={SHA.upper()}"), [])
        self.assertEqual(check_text(f"حجم ZIP: 77 بايت\nSHA-256 {SHA}"), [])

    def test_missing_both(self):
        self.assertEqual(
            check_text("تسليم بلا إعلانات"),
            ["MISSING_SHA256", "MISSING_ZIP_SIZE"],
        )

    def test_missing_each_alone(self):
        self.assertEqual(check_text(f"SHA-256 {SHA}"), ["MISSING_ZIP_SIZE"])
        self.assertEqual(check_text("ZIP 10 بايت"), ["MISSING_SHA256"])

    def test_bare_hex_without_label_is_missing(self):
        self.assertEqual(check_text(f"{SHA} ZIP 10 bytes"), ["MISSING_SHA256"])

    def test_invalid_sha_short_and_nonhex(self):
        self.assertIn("INVALID_SHA256", check_text("SHA-256 abc123 ZIP 10 bytes"))
        self.assertIn("INVALID_SHA256", check_text(f"SHA-256 {'g' * 64} ZIP 10 bytes"))
        self.assertIn("INVALID_SHA256", check_text(f"SHA-256 {SHA}a ZIP 10 bytes"))

    def test_duplicate_same_sha(self):
        text = f"SHA-256 {SHA} SHA-256 {SHA.upper()} ZIP 10 bytes"
        self.assertEqual(check_text(text), ["DUPLICATE_SHA256"])

    def test_conflicting_sha(self):
        text = f"SHA-256 {SHA} SHA-256 {SHA2} ZIP 10 bytes"
        self.assertEqual(check_text(text), ["CONFLICTING_SHA256"])

    def test_duplicate_same_size(self):
        text = f"SHA-256 {SHA} ZIP 10 bytes ZIP 10 بايت"
        self.assertEqual(check_text(text), ["DUPLICATE_ZIP_SIZE"])

    def test_conflicting_size(self):
        text = f"SHA-256 {SHA} ZIP 10 bytes ZIP size: 11"
        self.assertEqual(check_text(text), ["CONFLICTING_ZIP_SIZE"])

    def test_zero_size_invalid(self):
        self.assertEqual(
            check_text(f"SHA-256 {SHA} ZIP 0 bytes"), ["INVALID_ZIP_SIZE"]
        )

    def test_size_without_zip_context_is_missing(self):
        self.assertEqual(
            check_text(f"SHA-256 {SHA} الحجم 10 بايت"), ["MISSING_ZIP_SIZE"]
        )


class CheckFile(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.dir.cleanup)
        self.root = Path(self.dir.name)

    def write(self, name, data):
        p = self.root / name
        p.write_bytes(data if isinstance(data, bytes) else data.encode())
        return str(p)

    def test_good_file(self):
        self.assertEqual(check_file(self.write("ok.txt", GOOD)), (0, []))

    def test_violating_file(self):
        code, codes = check_file(self.write("bad.txt", "nothing declared"))
        self.assertEqual(code, 1)
        self.assertEqual(codes, ["MISSING_SHA256", "MISSING_ZIP_SIZE"])

    def test_missing_file_fails_closed(self):
        self.assertEqual(
            check_file(str(self.root / "nope.txt")), (2, ["MISSING_FILE"])
        )

    def test_empty_and_whitespace_fail_closed(self):
        self.assertEqual(check_file(self.write("e.txt", "")), (2, ["EMPTY_FILE"]))
        self.assertEqual(
            check_file(self.write("w.txt", "  \n\t")), (2, ["EMPTY_FILE"])
        )

    def test_non_utf8_fails_closed(self):
        self.assertEqual(
            check_file(self.write("b.bin", b"\xff\xfe\x00")), (2, ["NON_UTF8"])
        )

    def test_directory_fails_closed(self):
        self.assertEqual(check_file(str(self.root)), (2, ["NOT_A_FILE"]))

    def test_batch_two_dominates_one(self):
        bad = self.write("bad.txt", "nothing")
        missing = str(self.root / "nope.txt")
        self.assertEqual(main([bad, missing]), 2)
        self.assertEqual(main([self.write("ok.txt", GOOD), bad]), 1)
        self.assertEqual(main([self.write("ok2.txt", GOOD)]), 0)

    def test_cli_no_input_echo(self):
        secret = "PLANTEDTOKENZZZ"
        bad = self.write("bad.txt", f"{secret} بلا إعلانات")
        proc = subprocess.run(
            [sys.executable, str(Path(__file__).parent / "sha_declaration_lint.py"),
             "--format", "json", bad],
            capture_output=True, text=True,
        )
        self.assertEqual(proc.returncode, 1)
        self.assertNotIn(secret, proc.stdout)
        self.assertIn("MISSING_SHA256", proc.stdout)


if __name__ == "__main__":
    unittest.main()
