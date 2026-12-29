import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from not_tested_completeness_guard import check

CLEAN = """Delivery.
NOT TESTED:
- BLOCKED: Leader acceptance and I-00 gate, since 2026-12-28; owner: Leader; next: acceptance then I-00
- NOT DONE YET: production/CI wiring; owner: Leader; next: name a later slice
"""
ARABIC = """NOT TESTED:
- محظور: قبول Leader وبوابة I-00؛ المالك: Leader؛ الخطوة التالية: القبول ثم البوابة
- غير منجز بعد: ربط CI؛ المالك: Leader؛ الخطوة التالية: تسمية شريحة لاحقة
"""


def codes(text):
    return [e.split()[0].rstrip(":") for e in check(text)]


class GuardTests(unittest.TestCase):
    def test_clean_passes(self):
        self.assertEqual(check(CLEAN), [])

    def test_arabic_labels_pass(self):
        self.assertEqual(check(ARABIC), [])

    def test_missing_section(self):
        self.assertIn("MISSING_SECTION", codes("all done\n"))

    def test_empty_section(self):
        self.assertIn("EMPTY_SECTION", codes("NOT TESTED:\n"))

    def test_hidden_section_does_not_count(self):
        self.assertIn("MISSING_SECTION", codes("<!-- NOT TESTED:\n- BLOCKED: x; owner: A; next: B\n-->\n"))

    def test_fenced_section_does_not_count(self):
        self.assertIn("MISSING_SECTION", codes("```\nNOT TESTED:\n- BLOCKED: x; owner: A; next: B\n```\n"))

    def test_unclassified_item(self):
        t = CLEAN.replace("- BLOCKED:", "- CI and merge")
        self.assertIn("UNCLASSIFIED", codes(t))

    def test_blocked_without_reason(self):
        t = CLEAN.replace("Leader acceptance and I-00 gate, since 2026-12-28", "TBD")
        self.assertIn("MISSING_REASON", codes(t))

    def test_missing_owner(self):
        t = CLEAN.replace("owner: Leader; next: name", "next: name")
        self.assertIn("MISSING_OWNER", codes(t))

    def test_placeholder_owner(self):
        t = CLEAN.replace("owner: Leader; next: name", "owner: بلا مالك; next: name")
        self.assertIn("MISSING_OWNER", codes(t))

    def test_missing_next(self):
        t = CLEAN.replace("; next: name a later slice", "")
        self.assertIn("MISSING_NEXT", codes(t))

    def test_placeholder_next(self):
        t = CLEAN.replace("next: name a later slice", "next: TBD")
        self.assertIn("MISSING_NEXT", codes(t))

    def test_only_blocked_class(self):
        t = "\n".join(CLEAN.splitlines()[:3]) + "\n"
        self.assertIn("MISSING_NOT_DONE_CLASS", codes(t))

    def test_only_not_done_class(self):
        lines = CLEAN.splitlines()
        t = "\n".join([lines[1], lines[3]]) + "\n"
        self.assertIn("MISSING_BLOCKED_CLASS", codes(t))

    def test_cli_clean_exit_0(self):
        with tempfile.NamedTemporaryFile("w", suffix=".md", delete=False) as f:
            f.write(CLEAN)
            name = f.name
        r = subprocess.run([sys.executable, "not_tested_completeness_guard.py", name],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 0)

    def test_cli_planted_exit_1(self):
        with tempfile.NamedTemporaryFile("w", suffix=".md", delete=False) as f:
            f.write("NOT TESTED:\n- merge and CI\n")
            name = f.name
        r = subprocess.run([sys.executable, "not_tested_completeness_guard.py", name],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 1)

    def test_cli_missing_file_exit_2(self):
        r = subprocess.run([sys.executable, "not_tested_completeness_guard.py", "no-such-file.md"],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 2)

    def test_cli_no_arg_exit_2(self):
        r = subprocess.run([sys.executable, "not_tested_completeness_guard.py"],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 2)

    # --- R1 regression probes (Muse 13 review, seq 23599) ---
    def test_r1_second_incomplete_section_fails(self):
        t = CLEAN + "\nNOT TESTED:\n- BLOCKED: gate; owner: Leader; next: I-00\n"
        self.assertIn("MISSING_NOT_DONE_CLASS", codes(t))

    def test_r1_second_empty_section_fails(self):
        self.assertIn("EMPTY_SECTION", codes(CLEAN + "\nNOT TESTED:\n"))

    def test_r1_second_complete_section_passes(self):
        self.assertEqual(check(CLEAN + "\n" + CLEAN), [])

    def test_r1_tilde_fenced_section_does_not_count(self):
        t = "~~~\nNOT TESTED:\n- BLOCKED: x; owner: A; next: B\n" \
            "- NOT DONE YET: y; owner: A; next: B\n~~~\n"
        self.assertIn("MISSING_SECTION", codes(t))

    def test_r1_indented_section_does_not_count(self):
        t = "    NOT TESTED:\n    - BLOCKED: x; owner: A; next: B\n" \
            "    - NOT DONE YET: y; owner: A; next: B\n"
        self.assertIn("MISSING_SECTION", codes(t))

    def test_r1_hidden_then_visible_complete_passes(self):
        t = "~~~\nNOT TESTED:\n- merge\n~~~\n" + CLEAN
        self.assertEqual(check(t), [])

    def test_r1_free_placeholders_fail(self):
        cases = [
            ("Leader acceptance and I-00 gate, since 2026-12-28",
             "pending determination later", "MISSING_REASON"),
            ("owner: Leader; next: name", "owner: to be determined later; next: name",
             "MISSING_OWNER"),
            ("owner: Leader; next: name", "owner: سيتم تحديده فيما بعد; next: name",
             "MISSING_OWNER"),
            ("owner: Leader; next: name", "owner: nobody; next: name", "MISSING_OWNER"),
            ("owner: Leader; next: name", "owner: لا مالك له; next: name", "MISSING_OWNER"),
            ("next: name a later slice", "next: will decide later", "MISSING_NEXT"),
            ("next: name a later slice", "next: يحدد فيما بعد", "MISSING_NEXT"),
            ("next: name a later slice", "next: سيُحدَّد فيما بعد", "MISSING_NEXT"),
        ]
        for old, new, want in cases:
            with self.subTest(new=new):
                self.assertIn(want, codes(CLEAN.replace(old, new)))

    def test_r1_real_values_containing_words_pass(self):
        t = CLEAN.replace("owner: Leader; next: name a later slice",
                          "owner: someone named Muse 13; next: review later by Muse 13")
        self.assertEqual(check(t), [])

    def test_r1_contradictory_duplicate_fields_fail(self):
        t = CLEAN.replace("owner: Leader; next: acceptance then I-00",
                          "owner: Leader; owner: TBD; next: review; next: TBD")
        got = codes(t)
        self.assertIn("DUPLICATE_OWNER", got)
        self.assertIn("DUPLICATE_NEXT", got)
        self.assertIn("MISSING_OWNER", got)
        self.assertIn("MISSING_NEXT", got)

    def test_samples(self):
        base = Path(__file__).parent / "samples"
        self.assertEqual(check((base / "clean.md").read_text(encoding="utf-8")), [])
        planted = codes((base / "planted.md").read_text(encoding="utf-8"))
        for want in ("UNCLASSIFIED", "MISSING_OWNER", "MISSING_NEXT"):
            self.assertIn(want, planted)


if __name__ == "__main__":
    unittest.main()
