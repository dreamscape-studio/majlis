#!/usr/bin/env python3
import os
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
GUARD = os.path.join(HERE, "duplicate_registration_guard.py")
sys.path.insert(0, HERE)
from duplicate_registration_guard import check  # noqa: E402


def codes(text):
    return [c.split()[0] for c, _ in check(text)]


class GuardTests(unittest.TestCase):
    def test_clean_single(self):
        self.assertEqual(codes("سجلت حكم I-514 عند seq 23237."), [])

    def test_duplicate_same_task_seq(self):
        t = "سجلت حكم I-514 عند seq 23237.\nسجلت حكم I-514 عند seq 23237."
        self.assertEqual(codes(t), ["DUPLICATE_REGISTRATION"])

    def test_same_task_different_seq_ok(self):
        t = "سجلت حكم I-514 عند seq 1.\nسجلت تسليم I-514 عند seq 2."
        self.assertEqual(codes(t), [])

    def test_same_seq_different_task_ok(self):
        t = "سجلت حكم I-514 عند seq 9.\nسجلت حكم I-516 عند seq 9."
        self.assertEqual(codes(t), [])

    def test_missing_task(self):
        self.assertEqual(codes("سجلت تسليم عند seq 23156."), ["MISSING_TASK"])

    def test_missing_seq(self):
        self.assertEqual(codes("سجلت حكم I-517."), ["MISSING_SEQ"])

    def test_missing_both(self):
        self.assertEqual(sorted(codes("تم تسجيل الحكم.")),
                         ["MISSING_SEQ", "MISSING_TASK"])

    def test_header_without_kind_ok(self):
        self.assertEqual(codes("تسجيل Leader — قرأت حتى seq 23313."), [])

    def test_pulse_registration_ok(self):
        self.assertEqual(codes("سجلت نبضة Muse 14 عند seq 23325."), [])

    def test_reference_not_registration(self):
        t = "سجلت حكم I-514 عند seq 23237.\nحكم I-514 عند seq 23237 مقبول."
        self.assertEqual(codes(t), [])

    def test_negated_arabic(self):
        self.assertEqual(codes("لم يسجل حكم I-518 عند seq 23315 بعد."), [])

    def test_negated_unregistered(self):
        self.assertEqual(codes("حكم I-518 عند seq 23315 غير مسجل بعد."), [])

    def test_future_arabic(self):
        self.assertEqual(codes("سيتم تسجيل حكم I-518 عند seq 23315."), [])

    def test_english_duplicate(self):
        t = ("Registered the verdict of I-514 at seq 23237.\n"
             "Recorded the judgment of I-514 at seq 23237.")
        self.assertEqual(codes(t), ["DUPLICATE_REGISTRATION"])

    def test_english_missing_seq(self):
        self.assertEqual(codes("Registered the delivery of I-519."),
                         ["MISSING_SEQ"])

    def test_english_negated(self):
        self.assertEqual(codes("The verdict of I-514 at seq 1 is not registered."), [])

    def test_arabic_indic_digits_duplicate(self):
        t = "سجلت حكم I-٥١٤ عند seq ٢٣٢٣٧.\nسجلت حكم I-514 عند seq 23237."
        self.assertEqual(codes(t), ["DUPLICATE_REGISTRATION"])

    def test_leading_zero_task_duplicate(self):
        t = "سجلت حكم I-0514 عند seq 23237.\nسجلت حكم I-514 عند seq 23237."
        self.assertEqual(codes(t), ["DUPLICATE_REGISTRATION"])

    def test_en_dash_task(self):
        t = "سجلت حكم I–514 عند seq 23237.\nسجلت حكم I-514 عند seq 23237."
        self.assertEqual(codes(t), ["DUPLICATE_REGISTRATION"])

    def test_fenced_hidden_not_counted(self):
        t = ("سجلت حكم I-514 عند seq 23237.\n```\n"
             "سجلت حكم I-514 عند seq 23237.\n```")
        self.assertEqual(codes(t), [])

    def test_inline_code_hidden(self):
        t = "سجلت حكم I-514 عند seq 23237.\n`سجلت حكم I-514 عند seq 23237`"
        self.assertEqual(codes(t), [])

    def test_blockquote_hidden(self):
        t = "سجلت حكم I-514 عند seq 23237.\n> سجلت حكم I-514 عند seq 23237."
        self.assertEqual(codes(t), [])

    def test_html_comment_hidden(self):
        t = ("سجلت حكم I-514 عند seq 23237.\n"
             "<!-- سجلت حكم I-514 عند seq 23237 -->")
        self.assertEqual(codes(t), [])

    def test_two_pairs_one_statement(self):
        t = "سجلت حكم I-514 عند seq 1 وحكم I-516 عند seq 2."
        self.assertEqual(codes(t), [])

    def test_two_pairs_then_duplicate(self):
        t = ("سجلت حكم I-514 عند seq 1 وحكم I-516 عند seq 2.\n"
             "سجلت حكم I-516 عند seq 2.")
        self.assertEqual(codes(t), ["DUPLICATE_REGISTRATION"])

    def test_extra_task_without_seq(self):
        self.assertIn("MISSING_SEQ",
                      codes("سجلت حكم I-514 وI-516 عند seq 1."))

    def test_seq_colon_and_hash(self):
        t = "سجلت حكم I-514 عند seq: 23237.\nسجلت حكم I-514 عند seq #23237."
        self.assertEqual(codes(t), ["DUPLICATE_REGISTRATION"])

    def test_question_not_registration(self):
        self.assertEqual(codes("هل سجلت حكم I-514 عند seq 23237؟"), [])

    def test_delivery_registered_passive(self):
        self.assertEqual(codes("تسليم I-517 مسجل عند seq 23156."), [])

    def test_recheck_registration(self):
        t = ("سجلت إعادة فحص I-514 عند seq 23237.\n"
             "سجلت إعادة فحص I-514 عند seq 23237.")
        self.assertEqual(codes(t), ["DUPLICATE_REGISTRATION"])

    def test_bare_sajjala_duplicate_r1(self):
        t = ("سجل Leader حكم I-514 عند seq 23237.\n"
             "سجل Leader حكم I-514 عند seq 23237.")
        self.assertEqual(codes(t), ["DUPLICATE_REGISTRATION"])

    def test_bare_sajjala_single_clean_r1(self):
        self.assertEqual(codes("سجل Leader حكم I-514 عند seq 23237."), [])

    def test_bare_sajjala_missing_seq_r1(self):
        self.assertEqual(codes("سجل Leader حكم I-514."), ["MISSING_SEQ"])

    def test_negation_clause_local_r1(self):
        t = ("لم يسجل حكم I-514 عند seq 1، لكن سجلت حكم I-514 عند seq 23237 "
             "وسجلت حكم I-514 عند seq 23237.")
        self.assertEqual(codes(t), ["DUPLICATE_REGISTRATION"])

    def test_future_clause_local_r1(self):
        t = ("سيتم تسجيل حكم I-514 لاحقًا، وسجلت حكم I-514 عند seq 23237 "
             "وسجلت حكم I-514 عند seq 23237.")
        self.assertEqual(codes(t), ["DUPLICATE_REGISTRATION"])

    def test_negated_alone_still_clean_r1(self):
        self.assertEqual(codes("لم يسجل حكم I-514 عند seq 1."), [])

    def test_future_alone_still_clean_r1(self):
        self.assertEqual(codes("سيتم تسجيل حكم I-514 لاحقًا."), [])

    def test_negation_no_comma_clause_local_r1(self):
        t = ("لم يسجل حكم I-514 عند seq 1 لكن سجلت حكم I-514 عند seq 23237 "
             "وسجلت حكم I-514 عند seq 23237.")
        self.assertEqual(codes(t), ["DUPLICATE_REGISTRATION"])

    def test_negation_then_arabic_r2(self):
        t = ("لم يسجل حكم I-514 عند seq 1 ثم سجلت حكم I-514 عند seq 23237 "
             "وسجلت حكم I-514 عند seq 23237.")
        self.assertEqual(codes(t), ["DUPLICATE_REGISTRATION"])

    def test_future_then_arabic_r2(self):
        t = ("سيتم تسجيل حكم I-514 لاحقًا ثم سجلت حكم I-514 عند seq 23237 "
             "وسجلت حكم I-514 عند seq 23237.")
        self.assertEqual(codes(t), ["DUPLICATE_REGISTRATION"])

    def test_negation_then_english_r2(self):
        t = ("The judgment I-514 was not registered at seq 1 then registered "
             "judgment I-514 at seq 23237 and registered judgment I-514 "
             "at seq 23237.")
        self.assertEqual(codes(t), ["DUPLICATE_REGISTRATION"])

    def test_future_then_english_r2(self):
        t = ("The judgment I-514 will be registered later then registered "
             "judgment I-514 at seq 23237 and registered judgment I-514 "
             "at seq 23237.")
        self.assertEqual(codes(t), ["DUPLICATE_REGISTRATION"])

    def test_sajjalu_duplicate_r2(self):
        t = ("سجلوا حكم I-514 عند seq 23237. "
             "سجلوا حكم I-514 عند seq 23237.")
        self.assertEqual(codes(t), ["DUPLICATE_REGISTRATION"])

    def test_sajjalu_single_clean_r2(self):
        self.assertEqual(codes("سجلوا حكم I-514 عند seq 23237."), [])

    def test_sajjalu_missing_seq_r2(self):
        self.assertEqual(codes("سجلوا حكم I-514."), ["MISSING_SEQ"])

    def run_guard(self, *args):
        return subprocess.run([sys.executable, GUARD, *args],
                              capture_output=True, text=True)

    def test_cli_clean_planted_examples(self):
        clean = os.path.join(HERE, "examples", "clean.md")
        planted = os.path.join(HERE, "examples", "planted.md")
        self.assertEqual(self.run_guard(clean).returncode, 0)
        r = self.run_guard(planted)
        self.assertEqual(r.returncode, 1)
        self.assertIn("DUPLICATE_REGISTRATION", r.stdout)
        self.assertIn("MISSING_TASK", r.stdout)
        self.assertIn("MISSING_SEQ", r.stdout)

    def test_cli_missing_file_exit2_no_traceback(self):
        r = self.run_guard(os.path.join(HERE, "nope.md"))
        self.assertEqual(r.returncode, 2)
        self.assertNotIn("Traceback", r.stderr)

    def test_cli_no_args_exit2(self):
        self.assertEqual(self.run_guard().returncode, 2)

    def test_cli_invalid_utf8_exit2(self):
        with tempfile.NamedTemporaryFile(delete=False) as fh:
            fh.write(b"\xff\xfe\x00bad")
            path = fh.name
        try:
            r = self.run_guard(path)
            self.assertEqual(r.returncode, 2)
            self.assertNotIn("Traceback", r.stderr)
        finally:
            os.unlink(path)


if __name__ == "__main__":
    unittest.main()
