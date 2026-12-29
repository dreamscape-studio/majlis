import json
import subprocess
import sys
import unittest

from task_field_lint import InvalidInput, lint

COMPLETE_MD = """# Tasks
## I-361 task field lint
- skill: fail-closed QA guard
- project: DreamScape Studio / Majlis
- evidence: unittest 11/11
- NOT TESTED: real TASK-LIST.md at merge
"""
MISSING_MD = """## I-362 something
- skill: guard
- evidence: tests
"""
COMPLETE_JSON = json.dumps([{"id": "I-361", "skill": "guard", "project": "Majlis",
                             "evidence": "11/11", "not_tested": "merge"}])


class LintTests(unittest.TestCase):
    def test_complete_markdown(self):
        self.assertEqual(lint(COMPLETE_MD), [{"task": "I-361", "missing": []}])

    def test_missing_fields_markdown(self):
        self.assertEqual(lint(MISSING_MD)[0]["missing"], ["project", "not_tested"])

    def test_arabic_fields(self):
        md = "## I-363 x\nالمهارة: حارس\nالمشروع: مجلس\nالدليل: اختبارات\nNOT TESTED: الدمج\n"
        self.assertEqual(lint(md)[0]["missing"], [])

    def test_complete_json(self):
        self.assertEqual(lint(COMPLETE_JSON)[0]["missing"], [])

    def test_json_empty_field_counts_missing(self):
        bad = json.dumps([{"id": "I-1", "skill": " ", "project": "p",
                           "evidence": "e", "not_tested": "n"}])
        self.assertEqual(lint(bad)[0]["missing"], ["skill"])

    def test_json_tasks_wrapper(self):
        wrapped = json.dumps({"tasks": json.loads(COMPLETE_JSON)})
        self.assertEqual(lint(wrapped)[0]["missing"], [])

    def test_empty_rejected(self):
        with self.assertRaises(InvalidInput):
            lint("   \n")

    def test_no_tasks_rejected(self):
        with self.assertRaises(InvalidInput):
            lint("# Notes\nnothing here\n")

    def test_malformed_json_rejected(self):
        with self.assertRaises(InvalidInput):
            lint("[{bad")

    def test_empty_json_list_rejected(self):
        with self.assertRaises(InvalidInput):
            lint("[]")

    def test_cli_exit_codes(self):
        for raw, code in ((COMPLETE_MD, 0), (MISSING_MD, 1), ("", 2)):
            r = subprocess.run([sys.executable, "task_field_lint.py", "-"],
                               input=raw, capture_output=True, text=True)
            self.assertEqual(r.returncode, code, raw)


if __name__ == "__main__":
    unittest.main()
