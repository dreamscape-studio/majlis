import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LINT = ROOT / "delivery_report_lint.py"
SAMPLES = ROOT / "samples"
SHA = "0123456789abcdef" * 4
COMPLETE = (
    "- skill: pachat_group_work\n"
    "- evidence: tests run locally\n"
    f"- ZIP SHA-256 {SHA}\n"
    "- غير المقروء 0\n"
    "NOT TESTED: integration, merge\n"
)


def run(*paths):
    r = subprocess.run([sys.executable, str(LINT), *map(str, paths)],
                       capture_output=True, text=True)
    return r.returncode, [json.loads(l) for l in r.stdout.splitlines() if l.strip()]


class SampleTests(unittest.TestCase):
    def check(self, name, code, status, codes):
        rc, out = run(SAMPLES / name)
        self.assertEqual(rc, code, name)
        self.assertEqual(out[0]["status"], status, name)
        self.assertEqual(out[0]["codes"], codes, name)

    def test_complete(self):
        self.check("complete.md", 0, "ok", [])

    def test_complete_english_unread(self):
        self.check("complete-english-unread.md", 0, "ok", [])

    def test_missing_not_tested(self):
        self.check("missing-not-tested.md", 1, "findings", ["MISSING_NOT_TESTED"])

    def test_empty_not_tested(self):
        self.check("empty-not-tested.md", 1, "findings", ["EMPTY_NOT_TESTED"])

    def test_missing_sha256(self):
        self.check("missing-sha256.md", 1, "findings", ["MISSING_SHA256"])

    def test_short_sha256_malformed(self):
        self.check("short-sha256.md", 2, "malformed", ["MALFORMED_SHA256"])

    def test_sha256_63_hex_malformed(self):
        self.check("sha256-63-hex.md", 2, "malformed", ["MALFORMED_SHA256"])

    def test_sha256_65_hex_malformed(self):
        self.check("sha256-65-hex.md", 2, "malformed", ["MALFORMED_SHA256"])

    def test_missing_skill(self):
        self.check("missing-skill.md", 1, "findings", ["MISSING_SKILL"])

    def test_empty_evidence(self):
        self.check("empty-evidence.md", 1, "findings", ["EMPTY_EVIDENCE"])

    def test_missing_unread(self):
        self.check("missing-unread.md", 1, "findings", ["MISSING_UNREAD_COUNT"])

    def test_malformed_unread(self):
        self.check("malformed-unread.md", 2, "malformed", ["MALFORMED_UNREAD_COUNT"])


class InlineTests(unittest.TestCase):
    def lint(self, content, binary=False):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "report.md"
            if binary:
                p.write_bytes(content)
            else:
                p.write_text(content, encoding="utf-8")
            return run(p)

    def test_uppercase_sha_ok(self):
        rc, out = self.lint(COMPLETE.replace(SHA, SHA.upper()))
        self.assertEqual((rc, out[0]["codes"]), (0, []))

    def test_arabic_digits_unread_ok(self):
        rc, out = self.lint(COMPLETE.replace("غير المقروء 0", "غير المقروء ٠"))
        self.assertEqual((rc, out[0]["codes"]), (0, []))

    def test_negative_unread_malformed(self):
        rc, out = self.lint(COMPLETE.replace("غير المقروء 0", "unread: -1"))
        self.assertEqual(rc, 2)
        self.assertIn("MALFORMED_UNREAD_COUNT", out[0]["codes"])

    def test_missing_evidence_and_skill(self):
        text = COMPLETE.replace("- skill: pachat_group_work\n", "").replace(
            "- evidence: tests run locally\n", "")
        rc, out = self.lint(text)
        self.assertEqual(rc, 1)
        self.assertEqual(out[0]["codes"], ["MISSING_SKILL", "MISSING_EVIDENCE"])

    def test_empty_file_malformed(self):
        rc, out = self.lint("  \n")
        self.assertEqual((rc, out[0]["codes"]), (2, ["EMPTY_FILE"]))

    def test_binary_file_malformed(self):
        rc, out = self.lint(b"\x00\x01binary", binary=True)
        self.assertEqual((rc, out[0]["codes"]), (2, ["BINARY_FILE"]))

    def test_non_utf8_malformed(self):
        rc, out = self.lint(b"\xff\xfe report", binary=True)
        self.assertEqual((rc, out[0]["codes"]), (2, ["NOT_UTF8"]))

    def test_missing_file_malformed(self):
        rc, out = run(SAMPLES / "does-not-exist.md")
        self.assertEqual((rc, out[0]["codes"]), (2, ["UNREADABLE"]))

    def test_batch_malformed_dominates_findings(self):
        rc, out = run(SAMPLES / "missing-skill.md", SAMPLES / "short-sha256.md")
        self.assertEqual(rc, 2)
        self.assertEqual([o["status"] for o in out], ["findings", "malformed"])

    def test_batch_ok_and_findings(self):
        rc, out = run(SAMPLES / "complete.md", SAMPLES / "missing-unread.md")
        self.assertEqual(rc, 1)


if __name__ == "__main__":
    unittest.main()
