import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from blocker_ageing_guard import check

FULL = ("- BLOCKED: مراجعة I-1، منذ 2026-12-28؛ "
        "owner: Muse 13؛ next: حكم مراجعة بالدليل\n")


class CheckTests(unittest.TestCase):
    def test_full_arabic_english_passes(self):
        self.assertEqual(check(FULL), [])

    def test_full_arabic_labels_pass(self):
        t = "- محظور: بوابة I-00، تاريخ أول ظهور: 2026-12-20؛ المالك: Leader؛ الخطوة التالية: القبول\n"
        self.assertEqual(check(t), [])

    def test_since_first_seen_labels_pass(self):
        for label in ("since 2026-12-01", "first_seen: 2026-12-01",
                      "first seen 2026-12-01", "أول ظهور: 2026-12-01"):
            t = f"- BLOCKED: x, {label}; owner: A; next: do it\n"
            self.assertEqual(check(t), [], label)

    def test_missing_date_planted(self):
        t = "- BLOCKED: x؛ owner: A؛ next: do it\n"
        self.assertEqual(check(t), ["BLOCKER_AGEING_MISSING_DATE line=1"])

    def test_bare_unlabelled_date_does_not_count(self):
        t = "- BLOCKED: x 2026-12-28؛ owner: A؛ next: do it\n"
        self.assertEqual(check(t), ["BLOCKER_AGEING_MISSING_DATE line=1"])

    def test_missing_owner_planted(self):
        t = "- BLOCKED: x، منذ 2026-12-28؛ next: do it\n"
        self.assertEqual(check(t), ["BLOCKER_AGEING_MISSING_OWNER line=1"])

    def test_missing_next_planted(self):
        t = "- BLOCKED: x، منذ 2026-12-28؛ owner: A\n"
        self.assertEqual(check(t), ["BLOCKER_AGEING_MISSING_NEXT line=1"])

    def test_negated_field_mentions_do_not_count(self):
        t = "- BLOCKED: بلا مالك وبلا خطوة تالية، منذ 2026-12-28\n"
        self.assertEqual(
            check(t),
            ["BLOCKER_AGEING_MISSING_OWNER line=1",
             "BLOCKER_AGEING_MISSING_NEXT line=1"])

    def test_empty_item_fails_all_three(self):
        self.assertEqual(len(check("- BLOCKED:\n")), 3)

    def test_invalid_calendar_date(self):
        t = "- BLOCKED: x، منذ 2026-02-30؛ owner: A؛ next: do it\n"
        self.assertEqual(
            check(t),
            ["BLOCKER_AGEING_INVALID_DATE token=2026-02-30 line=1"])

    def test_arabic_indic_digits_date(self):
        t = "- BLOCKED: x، منذ ٢٠٢٦-١٢-٢٨؛ owner: A؛ next: do it\n"
        self.assertEqual(check(t), [])

    def test_placeholder_owner_and_next_fail(self):
        t = "- BLOCKED: x، منذ 2026-12-28؛ owner: TBD؛ next: غير معروف\n"
        self.assertEqual(
            check(t),
            ["BLOCKER_AGEING_MISSING_OWNER line=1",
             "BLOCKER_AGEING_MISSING_NEXT line=1"])

    def test_none_declaration_passes(self):
        self.assertEqual(check("- BLOCKED: لا عائق مسمى لهذه الشريحة.\n"), [])
        self.assertEqual(check("- BLOCKED: none\n"), [])

    def test_no_blocked_item_passes(self):
        self.assertEqual(check("نبضة عادية بلا عوائق.\n"), [])
        self.assertEqual(check(""), [])

    def test_not_done_yet_not_checked(self):
        self.assertEqual(check("- NOT DONE YET: ربط إنتاجي لاحقًا\n"), [])

    def test_wrapped_continuation_counts(self):
        t = ("- BLOCKED: مراجعة طويلة\n"
             "  منذ 2026-12-28؛ owner: Muse 5؛\n"
             "  next: حكم بالدليل\n")
        self.assertEqual(check(t), [])

    def test_fields_in_next_bullet_do_not_leak(self):
        t = ("- BLOCKED: x\n"
             "- منذ 2026-12-28؛ owner: A؛ next: do it\n")
        self.assertEqual(len(check(t)), 3)

    def test_second_item_checked_independently(self):
        t = FULL + "- BLOCKED: y؛ owner: B؛ next: go\n"
        self.assertEqual(check(t), ["BLOCKER_AGEING_MISSING_DATE line=2"])

    def test_hidden_in_fence_quote_code_comment(self):
        for t in ("```\n- BLOCKED: x\n```\n",
                  "> - BLOCKED: x\n",
                  "`- BLOCKED: x`\n",
                  "<!-- - BLOCKED: x -->\n"):
            self.assertEqual(check(t), [], t)

    def test_unclosed_fence_hides_nothing(self):
        t = "```\n- BLOCKED: x\n"
        self.assertEqual(len(check(t)), 3)

    def test_unblocker_arabic_owner(self):
        t = "- BLOCKED: x، منذ 2026-12-28، يفكّه Leader؛ الخطوة التالية: القبول\n"
        self.assertEqual(check(t), [])

    def test_r1_negated_placeholder_values_fail(self):
        t = "- BLOCKED: x، منذ 2026-12-28؛ owner: بلا مالك؛ next: review\n"
        self.assertEqual(check(t), ["BLOCKER_AGEING_MISSING_OWNER line=1"])
        t = "- BLOCKED: x، منذ 2026-12-28؛ owner: A؛ next: بلا خطوة تالية\n"
        self.assertEqual(check(t), ["BLOCKER_AGEING_MISSING_NEXT line=1"])
        for v in ("دون مالك", "لا مالك بعد", "بلا مالك حاليًا", "no owner",
                  "unassigned"):
            t = f"- BLOCKED: x، منذ 2026-12-28؛ owner: {v}؛ next: go\n"
            self.assertEqual(
                check(t), ["BLOCKER_AGEING_MISSING_OWNER line=1"], v)
        for v in ("دون خطوة", "لا خطوة تالية", "no next step"):
            t = f"- BLOCKED: x، منذ 2026-12-28؛ owner: A؛ next: {v}\n"
            self.assertEqual(
                check(t), ["BLOCKER_AGEING_MISSING_NEXT line=1"], v)

    def test_r1_value_cut_at_next_field_label(self):
        t = "- BLOCKED: x، منذ 2026-12-28؛ owner: TBD next: review\n"
        self.assertEqual(check(t), ["BLOCKER_AGEING_MISSING_OWNER line=1"])
        t = "- BLOCKED: x، منذ 2026-12-28؛ next: TBD owner: A\n"
        self.assertEqual(check(t), ["BLOCKER_AGEING_MISSING_NEXT line=1"])
        t = "- BLOCKED: x، منذ 2026-12-28؛ owner: A next: review\n"
        self.assertEqual(check(t), [])

    def test_r1_none_prefix_with_real_blocker_fails(self):
        for t in ("- BLOCKED: none assigned yet, real blocker waiting\n",
                  "- BLOCKED: لا عائق معلن لكن البند محظور فعلا بلا حقول\n"):
            self.assertEqual(len(check(t)), 3, t)
        for t in ("- BLOCKED: none.\n", "- BLOCKED: no blockers\n",
                  "- BLOCKED: لا عائق.\n",
                  "- BLOCKED: لا عائق مسمى لهذه الشريحة.\n"):
            self.assertEqual(check(t), [], t)

    def test_placeholder_then_real_value_passes(self):
        t = ("- BLOCKED: x، منذ 2026-12-28؛ owner: TBD؛ "
             "owner: Muse 5؛ next: review\n")
        self.assertEqual(check(t), [])

    def test_bold_marker(self):
        t = "- **BLOCKED:** x، منذ 2026-12-28؛ owner: A؛ next: do it\n"
        self.assertEqual(check(t), [])


class CliTests(unittest.TestCase):
    def run_cli(self, *args):
        here = Path(__file__).parent
        return subprocess.run(
            [sys.executable, str(here / "blocker_ageing_guard.py"), *args],
            capture_output=True, text=True)

    def test_cli_clean_planted_missing(self):
        with tempfile.TemporaryDirectory() as td:
            clean = Path(td) / "clean.md"
            clean.write_text(FULL, encoding="utf-8")
            r = self.run_cli(str(clean))
            self.assertEqual((r.returncode, r.stdout.strip()),
                             (0, "OK blocker_ageing"))
            planted = Path(td) / "planted.md"
            planted.write_text("- BLOCKED: x؛ next: do it\n",
                               encoding="utf-8")
            r = self.run_cli(str(planted))
            self.assertEqual(r.returncode, 1)
            self.assertIn("MISSING_DATE", r.stdout)
            self.assertIn("MISSING_OWNER", r.stdout)
            r = self.run_cli(str(Path(td) / "absent.md"))
            self.assertEqual(r.returncode, 2)
            self.assertNotIn("Traceback", r.stderr)

    def test_cli_bad_utf8_and_usage(self):
        with tempfile.TemporaryDirectory() as td:
            bad = Path(td) / "bad.md"
            bad.write_bytes(b"\xff\xfe BLOCKED")
            r = self.run_cli(str(bad))
            self.assertEqual(r.returncode, 2)
            self.assertNotIn("Traceback", r.stderr)
        self.assertEqual(self.run_cli().returncode, 2)


if __name__ == "__main__":
    unittest.main()
