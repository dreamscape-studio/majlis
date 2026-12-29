import os
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from review_verdict_seq_guard import check_text, MISSING, INVALID

HERE = os.path.dirname(os.path.abspath(__file__))
GUARD = os.path.join(HERE, "review_verdict_seq_guard.py")


class CheckText(unittest.TestCase):
    def test_accepted_on_evidence_with_seq_passes(self):
        self.assertEqual(check_text("I-485 مقبولة على الدليل seq 22702 لطابور القبول."), [])

    def test_accepted_on_evidence_without_seq_fails(self):
        self.assertEqual(check_text("I-485 مقبولة على الدليل لطابور القبول."), [MISSING])

    def test_review_verdict_heading_with_seq_passes(self):
        self.assertEqual(check_text("حكم مراجعة I-489، ردًا على تسليم seq 22654."), [])

    def test_review_verdict_heading_without_seq_fails(self):
        self.assertEqual(check_text("حكم مراجعة I-489: مقبولة."), [MISSING])

    def test_verdict_by_acceptance_with_seq_passes(self):
        self.assertEqual(check_text("سجلت حكم Muse 17 seq 22702 بقبول I-485."), [])

    def test_verdict_by_return_without_seq_fails(self):
        self.assertEqual(check_text("سجلت حكم المراجع بإرجاع I-478 R2."), [MISSING])

    def test_seq_colon_and_equals_forms_pass(self):
        self.assertEqual(check_text("حكم مراجعة I-1 seq: 123."), [])
        self.assertEqual(check_text("حكم مراجعة I-1 seq=123."), [])

    def test_seq_range_passes(self):
        self.assertEqual(check_text("حكم مراجعة I-1 seq 123-125."), [])

    def test_arabic_indic_seq_digits_pass(self):
        self.assertEqual(check_text("حكم مراجعة I-1 seq ٢٢٧٠٢."), [])

    def test_seq_zero_is_invalid(self):
        self.assertEqual(check_text("حكم مراجعة I-1 seq 0."), [INVALID])

    def test_seq_placeholder_is_invalid(self):
        self.assertEqual(check_text("حكم مراجعة I-1 seq TODO."), [INVALID])
        self.assertEqual(check_text("حكم مراجعة I-1 seq ؟؟."), [INVALID])

    def test_seq_in_other_sentence_does_not_cover(self):
        text = "قرأت حتى seq 22757. I-485 مقبولة على الدليل."
        self.assertEqual(check_text(text), [MISSING])

    def test_seq_on_wrapped_line_covers(self):
        text = "I-485 مقبولة على الدليل\nseq 22702 لطابور القبول."
        self.assertEqual(check_text(text), [])

    def test_pending_queue_is_not_a_claim(self):
        self.assertEqual(check_text("I-491 لمراجعة Muse 20 ثم قبول Leader وبوابة I-00."), [])
        self.assertEqual(check_text("التسليم في طابور قبول Leader وبوابة I-00."), [])
        self.assertEqual(check_text("بانتظار حكم المراجع على I-491."), [])

    def test_negated_verdict_is_not_a_claim(self):
        self.assertEqual(check_text("لا حكم قبل مراجعته."), [])
        self.assertEqual(check_text("بلا قبول مدعى وبلا إغلاق ذاتي."), [])

    def test_english_reviewer_accepted_with_seq(self):
        self.assertEqual(check_text("The reviewer accepted I-1 at seq 42."), [])

    def test_english_reviewer_accepted_without_seq(self):
        self.assertEqual(check_text("The reviewer accepted I-1."), [MISSING])

    def test_english_verdict_rejected_without_seq(self):
        self.assertEqual(check_text("Verdict: rejected, needs rework."), [MISSING])

    def test_reference_noun_is_not_a_return_verdict(self):
        self.assertEqual(check_text("كل ادعاء نتيجة مراجعة يجب أن يحمل مرجع seq."), [])

    def test_no_claim_is_clean(self):
        self.assertEqual(check_text("نبضة روتينية، لا مهمة مرقمة حالية."), [])

    def test_second_claim_without_seq_fails(self):
        text = "حكم مراجعة I-1 seq 10. وحكم مراجعة I-2 بلا مرجع."
        self.assertEqual(check_text(text), [MISSING])


class Cli(unittest.TestCase):
    def run_guard(self, *paths):
        return subprocess.run(
            [sys.executable, GUARD, *paths], capture_output=True, text=True)

    def write(self, text):
        fd, path = tempfile.mkstemp(suffix=".md")
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            handle.write(text)
        self.addCleanup(os.unlink, path)
        return path

    def test_clean_fixture_exit_0(self):
        result = self.run_guard(os.path.join(HERE, "clean.txt"))
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(result.stdout.strip(), "[]")

    def test_planted_fixture_exit_1(self):
        result = self.run_guard(os.path.join(HERE, "planted.txt"))
        self.assertEqual(result.returncode, 1)
        self.assertIn(MISSING, result.stdout)
        self.assertIn(INVALID, result.stdout)
        self.assertNotIn("Traceback", result.stderr)

    def test_no_claim_fixture_exit_0(self):
        result = self.run_guard(os.path.join(HERE, "no_claim.txt"))
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_missing_file_exit_2_no_traceback(self):
        result = self.run_guard(os.path.join(HERE, "absent.txt"))
        self.assertEqual(result.returncode, 2)
        self.assertIn("INPUT_UNREADABLE", result.stdout)
        self.assertNotIn("Traceback", result.stderr)

    def test_invalid_utf8_exit_2(self):
        fd, path = tempfile.mkstemp()
        with os.fdopen(fd, "wb") as handle:
            handle.write(b"\xff\xfe\x00bad")
        self.addCleanup(os.unlink, path)
        result = self.run_guard(path)
        self.assertEqual(result.returncode, 2)
        self.assertNotIn("Traceback", result.stderr)

    def test_no_input_exit_2(self):
        result = self.run_guard()
        self.assertEqual(result.returncode, 2)

    def test_multiple_files_aggregate(self):
        good = self.write("حكم مراجعة I-1 seq 10.")
        bad = self.write("حكم مراجعة I-2.")
        result = self.run_guard(good, bad)
        self.assertEqual(result.returncode, 1)
        self.assertIn(MISSING, result.stdout)


if __name__ == "__main__":
    unittest.main()
