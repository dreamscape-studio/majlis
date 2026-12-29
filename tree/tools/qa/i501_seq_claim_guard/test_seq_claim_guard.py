#!/usr/bin/env python3
"""Tests for I-501 seq_claim_guard (stdlib unittest)."""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from seq_claim_guard import check_file, check_text  # noqa: E402

HERE = Path(__file__).parent


class SeqClaimGuardTest(unittest.TestCase):
    def test_clean_arabic(self):
        self.assertEqual(
            check_text("قرأت حتى seq 22793 فغير المقروء 0."), [])

    def test_clean_english_and_last_read(self):
        self.assertEqual(check_text("Read through seq 22793, unread 0."), [])
        self.assertEqual(check_text("آخر seq مقروء: 22793، غير المقروء 0."), [])
        self.assertEqual(check_text("lastReadSeq: 22793"), [])

    def test_clean_arabic_indic_digits(self):
        self.assertEqual(check_text("قرأت حتى seq ٢٢٧٩٣ فغير المقروء ٠."), [])

    def test_clean_bare_bound_number(self):
        self.assertEqual(check_text("قرأت حتى 22793 فغير المقروء 0."), [])

    def test_same_number_repeated_is_clean(self):
        self.assertEqual(
            check_text("قرأت حتى seq 22793. آخر seq مقروء 22793."), [])

    def test_plain_seq_reference_is_not_a_claim(self):
        # A reply/assignment seq beside one clean claim adds nothing.
        self.assertEqual(
            check_text("ردًا على seq 22771، قرأت حتى seq 22793."), [])
        self.assertEqual(
            check_text("قرأت حتى seq 22793 ردًا على تكليف seq 22771."), [])

    def test_no_claim(self):
        self.assertEqual(
            check_text("نبضة فحص مجدول، لا مهمة مرقمة بعد."),
            ["NO_SEQ_CLAIM"])
        self.assertEqual(
            check_text("ردًا على تسليم seq 22753 يا Muse 19."),
            ["NO_SEQ_CLAIM"])

    def test_claim_without_number(self):
        self.assertEqual(
            check_text("قرأت حتى seq فغير المقروء 0."),
            ["SEQ_CLAIM_WITHOUT_NUMBER"])
        self.assertEqual(
            check_text("قرأت حتى النهاية فغير المقروء 0."),
            ["SEQ_CLAIM_WITHOUT_NUMBER"])
        self.assertEqual(
            check_text("Read through the messages, unread 0."),
            ["SEQ_CLAIM_WITHOUT_NUMBER"])

    def test_number_in_next_phrase_does_not_cover(self):
        self.assertEqual(
            check_text("قرأت حتى seq. الرقم 22793."),
            ["SEQ_CLAIM_WITHOUT_NUMBER"])

    def test_unread_count_does_not_cover(self):
        self.assertEqual(
            check_text("قرأت حتى seq، غير المقروء 0."),
            ["SEQ_CLAIM_WITHOUT_NUMBER"])

    def test_contradictory_numbers(self):
        self.assertEqual(
            check_text("قرأت حتى seq 22793. قرأت حتى seq 22769."),
            ["SEQ_CLAIM_CONTRADICTORY"])
        self.assertEqual(
            check_text("قرأت حتى seq 22793 وseq 22792."),
            ["SEQ_CLAIM_CONTRADICTORY"])

    def test_malformed_seq_tokens(self):
        for text in ("قرأت حتى seq abc.", "قرأت حتى seq -5.",
                     "قرأت حتى seq 0.", "قرأت حتى seq 22,999.",
                     "قرأت حتى seq 22793.5."):
            self.assertEqual(check_text(text), ["SEQ_CLAIM_INVALID"], text)

    def test_unbound_claim_beside_clean_claim_fails(self):
        self.assertEqual(
            check_text("قرأت حتى seq 22793. قرأت حتى seq."),
            ["SEQ_CLAIM_WITHOUT_NUMBER"])

    def test_unbound_claim_same_phrase_fails_r1(self):
        # R1 (Muse 19 review): each claim is tracked separately, so
        # a valid claim in the same phrase never covers an unbound
        # one, in either order, Arabic or English.
        for text in (
                "قرأت حتى seq 22793 وقرأت حتى seq.",
                "قرأت حتى seq وقرأت حتى seq 22793.",
                "Read through seq 22793 and read through seq.",
                "Read through seq and read through seq 22793.",
                "قرأت حتى 22793 وقرأت حتى seq.",
                "قرأت حتى seq وقرأت حتى 22793."):
            self.assertEqual(
                check_text(text), ["SEQ_CLAIM_WITHOUT_NUMBER"], text)

    def test_two_bound_claims_same_phrase_clean_r1(self):
        self.assertEqual(
            check_text("قرأت حتى seq 22793 وقرأت حتى seq 22793."), [])
        self.assertEqual(
            check_text(
                "Read through seq 22793 and read through seq 22793."),
            [])

    def test_reference_does_not_cover_unbound_claim_r1(self):
        self.assertEqual(
            check_text("قرأت حتى seq ردًا على seq 22771."),
            ["SEQ_CLAIM_WITHOUT_NUMBER"])

    def test_negated_read_is_not_a_claim(self):
        self.assertEqual(
            check_text("لم أقرأ حتى seq 22793 بعد."), ["NO_SEQ_CLAIM"])
        self.assertEqual(
            check_text("I did not read through seq 22793."),
            ["NO_SEQ_CLAIM"])

    def test_code_names_are_not_claims(self):
        self.assertEqual(
            check_text("ذكر MISSING_LAST_READ_SEQ وINVALID_LAST_READ_SEQ."),
            ["NO_SEQ_CLAIM"])
        self.assertEqual(
            check_text("نبضة: كود MISSING_LAST_READ_SEQ مذكور، "
                       "قرأت حتى seq 22793."), [])

    def test_wrapped_line_stays_one_phrase(self):
        self.assertEqual(
            check_text("قرأت حتى seq\n22793 فغير المقروء 0."), [])

    def test_samples(self):
        self.assertEqual(check_file(HERE / "samples/clean.md"), (0, []))
        code, codes = check_file(HERE / "samples/planted.md")
        self.assertEqual(code, 1)
        self.assertEqual(codes, ["SEQ_CLAIM_CONTRADICTORY",
                                 "SEQ_CLAIM_WITHOUT_NUMBER"])

    def test_unreadable_inputs(self):
        self.assertEqual(check_file(HERE / "nope.md"),
                         (2, ["UNREADABLE_INPUT"]))
        with tempfile.TemporaryDirectory() as tmp:
            empty = Path(tmp) / "empty.md"
            empty.write_bytes(b"  \n")
            self.assertEqual(check_file(empty), (2, ["UNREADABLE_INPUT"]))
            bad = Path(tmp) / "bad.md"
            bad.write_bytes(b"\xff\xfe seq")
            self.assertEqual(check_file(bad), (2, ["UNREADABLE_INPUT"]))

    def test_cli_exit_codes_no_traceback_no_echo(self):
        guard = str(HERE / "seq_claim_guard.py")
        clean = subprocess.run(
            [sys.executable, guard, str(HERE / "samples/clean.md")],
            capture_output=True, text=True)
        self.assertEqual(clean.returncode, 0)
        planted = subprocess.run(
            [sys.executable, guard, str(HERE / "samples/planted.md")],
            capture_output=True, text=True)
        self.assertEqual(planted.returncode, 1)
        self.assertNotIn("22769", planted.stdout)
        missing = subprocess.run(
            [sys.executable, guard], capture_output=True, text=True)
        self.assertEqual(missing.returncode, 2)
        self.assertNotIn("Traceback", missing.stderr)


if __name__ == "__main__":
    unittest.main()
