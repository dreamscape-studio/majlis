#!/usr/bin/env python3
"""Tests for delivery_fields_lint (I-382). Run: python3 -m unittest -v"""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import delivery_fields_lint as lint  # noqa: E402

OK = "- skill: pachat_group_watch\n- evidence: tests 1/1\nNOT TESTED: merge\n"


def run_cli(*args):
    return subprocess.run(
        [sys.executable, str(HERE / "delivery_fields_lint.py"), *args],
        capture_output=True, text=True)


class CheckTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def write(self, name, data):
        p = self.dir / name
        p.write_bytes(data if isinstance(data, bytes) else data.encode())
        return p

    def test_ok(self):
        code, payload = lint.check(self.write("ok.md", OK))
        self.assertEqual(code, 0)
        self.assertEqual(payload["missing"], [])
        self.assertEqual(payload["present"],
                         {"skill": 1, "evidence": 2, "NOT TESTED": 3})

    def test_each_field_missing(self):
        cases = {
            "skill": "- evidence: x\nNOT TESTED: y\n",
            "evidence": "- skill: x\nNOT TESTED: y\n",
            "NOT TESTED": "- skill: x\n- evidence: y\n",
        }
        for field, text in cases.items():
            with self.subTest(field=field):
                code, payload = lint.check(self.write("r.md", text))
                self.assertEqual(code, 1)
                self.assertEqual(payload["missing"], [field])

    def test_all_missing(self):
        code, payload = lint.check(self.write("r.md", "تسليم بلا حقول\n"))
        self.assertEqual(code, 1)
        self.assertEqual(payload["missing"], list(lint.FIELDS))

    def test_prose_mention_does_not_count(self):
        text = ("the skill used and the evidence gathered; "
                "nothing was NOT TESTED here\n")
        code, payload = lint.check(self.write("r.md", text))
        self.assertEqual(code, 1)
        self.assertEqual(payload["missing"], list(lint.FIELDS))

    def test_empty_value_counts_missing(self):
        text = "- skill:\n- evidence: x\nNOT TESTED: y\n"
        code, payload = lint.check(self.write("r.md", text))
        self.assertEqual(code, 1)
        self.assertEqual(payload["missing"], ["skill"])

    def test_value_on_next_line(self):
        text = "- skill:\n  pachat_group_watch\n- evidence: x\nNOT TESTED: y\n"
        code, _ = lint.check(self.write("r.md", text))
        self.assertEqual(code, 0)

    def test_bold_and_case_insensitive_labels(self):
        text = "**Skill:** x\n**EVIDENCE:** y\nnot tested: z\n"
        code, _ = lint.check(self.write("r.md", text))
        self.assertEqual(code, 0)

    def test_missing_file_fails_closed(self):
        code, payload = lint.check(self.dir / "nope.md")
        self.assertEqual(code, 2)
        self.assertIn("error", payload)

    def test_empty_and_whitespace_fail_closed(self):
        for data in (b"", b"  \n\t\n"):
            code, _ = lint.check(self.write("r.md", data))
            self.assertEqual(code, 2)

    def test_non_utf8_fails_closed(self):
        code, payload = lint.check(self.write("r.md", b"skill: x\xff\xfe\n"))
        self.assertEqual(code, 2)
        self.assertIn("UTF-8", payload["error"])

    def test_directory_fails_closed(self):
        code, _ = lint.check(self.dir)
        self.assertEqual(code, 2)

    def test_cli_samples(self):
        ok = run_cli(str(HERE / "samples" / "report_ok.md"))
        self.assertEqual(ok.returncode, 0, ok.stdout + ok.stderr)
        bad = run_cli(str(HERE / "samples" / "report_missing_evidence.md"))
        self.assertEqual(bad.returncode, 1)
        self.assertIn("MISSING_FIELD evidence", bad.stdout)
        prose = run_cli(str(HERE / "samples" / "report_prose_only.md"))
        self.assertEqual(prose.returncode, 1)
        empty = run_cli(str(HERE / "samples" / "report_empty.md"))
        self.assertEqual(empty.returncode, 2)

    def test_cli_json(self):
        p = self.write("ok.md", OK)
        out = run_cli("--format", "json", str(p))
        self.assertEqual(out.returncode, 0)
        self.assertTrue(json.loads(out.stdout)["ok"])


if __name__ == "__main__":
    unittest.main()
