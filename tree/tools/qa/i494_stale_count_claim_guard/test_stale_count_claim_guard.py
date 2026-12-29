import os
import subprocess
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from stale_count_claim_guard import check_text

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = "COUNT_CLAIM_WITHOUT_SOURCE"
DATE = "COUNT_CLAIM_WITHOUT_DATE"


class GuardTests(unittest.TestCase):
    def test_no_count_claim_clean(self):
        self.assertEqual(check_text("تقرير بلا أعداد."), [])
        self.assertEqual(check_text("المهمة I-494 عند seq 22698."), [])
        self.assertEqual(check_text("النسبة 71% والحجم 450706 بايت."), [])

    def test_sourced_and_dated_clean(self):
        self.assertEqual(check_text(
            "غير المقروء 3 عند فحص الوارد بتاريخ 2026-12-28."), [])
        self.assertEqual(check_text(
            "عدد الملفات 7 في قائمة Knowledge بتاريخ 2026-12-28."), [])
        self.assertEqual(check_text(
            "total 12 messages, measured in the inbox on 2026-12-28."), [])
        self.assertEqual(check_text(
            "unread 0 at inbox check 18:40 EET."), [])

    def test_header_line_covers_claim(self):
        self.assertEqual(check_text(
            "فحص الوارد 2026-12-28 18:40 EET\nغير المقروء 3."), [])

    def test_missing_both(self):
        self.assertEqual(check_text("غير المقروء 3."), [DATE, SRC])
        self.assertEqual(check_text("12 messages."), [DATE, SRC])

    def test_missing_source_only(self):
        self.assertEqual(check_text("عدد الرسائل 12 بتاريخ 2026-12-28."),
                         [SRC])

    def test_missing_date_only(self):
        self.assertEqual(check_text("غير المقروء 3 عند فحص الوارد."),
                         [DATE])
        self.assertEqual(check_text("7 files in the Knowledge listing."),
                         [DATE])

    def test_arabic_indic_digits(self):
        self.assertEqual(check_text("غير المقروء ٣."), [DATE, SRC])
        self.assertEqual(check_text(
            "غير المقروء ٣ عند فحص الوارد ٢٠٢٦-١٢-٢٨."), [])

    def test_not_numeric(self):
        self.assertIn("COUNT_NOT_NUMERIC", check_text("عدد الملفات tbd."))
        self.assertIn("COUNT_NOT_NUMERIC", check_text("tbd messages."))

    def test_stale_paragraph_does_not_cover(self):
        # Source/date in an earlier paragraph must not bless a later claim.
        text = ("فحص الوارد بتاريخ 2026-12-28.\n\nغير المقروء 3.")
        self.assertEqual(check_text(text), [DATE, SRC])

    def test_one_bad_claim_among_good(self):
        text = ("غير المقروء 3 عند فحص الوارد بتاريخ 2026-12-28. "
                "عدد المهام 9.")
        self.assertEqual(check_text(text), [DATE, SRC])

    def test_cli_exits(self):
        guard = os.path.join(HERE, "stale_count_claim_guard.py")
        clean = subprocess.run(
            [sys.executable, guard, os.path.join(HERE, "samples/clean.md")],
            capture_output=True, text=True)
        self.assertEqual(clean.returncode, 0, clean.stdout + clean.stderr)
        planted = subprocess.run(
            [sys.executable, guard, os.path.join(HERE, "samples/planted.md")],
            capture_output=True, text=True)
        self.assertEqual(planted.returncode, 1)
        for code in (SRC, DATE, "COUNT_NOT_NUMERIC"):
            self.assertIn(code, planted.stdout)
        absent = subprocess.run(
            [sys.executable, guard, os.path.join(HERE, "samples/nope.md")],
            capture_output=True, text=True)
        self.assertEqual(absent.returncode, 2)
        self.assertIn("UNREADABLE_INPUT", absent.stdout)
        self.assertNotIn("Traceback", absent.stderr)

    def test_cli_broken_utf8_and_empty(self):
        guard = os.path.join(HERE, "stale_count_claim_guard.py")
        for name, data in (("broken", b"\xff\xfe\x00"), ("empty", b"  \n")):
            path = os.path.join(HERE, "samples", "_tmp_" + name + ".md")
            with open(path, "wb") as fh:
                fh.write(data)
            try:
                run = subprocess.run([sys.executable, guard, path],
                                     capture_output=True, text=True)
                self.assertEqual(run.returncode, 2)
                self.assertNotIn("Traceback", run.stderr)
            finally:
                os.remove(path)


if __name__ == "__main__":
    unittest.main()
