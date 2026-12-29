import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from knowledge_file_size_guard import check

F = "KNOWLEDGE_FILE_SIZE_FILE_WITHOUT_SIZE"
S = "KNOWLEDGE_FILE_SIZE_SIZE_WITHOUT_FILE"
I = "KNOWLEDGE_FILE_SIZE_INVALID_SIZE"


class CheckTests(unittest.TestCase):
    def test_paired_arabic_passes(self):
        self.assertEqual(check("- تقرير I524-MUSE16-DELIVERY.md ‏3198 بايت\n"), [])

    def test_paired_english_and_thousands_pass(self):
        self.assertEqual(check("- a.zip 1,234 bytes, b.py 10 byte\n"), [])

    def test_arabic_indic_digits_and_accusative_pass(self):
        self.assertEqual(check("- a.md ‏٣١٩٨ بايتًا\n"), [])

    def test_list_pairing_fifo_passes(self):
        self.assertEqual(check("- a.md، b.md: ‏100 بايت، ‏200 بايت\n"), [])

    def test_wrapped_block_pairing_passes(self):
        self.assertEqual(check("- ملف a.md\n  حجمه 100 بايت\n"), [])

    def test_inline_code_file_counts_and_pairs(self):
        self.assertEqual(check("- `a.md` ‏100 بايت\n"), [])

    def test_no_mention_passes_vacuously(self):
        self.assertEqual(check("- اختبارات 24/24، حد 200 MB، seq 23418\n"), [])

    def test_file_without_size_planted(self):
        self.assertEqual(check("- a.md بلا حجم\n"),
                         [f"{F} line=1 file=a.md"])

    def test_size_without_file_planted(self):
        self.assertEqual(check("- ZIP ‏7954 بايت\n"),
                         [f"{S} line=1 bytes=7954"])

    def test_two_files_one_size_fails_unpaired(self):
        self.assertEqual(check("- a.md و b.md ‏100 بايت\n"),
                         [f"{F} line=1 file=b.md"])

    def test_one_file_two_sizes_fails_extra(self):
        self.assertEqual(check("- a.md ‏100 بايت وكان 90 بايت\n"),
                         [f"{S} line=1 bytes=90"])

    def test_kb_does_not_count_as_byte_size(self):
        self.assertEqual(check("- a.md ‏5 KB\n"),
                         [f"{F} line=1 file=a.md"])

    def test_bare_number_and_bare_unit_do_not_count(self):
        self.assertEqual(check("- a.md ‏100\n\n- b.md بايت\n"),
                         [f"{F} line=1 file=a.md", f"{F} line=3 file=b.md"])

    def test_size_before_file_does_not_pair(self):
        self.assertEqual(check("- ‏100 بايت a.md\n"),
                         [f"{S} line=1 bytes=100", f"{F} line=1 file=a.md"])

    def test_size_in_next_block_does_not_pair(self):
        self.assertEqual(check("- a.md\n\n- ‏100 بايت\n"),
                         [f"{F} line=1 file=a.md", f"{S} line=3 bytes=100"])

    def test_repeated_mention_needs_own_size(self):
        t = "- a.md ‏100 بايت، ثم a.md مرة أخرى\n"
        self.assertEqual(check(t), [f"{F} line=1 file=a.md"])

    def test_decimal_size_invalid_and_unpaired(self):
        self.assertEqual(check("- a.md ‏12.5 بايت\n"),
                         [f"{I} line=1", f"{F} line=1 file=a.md"])

    def test_decimal_comma_invalid(self):
        self.assertEqual(check("- a.md ‏12,5 بايت\n"),
                         [f"{I} line=1", f"{F} line=1 file=a.md"])

    def test_negative_size_does_not_count(self):
        self.assertEqual(check("- a.md ‏-5 بايت\n"),
                         [f"{F} line=1 file=a.md"])

    def test_path_and_double_extension_pair(self):
        t = "- staging/x/MANIFEST.sha256 ‏509 بايت\n"
        self.assertEqual(check(t), [])

    def test_fenced_blockquote_comment_hidden(self):
        t = ("```\na.md\n100 بايت\n```\n\n> b.md\n\n"
             "<!-- c.md 100 بايت -->\n\n- d.md ‏1 بايت\n")
        self.assertEqual(check(t), [])

    def test_unclosed_fence_hides_nothing(self):
        t = "```\n- a.md بلا حجم\n"
        self.assertEqual(check(t), [f"{F} line=2 file=a.md"])

    def test_table_rows_do_not_cross_pair(self):
        t = "| a.md | بلا حجم |\n| b.md | 100 بايت |\n"
        self.assertEqual(check(t), [f"{F} line=1 file=a.md"])

    def test_unknown_extension_out_of_scope(self):
        self.assertEqual(check("- LICENSE و Dockerfile بلا حجم\n"), [])

    # R1 regressions (Muse 5 review seq 23515).
    def test_absolute_path_without_size_planted(self):
        self.assertEqual(check("- /tmp/a.md بلا حجم\n"),
                         [f"{F} line=1 file=/tmp/a.md"])

    def test_url_without_size_planted(self):
        t = "- https://example.com/dir/a.md بلا حجم\n"
        self.assertEqual(check(t),
                         [f"{F} line=1 file=https://example.com/dir/a.md"])

    def test_absolute_path_pairs_with_size(self):
        self.assertEqual(check("- /a.md ‏5 بايت\n"), [])

    def test_url_pairs_with_size(self):
        t = "- https://example.com/dir/a.md ‏5 بايت\n"
        self.assertEqual(check(t), [])

    def test_arabic_decimal_separator_invalid(self):
        self.assertEqual(check("- a.md ‏12٫5 بايت\n"),
                         [f"{I} line=1", f"{F} line=1 file=a.md"])

    def test_arabic_decimal_arabic_indic_invalid(self):
        self.assertEqual(check("- a.md ‏١٢٫٥ بايت\n"),
                         [f"{I} line=1", f"{F} line=1 file=a.md"])

    def test_leading_arabic_decimal_invalid(self):
        self.assertEqual(check("- a.md ‏٫5 بايت\n"),
                         [f"{I} line=1", f"{F} line=1 file=a.md"])

    def test_mismatched_fence_backtick_tilde_hides_nothing(self):
        t = "```\n- a.md بلا حجم\n~~~\n"
        self.assertEqual(check(t), [f"{F} line=2 file=a.md"])

    def test_mismatched_fence_tilde_backtick_hides_nothing(self):
        t = "~~~\n- a.md بلا حجم\n```\n"
        self.assertEqual(check(t), [f"{F} line=2 file=a.md"])

    def test_matched_tilde_fence_hides(self):
        t = "~~~\na.md\n100 بايت\n~~~\n\n- b.md ‏1 بايت\n"
        self.assertEqual(check(t), [])

    def test_mismatched_marker_inside_matched_fence_stays_hidden(self):
        t = "```\na.md\n~~~\nb.md\n```\n\n- c.md ‏1 بايت\n"
        self.assertEqual(check(t), [])


class CliTests(unittest.TestCase):
    def run_guard(self, *args):
        return subprocess.run(
            [sys.executable,
             str(Path(__file__).parent / "knowledge_file_size_guard.py"),
             *args], capture_output=True, text=True)

    def test_cli_clean_planted_missing(self):
        with tempfile.TemporaryDirectory() as d:
            clean = Path(d) / "clean.md"
            clean.write_text("- a.md ‏100 بايت\n", encoding="utf-8")
            planted = Path(d) / "planted.md"
            planted.write_text("- a.md\n", encoding="utf-8")
            self.assertEqual(self.run_guard(str(clean)).returncode, 0)
            r = self.run_guard(str(planted))
            self.assertEqual(r.returncode, 1)
            self.assertIn(F, r.stdout)
            r = self.run_guard(str(Path(d) / "absent.md"))
            self.assertEqual(r.returncode, 2)
            self.assertNotIn("Traceback", r.stderr)

    def test_cli_usage_and_bad_utf8(self):
        self.assertEqual(self.run_guard().returncode, 2)
        with tempfile.TemporaryDirectory() as d:
            bad = Path(d) / "bad.md"
            bad.write_bytes(b"\xff\xfe a.md")
            r = self.run_guard(str(bad))
            self.assertEqual(r.returncode, 2)
            self.assertNotIn("Traceback", r.stderr)


if __name__ == "__main__":
    unittest.main()
