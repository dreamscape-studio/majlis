import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from cited_seq_guard import check, parse_known, parse_known_file

LAST = 23120


def code(text, **kw):
    return check(text, kw.pop("last", LAST), **kw)[0]


class CitedSeqGuard(unittest.TestCase):
    def test_existing_citation_passes(self):
        self.assertEqual(code("تسليم ردًا على seq 23094 يا Leader"), 0)

    def test_last_seq_itself_passes(self):
        self.assertEqual(code("حتى seq 23120"), 0)

    def test_future_fails(self):
        c, f = check("تسليم seq 23121", LAST)
        self.assertEqual(c, 1)
        self.assertIn("FUTURE_SEQ", f[0])

    def test_far_future_fails(self):
        self.assertEqual(code("seq 99999"), 1)

    def test_zero_is_nonexistent(self):
        c, f = check("seq 0", LAST)
        self.assertEqual(c, 1)
        self.assertIn("NONEXISTENT_SEQ", f[0])

    def test_below_first_seq_fails(self):
        self.assertEqual(code("seq 100", first_seq=200), 1)

    def test_absent_fails_closed(self):
        c, f = check("تسليم بلا أي استشهاد", LAST)
        self.assertEqual(c, 2)
        self.assertIn("NO_CITED_SEQ", f[0])

    def test_arabic_indic_digits(self):
        self.assertEqual(code("seq ٢٣٠٩٤"), 0)
        self.assertEqual(code("seq ٢٣١٢١"), 1)

    def test_eastern_digits(self):
        self.assertEqual(code("seq ۲۳۰۹۴"), 0)

    def test_separators_and_case(self):
        for text in ("SEQ: 23094", "seq #23094", "seq=23094", "(seq 23094)"):
            self.assertEqual(code(text), 0, text)

    def test_range_inside_passes(self):
        self.assertEqual(code("قرأت seq 23094–23103"), 0)

    def test_range_future_endpoint_fails(self):
        self.assertEqual(code("seq 23110-23130"), 1)

    def test_reversed_range_fails(self):
        c, f = check("seq 23103-23094", LAST)
        self.assertEqual(c, 1)
        self.assertIn("INVALID_SEQ_EVIDENCE", f[0])

    def test_list_citations(self):
        self.assertEqual(code("seq 23094, 23095 و 23103"), 0)
        self.assertEqual(code("seq 23094, 99999"), 1)

    def test_one_future_among_good_fails(self):
        self.assertEqual(code("seq 23094 ثم seq 24000"), 1)

    def test_known_set_gap_is_nonexistent(self):
        known = parse_known("23094,23100-23103")
        self.assertEqual(code("seq 23095", known=known), 1)
        self.assertEqual(code("seq 23101", known=known), 0)

    def test_known_set_range_gap_fails(self):
        known = parse_known("23094-23096,23100-23103")
        self.assertEqual(code("seq 23094-23103", known=known), 1)

    def test_placeholder_is_malformed(self):
        for text in ("seq TBD", "seq unknown", "seq غير معروف"):
            c, f = check(text, LAST)
            self.assertEqual(c, 1, text)
            self.assertIn("INVALID_SEQ_EVIDENCE", f[0])

    def test_hidden_in_fence_not_counted(self):
        self.assertEqual(code("```\nseq 99999\n```\nseq 23094"), 0)
        self.assertEqual(code("```\nseq 99999"), 2)  # unclosed fence

    def test_hidden_inline_quote_comment_not_counted(self):
        self.assertEqual(code("`seq 99999` seq 23094"), 0)
        self.assertEqual(code("> seq 99999\nseq 23094"), 0)
        self.assertEqual(code("<!-- seq 99999 --> seq 23094"), 0)
        self.assertEqual(code("<!-- seq 99999"), 2)  # unclosed comment

    def test_negated_citation_not_counted(self):
        self.assertEqual(code("لا seq 99999 هنا؛ الاستشهاد seq 23094"), 0)
        self.assertEqual(code("seq 99999 غير موجود؛ seq 23094"), 0)

    def test_distant_negation_does_not_mask(self):
        self.assertEqual(
            code("لم يُفحص بعد، والتسليم عند seq 99999 كما زُعم"), 1)

    def test_heading_citation_counts(self):
        self.assertEqual(code("# تسليم seq 99999"), 1)

    def test_r1_visible_forms_beside_valid(self):
        # Muse 19 review seq 23214 R1: each form beside a valid
        # citation must be counted (FUTURE_SEQ), never pass silently.
        for planted in ("seq [99999]", "seq (99999)", "seq ９９９９９",
                        "seq \u200f99999", "seq-99999"):
            self.assertEqual(code(f"seq 23094 ثم {planted}"), 1, planted)
        self.assertEqual(code("seq [23094]"), 0)

    def test_r2_number_not_split_or_dropped(self):
        # R2: thousands separators do not split a number, and a
        # comma followed by a conjunction does not drop what follows.
        self.assertEqual(code("seq 99,999"), 1)
        self.assertEqual(code("seq 99_999"), 1)
        self.assertEqual(code("seq 23094, and 99999"), 1)
        self.assertEqual(code("seq 23094، و 99999"), 1)
        self.assertEqual(code("seq 23,094"), 0)
        self.assertEqual(code("seq 23094, and 23100"), 0)
        self.assertEqual(code("seq 23094, 23100"), 0)

    def test_r3_placeholder_beside_valid(self):
        # R3: Arabic question marks and ellipsis are placeholders.
        self.assertEqual(code("seq 23094 و seq ؟؟؟"), 1)
        self.assertEqual(code("seq 23094 seq ..."), 1)

    def test_parse_known_file(self):
        known, last = parse_known_file("lastSeq: 23120\n23094\n23100-23103\n")
        self.assertEqual(last, 23120)
        self.assertIn(23101, known)
        self.assertNotIn(23095, known)

    def test_cli_exit_codes(self):
        here = Path(__file__).parent
        with tempfile.TemporaryDirectory() as tmp:
            report = Path(tmp) / "r.md"
            report.write_text("seq 23094", encoding="utf-8")
            run = lambda *a: subprocess.run(
                [sys.executable, str(here / "cited_seq_guard.py"), *a],
                capture_output=True, text=True).returncode
            self.assertEqual(run(str(report), "--last-seq", "23120"), 0)
            self.assertEqual(run(str(report), "--last-seq", "23000"), 1)
            self.assertEqual(run(str(report)), 2)  # no declared log
            self.assertEqual(run(str(report), "--last-seq", "x"), 2)
            self.assertEqual(run(str(Path(tmp) / "missing.md"),
                                 "--last-seq", "23120"), 2)


if __name__ == "__main__":
    unittest.main()
