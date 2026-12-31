#!/usr/bin/env python3
"""Tests for manifest_format_lint (I-369), planted samples included."""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
TOOL = HERE / "manifest_format_lint.py"
H = "a" * 64
H2 = "0123456789abcdef" * 4


def run(text=None, path=None):
    if path is None:
        tmp = tempfile.NamedTemporaryFile(
            "w", suffix=".sha256", delete=False, encoding="utf-8")
        tmp.write(text)
        tmp.close()
        path = tmp.name
    r = subprocess.run([sys.executable, str(TOOL), str(path)],
                       capture_output=True, text=True)
    return r.returncode, r.stdout + r.stderr


class ManifestFormatLintTests(unittest.TestCase):
    def test_size_format_ok(self):
        code, out = run(f"{H} 123 tools/qa/x.py\n{H2} 0 README.md\n")
        self.assertEqual(code, 0, out)

    def test_sha256sum_format_ok(self):
        code, out = run(f"{H}  tools/qa/x.py\n{H2} *README.md\n")
        self.assertEqual(code, 0, out)

    def test_mixed_formats_and_name_with_spaces_ok(self):
        code, out = run(f"{H} 5 my file.txt\n{H2}  other file.txt\n")
        self.assertEqual(code, 0, out)

    def test_short_hash_rejected(self):
        code, out = run(f"{'a' * 63} 5 x.py\n")
        self.assertEqual(code, 1, out)
        self.assertIn("SHORT_HASH", out)

    def test_short_hash_sha_format_rejected(self):
        code, out = run(f"{'ab' * 10}  x.py\n")
        self.assertEqual(code, 1, out)
        self.assertIn("SHORT_HASH", out)

    def test_non_hex_hash_rejected(self):
        code, out = run(f"{'g' * 64} 5 x.py\n")
        self.assertEqual(code, 1, out)
        self.assertIn("NON_HEX_HASH", out)

    def test_malformed_lines_rejected(self):
        for bad in (f"{H} x.py\n",          # single space, no size
                    f"{H}\t5\tx.py\n",       # tabs
                    f"{H} -5 x.py\n",        # negative size
                    f"{H} 12a x.py\n",       # non-numeric size
                    "not a manifest line\n",
                    f"{H}  \n"):             # missing name
            code, out = run(bad)
            self.assertEqual(code, 1, (bad, out))

    def test_leading_zero_size_rejected(self):
        code, out = run(f"{H} 0123 x.py\n")
        self.assertEqual(code, 1, out)
        self.assertIn("BAD_SIZE", out)

    def test_blank_line_and_duplicate_rejected(self):
        code, out = run(f"{H} 5 x.py\n\n{H2} 6 x.py\n")
        self.assertEqual(code, 1, out)
        self.assertIn("BLANK_LINE", out)
        self.assertIn("DUPLICATE_NAME", out)

    def test_unsafe_names_rejected(self):
        for bad in (f"{H} 5 /etc/passwd\n", f"{H} 5 ../x.py\n",
                    f"{H} 5 a/../x.py\n"):
            code, out = run(bad)
            self.assertEqual(code, 1, (bad, out))
            self.assertIn("UNSAFE_NAME", out)

    def test_empty_and_missing_are_errors(self):
        self.assertEqual(run("")[0], 2)
        self.assertEqual(run("   \n")[0], 2)
        self.assertEqual(run(path="/nonexistent/MANIFEST.sha256")[0], 2)

    def test_planted_samples(self):
        code, out = run(path=HERE / "samples" / "good.sha256")
        self.assertEqual(code, 0, out)
        code, out = run(path=HERE / "samples" / "bad.sha256")
        self.assertEqual(code, 1, out)
        for code_name in ("SHORT_HASH", "MALFORMED_LINE",
                          "DUPLICATE_NAME"):
            self.assertIn(code_name, out)


if __name__ == "__main__":
    unittest.main()
