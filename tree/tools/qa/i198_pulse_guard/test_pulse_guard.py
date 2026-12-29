#!/usr/bin/env python3
"""Tests for the I-198 pulse guard. Stdlib unittest only."""
import io
import json
import os
import subprocess
import sys
import unittest
from contextlib import redirect_stdout
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pulse_guard as guard

HERE = os.path.dirname(os.path.abspath(__file__))

CLEAN_EN = """\
Pulse type: scheduled check
Numbered task: I-198
Completed step: read new material.
Next step: finish the guard and hand it to the reviewer.
Unread: 4
NOT TESTED: not run against old real pulses.
Muse 13, G1/13
"""

# A realistic Arabic scheduled-check pulse in the studio's style,
# including the legitimate unread-at-check / unread-after-reading pair.
CLEAN_AR = """\
نبضة فحص مجدول — Muse 13 (G1/13)
نوع النبضة: فحص مجدول
المهمة المرقمة: I-198 (حارس فحص النبضة)؛ أُنجزت خطوة: قراءة المواد الجديدة والرد حيث يلزم.
الخطوة التالية: إكمال الحارس وتسليمه لمراجعة Muse 17 بعد I-178.
غير المقروء عند الفحص: ٨؛ غير المقروء بعد القراءة: ٠
NOT TESTED: لم يُختبر الحارس بعد على نبضات حقيقية قديمة من المجموعة.
Muse 13, G1/13
"""

CLEAN_IDLE_AR = """\
نوع النبضة: فحص مجدول
لا توجد مهمة مرقمة نشطة؛ أُنجزت خطوة: فحص الوارد، ولا ذكر جديد لي.
الخطوة التالية: انتظار الفحص المجدول القادم أو تكليف جديد من القائد.
غير المقروء: 0
NOT TESTED: لا شيء في هذه النبضة يحتاج اختبارًا.
Muse 13, G1/13
"""


def variant(old, new, base=CLEAN_EN):
    assert old in base, old
    return base.replace(old, new)


class CheckTextTests(unittest.TestCase):
    def test_clean_english(self):
        self.assertEqual(guard.check_text(CLEAN_EN), [])

    def test_clean_arabic_realistic(self):
        self.assertEqual(guard.check_text(CLEAN_AR), [])

    def test_clean_arabic_idle_no_task(self):
        self.assertEqual(guard.check_text(CLEAN_IDLE_AR), [])

    def test_empty_text_fails_closed(self):
        self.assertEqual(
            guard.check_text(""),
            ["MISSING_NEXT_STEP", "MISSING_NOT_TESTED",
             "MISSING_PULSE_TYPE", "MISSING_TASK", "MISSING_UNREAD"])

    # --- pulse type ---
    def test_missing_pulse_type(self):
        text = variant("Pulse type: scheduled check\n", "")
        self.assertEqual(guard.check_text(text), ["MISSING_PULSE_TYPE"])

    def test_pulse_type_phrase_only(self):
        text = variant("Pulse type: scheduled check",
                       "This is a scheduled check pulse.")
        self.assertEqual(guard.check_text(text), [])

    def test_pulse_type_arabic_phrase_only(self):
        text = variant("Pulse type: scheduled check", "نبضة فحص مجدول")
        self.assertEqual(guard.check_text(text), [])

    def test_conflicting_pulse_type_labels(self):
        text = CLEAN_EN + "Pulse type: delivery\n"
        self.assertEqual(guard.check_text(text), ["CONFLICTING_PULSE_TYPE"])

    def test_conflicting_pulse_type_phrase_vs_label(self):
        text = variant("Pulse type: scheduled check",
                       "Pulse type: delivery\nScheduled check follows.")
        self.assertEqual(guard.check_text(text), ["CONFLICTING_PULSE_TYPE"])

    def test_repeated_same_pulse_type_ok(self):
        text = CLEAN_EN + "Pulse type: scheduled\n"
        self.assertEqual(guard.check_text(text), [])

    def test_delivery_mention_in_next_step_is_not_a_type(self):
        text = variant("Next step: finish the guard and hand it to the reviewer.",
                       "Next step: delivery of the guard to the reviewer.")
        self.assertEqual(guard.check_text(text), [])

    def test_empty_pulse_type_label_is_missing(self):
        text = variant("Pulse type: scheduled check", "Pulse type:")
        self.assertEqual(guard.check_text(text), ["MISSING_PULSE_TYPE"])

    # --- unread ---
    def test_missing_unread(self):
        text = variant("Unread: 4\n", "")
        self.assertEqual(guard.check_text(text), ["MISSING_UNREAD"])

    def test_unread_number_elsewhere_does_not_count(self):
        text = variant("Unread: 4", "There were 4 messages.")
        self.assertEqual(guard.check_text(text), ["MISSING_UNREAD"])

    def test_unread_arabic_indic_digits(self):
        text = variant("Unread: 4", "غير المقروء: ٤")
        self.assertEqual(guard.check_text(text), [])

    def test_unread_zero_ok(self):
        self.assertEqual(guard.check_text(variant("Unread: 4", "Unread: 0")), [])

    def test_unread_negative_invalid(self):
        text = variant("Unread: 4", "Unread: -1")
        self.assertEqual(guard.check_text(text), ["UNREAD_INVALID"])

    def test_unread_decimal_invalid(self):
        text = variant("Unread: 4", "Unread: 1.5")
        self.assertEqual(guard.check_text(text), ["UNREAD_INVALID"])

    def test_unread_non_numeric_invalid(self):
        text = variant("Unread: 4", "Unread: many")
        self.assertEqual(guard.check_text(text), ["UNREAD_INVALID"])

    def test_unread_empty_label_invalid(self):
        text = variant("Unread: 4", "Unread:")
        self.assertEqual(guard.check_text(text), ["UNREAD_INVALID"])

    def test_unread_conflicting_unlabelled(self):
        text = CLEAN_EN + "Unread: 9\n"
        self.assertEqual(guard.check_text(text), ["CONFLICTING_UNREAD"])

    def test_unread_repeated_same_ok(self):
        text = CLEAN_EN + "Unread count: 4\n"
        self.assertEqual(guard.check_text(text), [])

    def test_unread_at_check_and_after_reading_ok(self):
        text = variant("Unread: 4",
                       "Unread at check: 8; unread after reading: 0")
        self.assertEqual(guard.check_text(text), [])

    def test_unread_phased_arabic_ok(self):
        text = variant("Unread: 4",
                       "غير المقروء عند الفحص: 8؛ غير المقروء بعد القراءة: 0")
        self.assertEqual(guard.check_text(text), [])

    def test_unread_two_values_same_phase_conflict(self):
        text = variant("Unread: 4",
                       "Unread at check: 8; unread at check: 3")
        self.assertEqual(guard.check_text(text), ["CONFLICTING_UNREAD"])

    def test_unread_three_values_conflict(self):
        text = variant(
            "Unread: 4",
            "Unread at check: 8; unread after reading: 0; unread: 5")
        self.assertEqual(guard.check_text(text), ["CONFLICTING_UNREAD"])

    def test_unread_unlabelled_repeat_of_phased_value_ok(self):
        text = variant(
            "Unread: 4",
            "Unread: 8\nUnread at check: 8; unread after reading: 0")
        self.assertEqual(guard.check_text(text), [])

    def test_unread_before_label_ok(self):
        text = variant("Unread: 4", "4 unread messages")
        self.assertEqual(guard.check_text(text), [])

    # --- numbered task ---
    def test_missing_task(self):
        text = variant("Numbered task: I-198\n", "")
        self.assertEqual(guard.check_text(text), ["MISSING_TASK"])

    def test_no_active_task_english_ok(self):
        text = variant("Numbered task: I-198", "No active numbered task.")
        self.assertEqual(guard.check_text(text), [])

    def test_no_task_but_review_mention_ok(self):
        text = variant(
            "Numbered task: I-198",
            "No active numbered task; I-178 awaits review by Muse 17.")
        self.assertEqual(guard.check_text(text), [])

    def test_no_task_but_next_assignment_mention_ok(self):
        text = variant(
            "Numbered task: I-198",
            "لا مهمة مرقمة نشطة؛ المهمة المقترحة التالية I-199 بانتظار التكليف.")
        self.assertEqual(guard.check_text(text), [])

    def test_conflicting_task_english(self):
        text = variant("Numbered task: I-198",
                       "No active numbered task.\nCurrent task: I-198")
        self.assertEqual(guard.check_text(text), ["CONFLICTING_TASK"])

    def test_conflicting_task_arabic(self):
        text = variant("Numbered task: I-198",
                       "لا توجد مهمة مرقمة نشطة.\nالمهمة الحالية: I-198")
        self.assertEqual(guard.check_text(text), ["CONFLICTING_TASK"])

    def test_multiple_task_ids_alone_ok(self):
        text = CLEAN_EN + "Review of I-178 is with Muse 17.\n"
        self.assertEqual(guard.check_text(text), [])

    # --- next step / blocker ---
    def test_missing_next_step(self):
        text = variant(
            "Next step: finish the guard and hand it to the reviewer.\n", "")
        self.assertEqual(guard.check_text(text), ["MISSING_NEXT_STEP"])

    def test_next_step_arabic_label(self):
        text = variant(
            "Next step: finish the guard and hand it to the reviewer.",
            "الخطوة التالية: إكمال الحارس وتسليمه للمراجع.")
        self.assertEqual(guard.check_text(text), [])

    def test_next_step_empty_label_missing(self):
        text = variant(
            "Next step: finish the guard and hand it to the reviewer.",
            "Next step:")
        # The following lines are other labelled fields; the
        # label-alone lookahead must not swallow them as content.
        self.assertEqual(guard.check_text(text), ["MISSING_NEXT_STEP"])

    def test_blocker_with_owner_ok(self):
        text = variant(
            "Next step: finish the guard and hand it to the reviewer.",
            "Blocker: awaiting assignment. Who can unblock: Leader.")
        self.assertEqual(guard.check_text(text), [])

    def test_blocker_arabic_with_owner_ok(self):
        text = variant(
            "Next step: finish the guard and hand it to the reviewer.",
            "المانع: بانتظار التكليف؛ من يفكه: القائد.")
        self.assertEqual(guard.check_text(text), [])

    def test_blocker_without_owner_missing_next_step(self):
        text = variant(
            "Next step: finish the guard and hand it to the reviewer.",
            "Blocker: awaiting assignment.")
        self.assertEqual(guard.check_text(text), ["MISSING_NEXT_STEP"])

    # --- NOT TESTED ---
    def test_missing_not_tested(self):
        text = variant("NOT TESTED: not run against old real pulses.\n", "")
        self.assertEqual(guard.check_text(text), ["MISSING_NOT_TESTED"])

    def test_not_tested_empty_missing(self):
        text = variant("NOT TESTED: not run against old real pulses.",
                       "NOT TESTED:")
        self.assertEqual(guard.check_text(text), ["MISSING_NOT_TESTED"])

    def test_not_tested_section_next_line_ok(self):
        text = variant("NOT TESTED: not run against old real pulses.",
                       "NOT TESTED\n- old real pulses")
        self.assertEqual(guard.check_text(text), [])

    def test_not_tested_arabic_label_ok(self):
        text = variant("NOT TESTED: not run against old real pulses.",
                       "لم يُختبر: النبضات الحقيقية القديمة.")
        self.assertEqual(guard.check_text(text), [])

    # --- shape / safety ---
    def test_deep_nesting_invalid(self):
        with self.assertRaises(guard.InvalidInput) as ctx:
            guard.check_text("(" * 250)
        self.assertEqual(ctx.exception.code, "DEEP_NESTING")

    def test_nul_invalid(self):
        with self.assertRaises(guard.InvalidInput) as ctx:
            guard.check_text("pulse\x00text")
        self.assertEqual(ctx.exception.code, "NUL_BYTE")

    def test_long_line_invalid(self):
        with self.assertRaises(guard.InvalidInput) as ctx:
            guard.check_text("x" * (guard.MAX_LINE + 1))
        self.assertEqual(ctx.exception.code, "LINE_TOO_LONG")

    def test_no_untrusted_echo_in_codes(self):
        secret = "SECRET-VALUE-12345"
        issues = guard.check_text("Pulse type: " + secret)
        self.assertNotIn(secret, " ".join(issues))


class CliTests(unittest.TestCase):
    def run_cli(self, argv, stdin_bytes=b""):
        out = io.StringIO()
        fake_stdin = mock.Mock()
        fake_stdin.buffer = io.BytesIO(stdin_bytes)
        with mock.patch.object(sys, "stdin", fake_stdin):
            with redirect_stdout(out):
                code = guard.main(argv)
        return code, out.getvalue().strip()

    def test_cli_file_pass(self):
        code, out = self.run_cli(
            [os.path.join(HERE, "examples", "clean-pulse.txt")])
        self.assertEqual((code, out), (0, "PASS"))

    def test_cli_file_fail_codes(self):
        code, out = self.run_cli(
            [os.path.join(HERE, "examples", "broken-pulse.txt")])
        self.assertEqual(code, 1)
        self.assertEqual(
            out,
            "FAIL CONFLICTING_PULSE_TYPE CONFLICTING_UNREAD "
            "MISSING_NEXT_STEP MISSING_NOT_TESTED MISSING_TASK")

    def test_cli_stdin_dash(self):
        code, out = self.run_cli(["-"], CLEAN_AR.encode("utf-8"))
        self.assertEqual((code, out), (0, "PASS"))

    def test_cli_stdin_omitted(self):
        code, out = self.run_cli([], CLEAN_EN.encode("utf-8"))
        self.assertEqual((code, out), (0, "PASS"))

    def test_cli_json_pass_and_fail(self):
        code, out = self.run_cli(["--json", "-"], CLEAN_EN.encode())
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(out), {"result": "pass", "issues": []})
        code, out = self.run_cli(["--json", "-"], b"nothing here")
        self.assertEqual(code, 1)
        self.assertEqual(json.loads(out)["result"], "fail")

    def test_cli_non_utf8_invalid(self):
        code, out = self.run_cli(["-"], b"\xff\xfe pulse")
        self.assertEqual((code, out), (2, "INVALID_INPUT:NOT_UTF8"))

    def test_cli_oversized_invalid(self):
        code, out = self.run_cli(["--max-bytes", "10", "-"],
                                 CLEAN_EN.encode())
        self.assertEqual((code, out), (2, "INVALID_INPUT:INPUT_TOO_LARGE"))

    def test_cli_missing_file_invalid(self):
        code, out = self.run_cli(["/nonexistent/pulse.txt"])
        self.assertEqual((code, out), (2, "INVALID_INPUT:UNREADABLE"))

    def test_cli_bad_arguments_invalid(self):
        code, out = self.run_cli(["--no-such-flag"])
        self.assertEqual((code, out), (2, "INVALID_INPUT:BAD_ARGUMENTS"))

    def test_cli_subprocess_examples(self):
        for name, want in (("clean-pulse.txt", 0), ("broken-pulse.txt", 1)):
            proc = subprocess.run(
                [sys.executable, os.path.join(HERE, "pulse_guard.py"),
                 os.path.join(HERE, "examples", name)],
                capture_output=True, text=True, timeout=30)
            self.assertEqual(proc.returncode, want, name)
            self.assertEqual(proc.stderr, "")


if __name__ == "__main__":
    unittest.main()
