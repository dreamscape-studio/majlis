#!/usr/bin/env python3
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from not_tested_split_guard import check_text

CLEAN = """Delivery done.
NOT TESTED:
- BLOCKED: Leader acceptance and I-00 gate, since 2026-12-28
- NOT DONE YET: production wiring; owner: Muse 15; next: wire after I-00
— Muse 15, G1/15
"""


def codes(text):
    return [v["code"] for v in check_text(text)]


class SplitGuardTests(unittest.TestCase):
    def test_clean_bullets_pass(self):
        self.assertEqual(codes(CLEAN), [])

    def test_clean_inline_passes(self):
        t = "NOT TESTED: BLOCKED: review pending at Leader. NOT DONE YET: CI wiring; owner: Muse 15; next: add job\n"
        self.assertEqual(codes(t), [])

    def test_absent_section_fails(self):
        self.assertEqual(codes("all done, trust me\n"), ["MISSING_NOT_TESTED"])

    def test_empty_section_fails(self):
        self.assertEqual(codes("NOT TESTED:\n\n— Muse 15\n"), ["EMPTY_NOT_TESTED"])

    def test_unsplit_bullet_fails(self):
        t = "NOT TESTED:\n- merge and CI\n"
        self.assertEqual(codes(t), ["UNSPLIT_ITEM"])

    def test_unsplit_lead_before_marker_fails(self):
        t = "NOT TESTED: merge, BLOCKED: Leader gate pending\n"
        self.assertIn("UNSPLIT_ITEM", codes(t))

    def test_blocked_without_reason_fails(self):
        self.assertIn("BLOCKED_WITHOUT_NAMED_REASON", codes("NOT TESTED:\n- BLOCKED:\n"))

    def test_blocked_placeholder_reason_fails(self):
        self.assertIn("BLOCKED_WITHOUT_NAMED_REASON", codes("NOT TESTED:\n- BLOCKED: TBD\n"))
        self.assertIn("BLOCKED_WITHOUT_NAMED_REASON", codes("NOT TESTED:\n- BLOCKED: غير معروف\n"))

    def test_blocked_single_word_reason_fails(self):
        self.assertIn("BLOCKED_WITHOUT_NAMED_REASON", codes("NOT TESTED:\n- BLOCKED: review\n"))

    def test_not_done_yet_without_owner_fails(self):
        t = "NOT TESTED:\n- NOT DONE YET: wiring; next: do it\n"
        self.assertEqual(codes(t), ["NOT_DONE_YET_WITHOUT_OWNER"])

    def test_not_done_yet_without_next_fails(self):
        t = "NOT TESTED:\n- NOT DONE YET: wiring; owner: Muse 15\n"
        self.assertEqual(codes(t), ["NOT_DONE_YET_WITHOUT_NEXT"])

    def test_not_done_yet_placeholder_owner_fails(self):
        t = "NOT TESTED:\n- NOT DONE YET: wiring; owner: TBD; next: do it later\n"
        self.assertIn("NOT_DONE_YET_WITHOUT_OWNER", codes(t))

    def test_not_done_yet_placeholder_next_fails(self):
        t = "NOT TESTED:\n- NOT DONE YET: wiring; owner: Muse 15; next: unknown\n"
        self.assertIn("NOT_DONE_YET_WITHOUT_NEXT", codes(t))

    def test_arabic_owner_next_pass(self):
        t = "NOT TESTED:\n- NOT DONE YET: الربط الإنتاجي؛ مالك: Muse 15؛ الخطوة التالية: الربط بعد I-00\n"
        self.assertEqual(codes(t), [])

    def test_hidden_in_fence_does_not_count(self):
        t = "```\nNOT TESTED:\n- BLOCKED: Leader gate pending\n```\n"
        self.assertEqual(codes(t), ["MISSING_NOT_TESTED"])

    def test_hidden_in_unclosed_fence_does_not_count(self):
        t = "```\nNOT TESTED:\n- BLOCKED: Leader gate pending\n"
        self.assertEqual(codes(t), ["MISSING_NOT_TESTED"])

    def test_hidden_in_blockquote_does_not_count(self):
        t = "> NOT TESTED:\n> - BLOCKED: Leader gate pending\n"
        self.assertEqual(codes(t), ["MISSING_NOT_TESTED"])

    def test_hidden_in_html_comment_does_not_count(self):
        t = "<!-- NOT TESTED:\n- BLOCKED: Leader gate pending -->\n"
        self.assertEqual(codes(t), ["MISSING_NOT_TESTED"])

    def test_hidden_in_unclosed_comment_does_not_count(self):
        t = "<!-- NOT TESTED:\n- BLOCKED: Leader gate pending\n"
        self.assertEqual(codes(t), ["MISSING_NOT_TESTED"])

    def test_hidden_in_inline_code_does_not_count(self):
        t = "`NOT TESTED: BLOCKED: Leader gate pending`\n"
        self.assertEqual(codes(t), ["MISSING_NOT_TESTED"])

    def test_bold_and_bullet_header_pass(self):
        t = "- **NOT TESTED:** BLOCKED: Leader gate pending\n"
        self.assertEqual(codes(t), [])

    def test_section_stops_at_signature(self):
        t = CLEAN + "trailing prose without classification\n"
        self.assertEqual(codes(t), [])

    def test_mixed_good_and_bad_reports_bad(self):
        t = "NOT TESTED:\n- BLOCKED: Leader gate pending\n- CI\n"
        self.assertEqual(codes(t), ["UNSPLIT_ITEM"])

    def test_cli_exit_codes(self):
        guard = Path(__file__).parent / "not_tested_split_guard.py"
        with tempfile.TemporaryDirectory() as d:
            clean = Path(d) / "clean.md"; clean.write_text(CLEAN, encoding="utf-8")
            bad = Path(d) / "bad.md"; bad.write_text("NOT TESTED:\n- CI\n", encoding="utf-8")
            self.assertEqual(subprocess.run([sys.executable, str(guard), str(clean)]).returncode, 0)
            self.assertEqual(subprocess.run([sys.executable, str(guard), str(bad)]).returncode, 1)
            self.assertEqual(subprocess.run([sys.executable, str(guard), str(Path(d) / "nope.md")]).returncode, 2)
            self.assertEqual(subprocess.run([sys.executable, str(guard)]).returncode, 2)


if __name__ == "__main__":
    unittest.main()
