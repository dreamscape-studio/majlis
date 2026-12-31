#!/usr/bin/env python3
"""Planted tests for check_no_signing_secrets.py (2026-12-30 fix).

Builds a fake repo in the actual Majlis layout (root .gitignore +
tree/app/.gitignore + tree/) in a temp dir. Clean copy must PASS;
every planted key format must FAIL; a missing gitignore pattern must
FAIL; key files OUTSIDE tree/ (toolchains/) must not false-positive.
Run: python3 -m unittest test_check_no_signing_secrets -v
"""
import os
import pathlib
import subprocess
import sys
import tempfile
import unittest

HERE = pathlib.Path(__file__).resolve().parent
CHECKER = HERE / "check_no_signing_secrets.py"
sys.path.insert(0, str(HERE))
import check_no_signing_secrets as gate  # noqa: E402

PLANTED = [
    "release.pem", "release.key", "cert.cer", "upload.jks",
    "upload.keystore", "cert.p12", "cert.pfx", "cert.der",
    "profile.mobileprovision", "AuthKey_ABCD1234.p8", "key.p8",
    "key.properties", "keystore.properties", "signing.properties",
    "google-services.json", "GoogleService-Info.plist",
    "UPPER.PEM",  # case-insensitive suffix
]


def make_repo(root, gitignore_lines=None):
    root = pathlib.Path(root)
    (root / "tree" / "app").mkdir(parents=True)
    lines = gitignore_lines
    if lines is None:
        lines = gate.REQUIRED_GITIGNORE
    text = "\n".join(lines) + "\n"
    (root / ".gitignore").write_text(text)
    (root / "tree" / "app" / ".gitignore").write_text(text)
    (root / "tree" / "app" / "main.dart").write_text("void main() {}\n")
    return root


def run(root):
    return subprocess.run([sys.executable, str(CHECKER), str(root)],
                          capture_output=True, text=True)


class GateTest(unittest.TestCase):
    def test_clean_tree_copy_passes(self):
        with tempfile.TemporaryDirectory() as td:
            r = run(make_repo(td))
            self.assertEqual(r.returncode, 0, r.stdout)
            self.assertIn("PASS", r.stdout)

    def test_each_planted_format_fails(self):
        for name in PLANTED:
            with self.subTest(name=name), \
                    tempfile.TemporaryDirectory() as td:
                root = make_repo(td)
                (root / "tree" / "app" / name).write_text("planted\n")
                r = run(root)
                self.assertEqual(r.returncode, 1, r.stdout)
                self.assertIn(name, r.stdout)

    def test_missing_gitignore_pattern_fails(self):
        for dropped in gate.REQUIRED_GITIGNORE:
            with self.subTest(dropped=dropped), \
                    tempfile.TemporaryDirectory() as td:
                lines = [p for p in gate.REQUIRED_GITIGNORE
                         if p != dropped]
                r = run(make_repo(td, lines))
                self.assertEqual(r.returncode, 1, r.stdout)
                self.assertIn(dropped, r.stdout)

    def test_substring_pattern_does_not_count(self):
        with tempfile.TemporaryDirectory() as td:
            lines = ["# " + p for p in gate.REQUIRED_GITIGNORE]
            r = run(make_repo(td, lines))
            self.assertEqual(r.returncode, 1, r.stdout)

    def test_outside_tree_ignored(self):
        with tempfile.TemporaryDirectory() as td:
            root = make_repo(td)
            tc = root / "toolchains" / "ring"
            tc.mkdir(parents=True)
            (tc / "test.key").write_text("third-party\n")
            (tc / "debug.keystore").write_text("third-party\n")
            r = run(root)
            self.assertEqual(r.returncode, 0, r.stdout)

    def test_example_template_allowed(self):
        with tempfile.TemporaryDirectory() as td:
            root = make_repo(td)
            (root / "tree" / "app" / "key.properties.example") \
                .write_text("template\n")
            r = run(root)
            self.assertEqual(r.returncode, 0, r.stdout)

    def test_missing_tree_fails_closed(self):
        with tempfile.TemporaryDirectory() as td:
            r = run(td)
            self.assertEqual(r.returncode, 1, r.stdout)

    def test_template_matches_required_list(self):
        tmpl = (HERE / "templates" / "gitignore-signing.txt") \
            .read_text().splitlines()
        patterns = [ln.strip() for ln in tmpl
                    if ln.strip() and not ln.strip().startswith("#")]
        self.assertEqual(sorted(patterns),
                         sorted(gate.REQUIRED_GITIGNORE))


if __name__ == "__main__":
    unittest.main()
