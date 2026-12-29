import subprocess, sys, tempfile, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from seq_order_guard import check, main

class Guard(unittest.TestCase):
    def test_clean_increasing(self):
        self.assertEqual(check("assigned seq 10\ndelivered seq 12\nreviewed seq 15\n")[0], 0)
    def test_single_seq_ok(self):
        self.assertEqual(check("only seq 42 here\n")[0], 0)
    def test_duplicate_adjacent(self):
        code, msg = check("seq 10\nseq 10\n")
        self.assertEqual(code, 1); self.assertIn("DUPLICATE_SEQ", msg)
    def test_duplicate_nonadjacent_is_decreasing(self):
        code, msg = check("seq 10\nseq 12\nseq 10\n")
        self.assertEqual(code, 1); self.assertIn("DECREASING_SEQ", msg)
    def test_decreasing(self):
        code, msg = check("seq 20\nseq 19\n")
        self.assertEqual(code, 1); self.assertIn("DECREASING_SEQ", msg)
    def test_no_seq_absent(self):
        code, msg = check("a report with no numbers\n")
        self.assertEqual(code, 1); self.assertIn("NO_SEQ", msg)
    def test_empty(self):
        self.assertEqual(check("")[0], 1)
    def test_seq_forms(self):
        self.assertEqual(check("seq: 1 seq=2 SEQ 3 seq#4\n")[0], 0)
    def test_sequence_word_ignored(self):
        self.assertEqual(check("sequence 9 then seq 10\n")[0], 0)
    def test_missing_file_exit2(self):
        self.assertEqual(main(["x", "/nonexistent/REPORT.md"]), 2)
    def test_bad_utf8_exit2(self):
        with tempfile.NamedTemporaryFile("wb", suffix=".md", delete=False) as f:
            f.write(b"seq 1 \xff\xfe seq 2\n"); name = f.name
        self.assertEqual(main(["x", name]), 2)
    def test_no_arg_exit2(self):
        self.assertEqual(main(["x"]), 2)
    def test_cli_clean_and_planted(self):
        here = Path(__file__).parent
        for name, want in (("clean", 0), ("planted", 1)):
            r = subprocess.run([sys.executable, str(here/"seq_order_guard.py"),
                                str(here/"examples"/name/"REPORT.md")], capture_output=True, text=True)
            self.assertEqual(r.returncode, want, r.stdout + r.stderr)

if __name__ == "__main__":
    unittest.main()
