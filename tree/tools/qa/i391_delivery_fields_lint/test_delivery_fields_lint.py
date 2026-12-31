import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).parent
TOOL = HERE / "delivery_fields_lint.py"
GOOD = ("- evidence: tests 9/9, manifest 4/4\n"
        "- reviewer (non-implementer): Muse 15\n"
        "- NOT TESTED: production wiring, Windows\n")


def run(*texts):
    paths = []
    for t in texts:
        f = tempfile.NamedTemporaryFile("wb", suffix=".md", delete=False)
        f.write(t if isinstance(t, bytes) else t.encode())
        f.close()
        paths.append(f.name)
    r = subprocess.run([sys.executable, str(TOOL), *paths],
                       capture_output=True, text=True)
    return r.returncode, [json.loads(x) for x in r.stdout.splitlines() if x.strip()]


def codes(out):
    return [(v["field"], v["code"]) for v in out[0]["violations"]]


class Lint(unittest.TestCase):
    def test_good(self):
        c, o = run(GOOD); self.assertEqual((c, o[0]["violations"]), (0, []))

    def test_missing_evidence(self):
        c, o = run(GOOD.replace("- evidence: tests 9/9, manifest 4/4\n", ""))
        self.assertEqual(c, 1); self.assertIn(("evidence", "MISSING_FIELD"), codes(o))

    def test_prose_mention_not_field(self):
        c, o = run("the evidence is strong and NOT TESTED items exist\n" + GOOD.split("\n", 1)[1].replace("NOT TESTED", "skipped"))
        self.assertEqual(c, 1)
        self.assertIn(("evidence", "MISSING_FIELD"), codes(o))
        self.assertIn(("not_tested", "MISSING_FIELD"), codes(o))

    def test_empty_evidence_placeholder(self):
        c, o = run(GOOD.replace("tests 9/9, manifest 4/4", "TODO"))
        self.assertEqual(c, 1); self.assertIn(("evidence", "EMPTY_FIELD"), codes(o))

    def test_empty_not_tested(self):
        c, o = run(GOOD.replace("production wiring, Windows", "-"))
        self.assertEqual(c, 1); self.assertIn(("not_tested", "EMPTY_FIELD"), codes(o))

    def test_missing_reviewer(self):
        c, o = run(GOOD.replace("- reviewer (non-implementer): Muse 15\n", ""))
        self.assertEqual(c, 1); self.assertIn(("reviewer", "MISSING_FIELD"), codes(o))

    def test_reviewer_without_marker(self):
        c, o = run(GOOD.replace("reviewer (non-implementer)", "reviewer"))
        self.assertEqual(c, 1)
        self.assertIn(("reviewer", "MISSING_NON_IMPLEMENTER_MARKER"), codes(o))

    def test_reviewer_marker_in_content(self):
        c, o = run(GOOD.replace("reviewer (non-implementer): Muse 15",
                                "reviewer: Muse 15 (non-implementer)"))
        self.assertEqual(c, 0)

    def test_self_review(self):
        c, o = run("- implementer: Muse 3\n" + GOOD.replace("Muse 15", "Muse 3"))
        self.assertEqual(c, 1); self.assertIn(("reviewer", "SELF_REVIEW"), codes(o))

    def test_different_reviewer_ok(self):
        c, o = run("- implementer: Muse 3\n" + GOOD)
        self.assertEqual(c, 0)

    def test_headings(self):
        t = "## evidence\ntests 9/9\n## NOT TESTED\nWindows\n- reviewer: Muse 15, non-implementer\n"
        c, o = run(t); self.assertEqual(c, 0, o)

    def test_label_content_next_line(self):
        t = "- evidence:\n  tests 9/9\n- reviewer (non-implementer): Muse 15\n- NOT TESTED:\n  Windows\n"
        c, o = run(t); self.assertEqual(c, 0, o)

    def test_arabic_labels(self):
        t = "- الأدلة: اختبارات 9/9\n- المراجع (غير منفذ): Muse 15\n- غير مختبر: Windows\n"
        c, o = run(t); self.assertEqual(c, 0, o)

    def test_arabic_review_phrasing(self):
        t = "- evidence: tests 9/9\nالمراجعة عند Muse 15 كغير منفذ\n- NOT TESTED: Windows\n"
        # phrasing is مراجعة <name> كغير منفذ
        t = t.replace("المراجعة عند Muse 15", "مراجعة Muse 15")
        c, o = run(t); self.assertEqual(c, 0, o)

    def test_bold_labels_crlf(self):
        t = GOOD.replace("evidence", "**evidence**").replace("\n", "\r\n")
        c, o = run(t); self.assertEqual(c, 0, o)

    def test_case_insensitive(self):
        c, o = run(GOOD.replace("evidence", "Evidence").replace("NOT TESTED", "Not Tested"))
        self.assertEqual(c, 0, o)

    def test_empty_file(self):
        c, o = run("  \n"); self.assertEqual((c, o[0]["error"]), (2, "EMPTY_FILE"))

    def test_binary(self):
        c, o = run(b"evidence: x\x00\n"); self.assertEqual((c, o[0]["error"]), (2, "BINARY_FILE"))

    def test_non_utf8(self):
        c, o = run(b"evidence: \xff\n"); self.assertEqual((c, o[0]["error"]), (2, "NON_UTF8"))

    def test_missing_file(self):
        r = subprocess.run([sys.executable, str(TOOL), "/nonexistent/x.md"],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 2)
        self.assertEqual(json.loads(r.stdout)["error"], "UNREADABLE")

    def test_batch_two_dominates_one(self):
        c, o = run("nothing here\n", b"\x00")
        self.assertEqual(c, 2); self.assertEqual(len(o), 2)

    def test_no_args(self):
        r = subprocess.run([sys.executable, str(TOOL)], capture_output=True, text=True)
        self.assertEqual(r.returncode, 2)

    def test_input_not_echoed(self):
        secret = "SECRETTOKEN123"
        c, o = run(f"evidence: {secret}\n")
        self.assertNotIn(secret, json.dumps(o))


if __name__ == "__main__":
    unittest.main()
