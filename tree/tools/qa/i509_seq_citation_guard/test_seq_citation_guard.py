#!/usr/bin/env python3
"""Planted tests for I-509 seq_citation_guard. Run: python3 -m unittest -v"""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from seq_citation_guard import check

def codes(text):
    return [c for c, _ in check(text)]

class Valid(unittest.TestCase):
    def test_plain(self): self.assertEqual(codes("delivered seq 22981 ok"), [])
    def test_colon_hash_equals(self):
        for t in ("seq: 22981", "seq #22981", "seq=22981", "seq22981", "seq-22981"):
            self.assertEqual(codes(t), [], t)
    def test_case_and_sequence(self):
        self.assertEqual(codes("SEQ 22981 and Sequence 22982"), [])
    def test_arabic_indic_digits(self):
        self.assertEqual(codes("seq ٢٢٩٨١"), [])
        self.assertEqual(codes("seq ۲۲۹۸۱"), [])
    def test_arabic_keyword(self):
        self.assertEqual(codes("رقم التسلسل 22981"), [])
        self.assertEqual(codes("التسلسل ٢٢٩٨١"), [])
    def test_thousands_grouping(self):
        self.assertEqual(codes("seq 22,981"), [])
        self.assertEqual(codes("seq 22٬981"), [])
    def test_sentence_punctuation(self):
        self.assertEqual(codes("see seq 22981. Next."), [])
        self.assertEqual(codes("انظر seq 22981، ثم"), [])
    def test_range(self):
        self.assertEqual(codes("seq 22929-22971"), [])
        self.assertEqual(codes("seq 22929–22971"), [])
    def test_arabic_prefixed_word_not_keyword(self):
        self.assertEqual(codes("حارس الاستشهاد بالتسلسل seq 22981"), [])
    def test_filename_not_keyword(self):
        self.assertEqual(codes("seq_citation_guard.py at seq 22981"), [])
    def test_multiple_valid(self):
        self.assertEqual(codes("seq 1 و seq 22981"), [])
    def test_negation_then_real(self):
        self.assertEqual(codes("بلا seq سابق، لكن seq 22981"), [])
        self.assertEqual(codes("no seq before, but seq 22981"), [])
    def test_hidden_invalid_ignored(self):
        self.assertEqual(codes("seq 22981\n```\nseq\n```"), [])
        self.assertEqual(codes("seq 22981\n> seq abc"), [])
        self.assertEqual(codes("seq 22981 `seq` <!-- seq -->"), [])

class Invalid(unittest.TestCase):
    def test_missing(self):
        self.assertEqual(codes("no citation here"), ["SEQ_CITATION_MISSING"])
        self.assertEqual(codes(""), ["SEQ_CITATION_MISSING"])
    def test_without_number(self):
        self.assertEqual(codes("see seq for details"), ["SEQ_CITATION_WITHOUT_NUMBER"])
        self.assertEqual(codes("انظر seq"), ["SEQ_CITATION_WITHOUT_NUMBER"])
        self.assertEqual(codes("seq: pending"), ["SEQ_CITATION_WITHOUT_NUMBER"])
    def test_malformed_shapes(self):
        for t in ("seq 0", "seq 012", "seq -5", "seq +5", "seq 12.5",
                  "seq 12a", "seq 2,29,81", "seq 22981-22929",
                  "seq 22929-abc", "seq ٢٢٩٨١x"):
            self.assertIn("SEQ_CITATION_INVALID", codes(t), t)
    def test_valid_does_not_mask_bad(self):
        self.assertEqual(codes("seq 22981 and seq"), ["SEQ_CITATION_WITHOUT_NUMBER"])
        self.assertEqual(codes("seq and seq 22981"), ["SEQ_CITATION_WITHOUT_NUMBER"])
        self.assertIn("SEQ_CITATION_INVALID", codes("seq 22981 seq 0"))
    def test_negated_only_is_missing(self):
        self.assertEqual(codes("بلا seq"), ["SEQ_CITATION_MISSING"])
        self.assertEqual(codes("not seq 22981"), ["SEQ_CITATION_MISSING"])
    def test_hidden_valid_does_not_satisfy(self):
        self.assertEqual(codes("```\nseq 22981\n```"), ["SEQ_CITATION_MISSING"])
        self.assertEqual(codes("> seq 22981"), ["SEQ_CITATION_MISSING"])
        self.assertEqual(codes("`seq 22981`"), ["SEQ_CITATION_MISSING"])
        self.assertEqual(codes("<!-- seq 22981 -->"), ["SEQ_CITATION_MISSING"])
        self.assertEqual(codes("<!--\nseq 22981\n-->"), ["SEQ_CITATION_MISSING"])

class Cli(unittest.TestCase):
    def run_cli(self, *args):
        return subprocess.run([sys.executable, str(Path(__file__).parent / "seq_citation_guard.py"), *args],
                              capture_output=True, text=True)
    def test_exit_codes(self):
        with tempfile.TemporaryDirectory() as d:
            clean = Path(d) / "clean.md"; clean.write_text("seq 22981", encoding="utf-8")
            planted = Path(d) / "planted.md"; planted.write_text("seq", encoding="utf-8")
            bad = Path(d) / "bad.md"; bad.write_bytes(b"\xff\xfe seq 1")
            self.assertEqual(self.run_cli(str(clean)).returncode, 0)
            self.assertEqual(self.run_cli(str(planted)).returncode, 1)
            self.assertEqual(self.run_cli(str(Path(d) / "absent.md")).returncode, 2)
            r = self.run_cli(str(bad))
            self.assertEqual(r.returncode, 2); self.assertNotIn("Traceback", r.stderr)
            self.assertEqual(self.run_cli().returncode, 2)

if __name__ == "__main__":
    unittest.main()
