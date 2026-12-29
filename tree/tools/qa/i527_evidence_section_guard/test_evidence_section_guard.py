import unittest
from evidence_section_guard import check

CLEAN = """# Delivery

## Evidence
- `python3 -m unittest -v` -> 10 tests, OK (exit 0)
- `python3 guard.py samples/clean.md` -> `[]`, exit 0

NOT TESTED:
- BLOCKED: review; owner: Leader; next: accept
"""

def codes(text):
    return [f["code"] for f in check(text)]

class EvidenceSectionGuard(unittest.TestCase):
    def test_clean_passes(self):
        self.assertEqual(codes(CLEAN), [])
    def test_arabic_clean_passes(self):
        t = "# تسليم\n\n## الدليل\n- `python3 -m unittest` ← اختبارات 10/10، خروج 0\n"
        # arrow form below is the checkable result
        t = "# تسليم\n\n## الدليل\n- `python3 -m unittest` -> اختبارات 10/10، خروج 0\n"
        self.assertEqual(codes(t), [])
    def test_label_section_passes(self):
        self.assertEqual(codes("Evidence: `pytest -q` -> 5/5 passed\n"), [])
    def test_commands_and_results_heading_passes(self):
        self.assertEqual(codes("## Commands and exact results\n- `sha256sum -c MANIFEST.sha256` -> 6/6 OK\n"), [])
    def test_missing_section_fails(self):
        self.assertEqual(codes("# Delivery\nAll done, trust me.\n"), ["MISSING_EVIDENCE_SECTION"])
    def test_command_outside_section_does_not_count(self):
        self.assertIn("MISSING_EVIDENCE_SECTION", codes("`python3 x.py` -> exit 0\n"))
    def test_empty_section_fails(self):
        c = codes("## Evidence\n\n## Next\n")
        self.assertIn("EMPTY_EVIDENCE_SECTION", c); self.assertIn("MISSING_COMMAND", c); self.assertIn("MISSING_RESULT", c)
    def test_command_without_result_fails(self):
        self.assertEqual(codes("## Evidence\n- `python3 -m unittest`\n"), ["MISSING_RESULT"])
    def test_result_without_command_fails(self):
        self.assertEqual(codes("## Evidence\n- everything passed, exit 0\n"), ["MISSING_COMMAND"])
    def test_vague_evidence_fails_both(self):
        c = codes("## Evidence\n- tested manually, looks good\n")
        self.assertIn("MISSING_COMMAND", c); self.assertIn("MISSING_RESULT", c)
    def test_fenced_evidence_only_fails(self):
        c = codes("## Evidence\n```\npython3 -m unittest -> exit 0\n```\n")
        self.assertIn("EMPTY_EVIDENCE_SECTION", c)
    def test_fenced_heading_does_not_count(self):
        self.assertEqual(codes("```\n## Evidence\npython3 x -> exit 0\n```\n"), ["MISSING_EVIDENCE_SECTION"])
    def test_four_backtick_fence_not_closed_by_three(self):
        c = codes("## Evidence\n````\n```\npython3 x -> exit 0\n````\n")
        self.assertIn("EMPTY_EVIDENCE_SECTION", c)
    def test_tilde_does_not_close_backtick_fence(self):
        c = codes("## Evidence\n```\n~~~\npython3 x -> exit 0\n```\n")
        self.assertIn("EMPTY_EVIDENCE_SECTION", c)
    def test_blockquote_evidence_only_fails(self):
        self.assertIn("EMPTY_EVIDENCE_SECTION", codes("## Evidence\n> `python3 x` -> exit 0\n"))
    def test_comment_evidence_only_fails(self):
        self.assertIn("EMPTY_EVIDENCE_SECTION", codes("## Evidence\n<!-- `python3 x` -> exit 0 -->\n"))
    def test_multiline_comment_evidence_only_fails(self):
        self.assertIn("EMPTY_EVIDENCE_SECTION", codes("## Evidence\n<!--\n`python3 x` -> exit 0\n-->\n"))
    def test_indented_evidence_only_fails(self):
        self.assertIn("EMPTY_EVIDENCE_SECTION", codes("## Evidence\n    python3 x -> exit 0\n"))
    def test_placeholder_fails(self):
        c = codes("## Evidence\n- TBD\n")
        self.assertIn("PLACEHOLDER_EVIDENCE", c); self.assertIn("MISSING_COMMAND", c)
    def test_future_evidence_does_not_count(self):
        c = codes("## Evidence\n- will run `python3 -m unittest`, exit 0 expected\n")
        self.assertIn("MISSING_COMMAND", c); self.assertIn("MISSING_RESULT", c)
    def test_arabic_future_does_not_count(self):
        c = codes("## الدليل\n- سيتم تشغيل `python3 -m unittest` خروج 0\n")
        self.assertIn("MISSING_COMMAND", c)
    def test_second_empty_section_fails(self):
        c = codes(CLEAN + "\n## Evidence\n- TBD\n")
        self.assertIn("PLACEHOLDER_EVIDENCE", c)
    def test_not_tested_ends_section(self):
        c = codes("## Evidence\n- `python3 x`\nNOT TESTED:\n- exit 0 in prose\n")
        self.assertIn("MISSING_RESULT", c)
    def test_command_label_counts(self):
        self.assertEqual(codes("## Evidence\n- command: ./run-checks.sh; result: exit 0\n"), [])
    def test_bare_tool_name_is_not_a_command(self):
        c = codes("## Evidence\n- I ran python yesterday; result: good\n")
        self.assertIn("MISSING_COMMAND", c); self.assertIn("MISSING_RESULT", c)
    def test_vague_arrow_is_not_a_result(self):
        self.assertIn("MISSING_RESULT", codes("## Evidence\n- `python3 x.py` -> done\n"))
    def test_result_fraction_counts(self):
        self.assertEqual(codes("## Evidence\n- `pytest -q` 12/12\n"), [])

if __name__ == "__main__":
    unittest.main()
