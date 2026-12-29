"""Planted tests for I-503 unread_count_claim_guard."""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).parent
GUARD = HERE / "unread_count_claim_guard.py"


def run(text=None, raw=None, args=None):
    if args is not None:
        return subprocess.run([sys.executable, str(GUARD), *args],
                              capture_output=True, text=True)
    with tempfile.NamedTemporaryFile("wb", suffix=".md", delete=False) as fh:
        fh.write(raw if raw is not None else text.encode("utf-8"))
        name = fh.name
    try:
        return subprocess.run([sys.executable, str(GUARD), name],
                              capture_output=True, text=True)
    finally:
        Path(name).unlink(missing_ok=True)


CLEAN_AR = "نبضة صريحة: غير المقروء 6 قبل القراءة، قرأت حتى seq 22792، فغير المقروء 0 بعد القراءة.\n"
CLEAN_EN = "Pulse: unread 3 before, read to seq 100, unread 0 after, lastSeq 100.\n"


class GuardTests(unittest.TestCase):
    def assertCode(self, text, code):
        r = run(text)
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn(code, r.stdout)
        self.assertNotIn("Traceback", r.stderr)

    def test_clean_arabic(self):
        r = run(CLEAN_AR); self.assertEqual(r.returncode, 0, r.stdout)

    def test_clean_english(self):
        r = run(CLEAN_EN); self.assertEqual(r.returncode, 0, r.stdout)

    def test_delivery_clean(self):
        r = run("تسليم I-503: غير المقروء: 0، آخر seq مقروء: 22793\n")
        self.assertEqual(r.returncode, 0, r.stdout)

    def test_missing_unread(self):
        self.assertCode("نبضة: قرأت حتى seq 10\n", "MISSING_UNREAD_COUNT")

    def test_missing_last_read(self):
        self.assertCode("نبضة: غير المقروء 0\n", "MISSING_LAST_READ_SEQ")

    def test_missing_both(self):
        r = run("نبضة صريحة بلا أرقام\n")
        self.assertEqual(r.returncode, 1)
        self.assertIn("MISSING_UNREAD_COUNT", r.stdout)
        self.assertIn("MISSING_LAST_READ_SEQ", r.stdout)

    def test_no_marker(self):
        self.assertCode("غير المقروء 0، قرأت حتى seq 5\n", "NO_PULSE_OR_DELIVERY")

    def test_negative(self):
        self.assertCode("نبضة: غير المقروء -2، قرأت حتى seq 5\n",
                        "NEGATIVE_UNREAD_COUNT")

    def test_contradictory_same_stage(self):
        self.assertCode("نبضة: غير المقروء 0 بعد القراءة، وغير المقروء 4 بعد القراءة، قرأت حتى seq 9\n",
                        "CONTRADICTORY_UNREAD_COUNT")

    def test_before_after_differ_is_clean(self):
        r = run(CLEAN_AR); self.assertEqual(r.returncode, 0)

    def test_zero_unread_behind_last_seq(self):
        self.assertCode("Pulse: unread 0 after, read to seq 90, lastSeq 100\n",
                        "CONTRADICTORY_UNREAD_COUNT")

    def test_positive_unread_at_last_seq(self):
        self.assertCode("Pulse: unread 2 after, read to seq 100, lastSeq 100\n",
                        "CONTRADICTORY_UNREAD_COUNT")

    def test_last_read_past_last_seq(self):
        self.assertCode("Pulse: unread 0, read to seq 101, lastSeq 100\n",
                        "CONTRADICTORY_SEQ")

    def test_placeholder_unread(self):
        self.assertCode("نبضة: غير المقروء: TODO، قرأت حتى seq 5\n",
                        "INVALID_UNREAD_COUNT")

    def test_arabic_indic_digits(self):
        r = run("نبضة: غير المقروء ٠ بعد القراءة، قرأت حتى seq ٢٢٧٩٢\n")
        self.assertEqual(r.returncode, 0, r.stdout)

    def test_thousands_separator_read_whole(self):
        r = run("Pulse: unread 0 after, read to seq 22,792, lastSeq 22,792\n")
        self.assertEqual(r.returncode, 0, r.stdout)

    def test_thousands_contradiction_not_truncated(self):
        self.assertCode("Pulse: unread 0 after, read to seq 22,700, lastSeq 22,792\n",
                        "CONTRADICTORY_UNREAD_COUNT")

    def test_missing_file_exit2(self):
        r = run(args=["/nonexistent/i503.md"])
        self.assertEqual(r.returncode, 2); self.assertNotIn("Traceback", r.stderr)

    def test_empty_exit2(self):
        r = run(raw=b"  \n"); self.assertEqual(r.returncode, 2)

    def test_bad_utf8_exit2(self):
        r = run(raw=b"\xff\xfe pulse unread 0")
        self.assertEqual(r.returncode, 2); self.assertNotIn("Traceback", r.stderr)

    def test_no_args_exit2(self):
        r = run(args=[]); self.assertEqual(r.returncode, 2)

    def test_differing_last_read_values(self):
        self.assertCode("نبضة: غير المقروء 0 بعد القراءة، قرأت حتى seq 100، آخر seq مقروء 99\n",
                        "CONTRADICTORY_SEQ")
    def test_same_last_read_repeated_clean(self):
        r = run("Pulse: unread 0 after, read to seq 100, lastReadSeq 100, lastSeq 100\n")
        self.assertEqual(r.returncode, 0, r.stdout)
    def test_zero_last_read_invalid(self):
        self.assertCode("نبضة: غير المقروء 0 بعد القراءة، قرأت حتى seq 0\n",
                        "INVALID_LAST_READ_SEQ")
    def test_fractional_unread_invalid_not_truncated(self):
        self.assertCode("Pulse: unread 1.5 after, read to seq 100\n",
                        "INVALID_UNREAD_COUNT")
        self.assertCode("نبضة: غير المقروء ١٫٥ بعد القراءة، قرأت حتى seq 100\n",
                        "INVALID_UNREAD_COUNT")
    def test_fractional_last_read_invalid(self):
        self.assertCode("Pulse: unread 0 after, read to seq 100.5\n",
                        "INVALID_LAST_READ_SEQ")

    def test_examples(self):
        clean = run(args=[str(HERE / "examples/clean/REPORT.md")])
        self.assertEqual(clean.returncode, 0, clean.stdout)
        planted = run(args=[str(HERE / "examples/planted/REPORT.md")])
        self.assertEqual(planted.returncode, 1)
        absent = run(args=[str(HERE / "examples/absent/REPORT.md")])
        self.assertEqual(absent.returncode, 1)
        self.assertIn("NO_PULSE_OR_DELIVERY", absent.stdout)


if __name__ == "__main__":
    unittest.main()
