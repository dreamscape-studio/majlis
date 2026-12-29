#!/usr/bin/env python3
"""Tests for secret_scan_guard. Every planted value is synthetic and fake."""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
GUARD = HERE / "secret_scan_guard.py"
sys.path.insert(0, str(HERE))
from secret_scan_guard import scan_line  # noqa: E402


def run(target: Path) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(GUARD), str(target)],
        capture_output=True, text=True, timeout=60,
    )


class ScanLineTests(unittest.TestCase):
    def test_provider_shapes(self):
        cases = {
            "PRIVATE_KEY_HEADER": "-----BEGIN " + "PRIVATE KEY-----",
            "AWS_ACCESS_KEY_ID": "key = 'AKIA" + "EXAMPLE123456789" + "'",
            "GITHUB_TOKEN": "t = 'ghp_" + "A" * 36 + "'",
            "SLACK_TOKEN": "t = 'xoxb-" + "1234567890abcd" + "'",
            "GOOGLE_API_KEY": "k = 'AIza" + "B" * 35 + "'",
            "OPENAI_STYLE_KEY": "k = 'sk-" + "C" * 24 + "'",
            "JWT": "h = 'eyJ" + "a" * 9 + "." + "b" * 9 + "." + "c" * 9 + "'",
            "BEARER_TOKEN": "Authorization: Bearer " + "D" * 20,
            "URL_CREDENTIAL": "db = 'postgres://user:planted-pass@host/db'",
        }
        for code, line in cases.items():
            with self.subTest(code=code):
                self.assertIn(code, scan_line(line))

    def test_generic_assignment(self):
        self.assertIn(
            "HARDCODED_SECRET_ASSIGNMENT",
            scan_line('api_key = "planted-secret-value-987654"'),
        )
        self.assertIn(
            "HARDCODED_SECRET_ASSIGNMENT",
            scan_line("password: 'planted-password-123'"),
        )

    def test_placeholders_and_env_refs_pass(self):
        clean = [
            'api_key = "YOUR_API_KEY_HERE"',
            'api_key = "placeholder-value"',
            'secret = "changeme-please"',
            'api_key = "${API_KEY}"',
            'api_key = "<your-key>"',
            'api_key = os.environ["API_KEY"]',
            "token = process.env.API_TOKEN",
            'password = "short"',
            'username = "planted-secret-value-987654"',
        ]
        for line in clean:
            with self.subTest(line=line):
                self.assertEqual([], scan_line(line))


class TreeTests(unittest.TestCase):
    def test_clean_sample_passes(self):
        result = run(HERE / "clean_sample.txt")
        self.assertEqual(0, result.returncode, result.stdout + result.stderr)
        self.assertIn("findings=0", result.stdout)

    def test_planted_sample_fails_without_leaking_values(self):
        result = run(HERE / "planted_sample.txt")
        self.assertEqual(1, result.returncode, result.stdout + result.stderr)
        for code in ("AWS_ACCESS_KEY_ID", "HARDCODED_SECRET_ASSIGNMENT",
                     "PRIVATE_KEY_HEADER", "BEARER_TOKEN"):
            self.assertIn(code, result.stdout)
        self.assertNotIn("planted-secret-value-987654", result.stdout)
        self.assertNotIn("AKIAEXAMPLE123456789", result.stdout)

    def test_nested_tree_and_binary_skip(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "sub").mkdir()
            (root / "sub" / "ok.txt").write_text('api_key = "YOUR_API_KEY_HERE"\n')
            (root / "sub" / "bad.txt").write_text(
                'secret = "planted-secret-value-987654"\n')
            (root / "blob.bin").write_bytes(b"\x00\x01AKIA" + b"E" * 16)
            result = run(root)
            self.assertEqual(1, result.returncode, result.stdout)
            self.assertIn("bad.txt:1: HARDCODED_SECRET_ASSIGNMENT", result.stdout)
            self.assertIn("skipped=1", result.stdout)

    def test_missing_root_fails_closed(self):
        result = run(HERE / "does-not-exist-xyz")
        self.assertEqual(2, result.returncode)
        self.assertIn("INPUT_UNREADABLE", result.stderr)

    def test_usage_error_fails_closed(self):
        result = subprocess.run([sys.executable, str(GUARD)],
                                capture_output=True, text=True, timeout=60)
        self.assertEqual(2, result.returncode)


if __name__ == "__main__":
    unittest.main()
