import subprocess, sys, tempfile, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from merge_queue_freshness_guard import check, main

class Guard(unittest.TestCase):
    def test_fresh_equal(self):
        self.assertEqual(check("# MERGE-QUEUE seq 100\n- update seq 90\n- update seq 100\n")[0], 0)
    def test_fresh_ahead(self):
        self.assertEqual(check("# MERGE-QUEUE seq: 120\n- seq 100\n")[0], 0)
    def test_stale(self):
        code, msg = check("# MERGE-QUEUE seq 100\n- seq 101\n")
        self.assertEqual(code, 1); self.assertIn("STALE_HEADER", msg)
    def test_stale_max_not_last(self):
        self.assertEqual(check("# MERGE-QUEUE seq=100\n- seq 150\n- seq 120\n")[0], 1)
    def test_header_seq_missing(self):
        code, msg = check("# MERGE-QUEUE\n- seq 1\n")
        self.assertEqual(code, 1); self.assertIn("HEADER_SEQ_MISSING", msg)
    def test_header_missing(self):
        self.assertEqual(check("# Queue seq 5\n- seq 5\n")[0], 1)
    def test_no_updates(self):
        code, msg = check("# MERGE-QUEUE seq 5\nno seqs here\n")
        self.assertEqual(code, 1); self.assertIn("NO_UPDATE_SEQ", msg)
    def test_empty(self):
        self.assertEqual(check("")[0], 1)
    def test_blank_lines_before_header(self):
        self.assertEqual(check("\n\n# MERGE-QUEUE seq 7\n- seq 7\n")[0], 0)
    def test_missing_file_exit2(self):
        self.assertEqual(main(["x", "/nonexistent/MERGE-QUEUE.md"]), 2)
    def test_invalid_utf8_exit2(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "MERGE-QUEUE.md"
            p.write_bytes(b"# MERGE-QUEUE seq 5\n- seq 5 \xff\xfe\n")
            r = subprocess.run([sys.executable, str(Path(__file__).parent/"merge_queue_freshness_guard.py"), str(p)], capture_output=True, text=True)
            self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
            self.assertIn("ERROR UNREADABLE", r.stdout)
            self.assertNotIn("Traceback", r.stderr)
    def test_cli_clean_and_stale(self):
        here = Path(__file__).parent
        for name, want in (("clean", 0), ("stale", 1)):
            r = subprocess.run([sys.executable, str(here/"merge_queue_freshness_guard.py"),
                                str(here/"examples"/name/"MERGE-QUEUE.md")], capture_output=True, text=True)
            self.assertEqual(r.returncode, want, r.stdout + r.stderr)

if __name__ == "__main__":
    unittest.main()
