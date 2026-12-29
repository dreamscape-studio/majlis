#!/usr/bin/env python3
"""Tests for blocker_ageing_lint (I-505)."""
import os
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from blocker_ageing_lint import check_report  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
NO_REASON = "BLOCKER_AGEING_BLOCKED_WITHOUT_REASON"
NO_DATE = "BLOCKER_AGEING_BLOCKED_WITHOUT_FIRST_SEEN_DATE"
BAD_DATE = "BLOCKER_AGEING_BLOCKED_INVALID_FIRST_SEEN_DATE"
NO_OWNER = "BLOCKER_AGEING_NOT_DONE_WITHOUT_OWNER"
NO_NEXT = "BLOCKER_AGEING_NOT_DONE_WITHOUT_NEXT_STEP"


class BlockedTests(unittest.TestCase):
    def test_clean_arabic(self):
        self.assertEqual([], check_report(
            "- BLOCKED: مراجعة Muse 19 كغير منفذ، منذ 2026-12-28."))

    def test_clean_english_first_seen(self):
        self.assertEqual([], check_report(
            "BLOCKED: CI outage, first seen 2026-12-20."))

    def test_clean_parenthetical_date(self):
        self.assertEqual([], check_report(
            "BLOCKED (2026-12-20): waiting on review."))

    def test_clean_arabic_digits_and_month(self):
        self.assertEqual([], check_report(
            "BLOCKED: عطل CI، أول ظهور ٢٠ ديسمبر ٢٠٢٦."))
        self.assertEqual([], check_report(
            "BLOCKED: CI outage since 20 December 2026."))

    def test_no_reason_no_date(self):
        self.assertEqual([NO_DATE, NO_REASON], check_report("BLOCKED"))

    def test_date_only_no_reason(self):
        self.assertEqual([NO_REASON], check_report(
            "BLOCKED: since 2026-12-20."))

    def test_placeholder_reason(self):
        self.assertEqual([NO_REASON], check_report(
            "BLOCKED: TBD since 2026-12-20."))

    def test_reason_without_date(self):
        self.assertEqual([NO_DATE], check_report(
            "BLOCKED: مراجعة Muse 19 كغير منفذ."))

    def test_bare_deadline_date_is_not_first_seen(self):
        self.assertEqual([NO_DATE], check_report(
            "BLOCKED: CI outage, deadline 2026-12-30."))

    def test_invalid_calendar_date(self):
        self.assertEqual([BAD_DATE], check_report(
            "BLOCKED: CI outage since 2026-02-30."))

    def test_future_first_seen(self):
        self.assertEqual([BAD_DATE], check_report(
            "BLOCKED: CI outage since 2999-01-01."))

    def test_second_blocker_judged_separately(self):
        self.assertEqual([NO_DATE], check_report(
            "BLOCKED: CI outage since 2026-12-20.\n"
            "BLOCKED: review pending."))

    def test_date_in_next_bullet_does_not_discharge(self):
        self.assertEqual([NO_DATE], check_report(
            "- BLOCKED: CI outage.\n- since 2026-12-20 noted."))

    def test_date_after_not_tested_boundary(self):
        self.assertEqual([NO_DATE], check_report(
            "BLOCKED: CI outage. NOT TESTED: since 2026-12-20."))

    def test_hidden_marker_and_fields_ignored(self):
        self.assertEqual([], check_report(
            "```\nBLOCKED\n```\n`BLOCKED` <!-- BLOCKED -->\n"
            "> BLOCKED: quoted example"))
        self.assertEqual([NO_DATE], check_report(
            "BLOCKED: CI outage `since 2026-12-20`."))

    def test_none_and_negation_and_heading(self):
        self.assertEqual([], check_report(
            "BLOCKED: none.\nلا BLOCKED في هذا التسليم.\n"
            "## BLOCKED\n- لا شيء."))
        self.assertEqual([], check_report("لا عوائق في هذا التقرير."))


class NotDoneTests(unittest.TestCase):
    def test_clean_arabic(self):
        self.assertEqual([], check_report(
            "- NOT DONE YET: ربط CI؛ المالك: Muse 11؛ "
            "الخطوة التالية: تشغيل CI عند الدمج."))

    def test_clean_english(self):
        self.assertEqual([], check_report(
            "NOT DONE YET: production wiring; owner: Muse 11; "
            "next step: run CI at merge."))

    def test_clean_at_owner_and_sequence(self):
        self.assertEqual([], check_report(
            "NOT DONE YET: ربط CI عند Muse 19، ثم تشغيله عند الدمج."))

    def test_bare_item_fails_both(self):
        self.assertEqual([NO_NEXT, NO_OWNER], check_report(
            "NOT DONE YET: ربط إنتاجي وCI عند الدمج."))

    def test_circumstance_is_not_owner(self):
        self.assertEqual([NO_OWNER], check_report(
            "NOT DONE YET: ربط CI عند الدمج؛ الخطوة التالية: تشغيله."))

    def test_placeholder_owner_and_next(self):
        self.assertEqual([NO_NEXT, NO_OWNER], check_report(
            "NOT DONE YET: wiring; owner: TBD; next step: unknown."))

    def test_owner_without_next(self):
        self.assertEqual([NO_NEXT], check_report(
            "NOT DONE YET: wiring; owner: Muse 11."))

    def test_next_without_owner(self):
        self.assertEqual([NO_OWNER], check_report(
            "NOT DONE YET: wiring; next step: run CI."))

    def test_fields_in_next_bullet_do_not_discharge(self):
        self.assertEqual([NO_NEXT, NO_OWNER], check_report(
            "- NOT DONE YET: wiring.\n"
            "- owner: Muse 11; next step: run CI."))

    def test_subitems_under_empty_marker(self):
        self.assertEqual([], check_report(
            "NOT DONE YET:\n- wiring؛ المالك: Muse 11؛ "
            "الخطوة التالية: تشغيل CI."))


class CliTests(unittest.TestCase):
    def run_guard(self, *paths):
        return subprocess.run(
            [sys.executable, os.path.join(HERE, "blocker_ageing_lint.py"),
             *paths], capture_output=True, text=True)

    def test_clean_and_planted_files(self):
        clean = self.run_guard(os.path.join(HERE, "clean.txt"))
        self.assertEqual((0, "[]"), (clean.returncode, clean.stdout.strip()))
        planted = self.run_guard(os.path.join(HERE, "planted.txt"))
        self.assertEqual(1, planted.returncode)
        for code in (NO_REASON, NO_DATE, BAD_DATE, NO_OWNER, NO_NEXT):
            self.assertIn(code, planted.stdout)

    def test_missing_and_corrupt_and_no_input(self):
        missing = self.run_guard(os.path.join(HERE, "absent.txt"))
        self.assertEqual(2, missing.returncode)
        self.assertIn("INPUT_UNREADABLE", missing.stdout)
        self.assertNotIn("Traceback", missing.stderr)
        with tempfile.NamedTemporaryFile("wb", suffix=".txt",
                                         delete=False) as fh:
            fh.write(b"\xff\xfe BLOCKED")
            bad = fh.name
        try:
            corrupt = self.run_guard(bad)
            self.assertEqual(2, corrupt.returncode)
            self.assertNotIn("Traceback", corrupt.stderr)
        finally:
            os.unlink(bad)
        self.assertEqual(2, self.run_guard().returncode)


if __name__ == "__main__":
    unittest.main()
