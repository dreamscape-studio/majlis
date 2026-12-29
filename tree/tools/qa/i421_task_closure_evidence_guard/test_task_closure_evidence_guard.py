import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).parent
GUARD = HERE / "task_closure_evidence_guard.py"
OK = ("Task closure for I-421.\n"
      "evidence: unittest 14/14, manifest 6/6\n"
      "non-executor-review: Muse 15 accepted on evidence\n"
      "NOT TESTED: BLOCKED gate I-00; NOT DONE YET production wiring\n")


def run(*texts):
    with tempfile.TemporaryDirectory() as d:
        paths = []
        for i, t in enumerate(texts):
            p = Path(d) / f"f{i}.txt"
            p.write_bytes(t) if isinstance(t, bytes) else p.write_text(t, encoding="utf-8")
            paths.append(str(p))
        r = subprocess.run([sys.executable, str(GUARD), *paths],
                           capture_output=True, text=True)
        return r.returncode, json.loads(r.stdout)


def codes(out, i=0):
    return out["results"][i]["codes"]


class Guard(unittest.TestCase):
    def test_clean(self):
        rc, out = run(OK)
        self.assertEqual((rc, codes(out)), (0, []))

    def test_no_topic_clean(self):
        rc, out = run("Relay setup only.\n")
        self.assertEqual((rc, codes(out)), (0, []))

    def test_missing_evidence(self):
        rc, out = run(OK.replace("evidence: unittest 14/14, manifest 6/6\n", ""))
        self.assertIn("CLOSURE_WITHOUT_EVIDENCE", codes(out))

    def test_empty_evidence_marker(self):
        rc, out = run(OK.replace("evidence: unittest 14/14, manifest 6/6",
                                 "evidence:"))
        self.assertIn("CLOSURE_WITHOUT_EVIDENCE", codes(out))

    def test_missing_review(self):
        rc, out = run(OK.replace(
            "non-executor-review: Muse 15 accepted on evidence\n", ""))
        self.assertIn("CLOSURE_WITHOUT_NON_EXECUTOR_REVIEW", codes(out))

    def test_not_tested_missing(self):
        rc, out = run(OK.replace(
            "NOT TESTED: BLOCKED gate I-00; NOT DONE YET production wiring\n",
            ""))
        self.assertIn("NOT_TESTED_NOT_SPLIT", codes(out))

    def test_not_tested_unsplit(self):
        rc, out = run(OK.replace(
            "NOT TESTED: BLOCKED gate I-00; NOT DONE YET production wiring",
            "NOT TESTED: some things"))
        self.assertIn("NOT_TESTED_NOT_SPLIT", codes(out))

    def test_double_closure(self):
        rc, out = run(OK + "The task was closed twice.\n")
        self.assertIn("DOUBLE_CLOSURE", codes(out))

    def test_arabic_double_closure(self):
        rc, out = run("إغلاق مهمة: إغلاق مزدوج.\n"
                       "دليل التسليم: اختبارات 14/14\n"
                       "مراجعة غير المنفذ: Muse 15\n"
                       "NOT TESTED: BLOCKED بوابة؛ NOT DONE YET ربط\n")
        self.assertIn("DOUBLE_CLOSURE", codes(out))

    def test_secret_literal_not_echoed(self):
        rc, out = run(OK + 'api_secret = "planted-literal-secret"\n')
        self.assertIn("SECRET_LITERAL", codes(out))
        self.assertNotIn("planted-literal-secret", json.dumps(out))

    def test_secret_placeholder_ok(self):
        rc, out = run(OK + 'api_secret = "${API_SECRET}"\n')
        self.assertEqual((rc, codes(out)), (0, []))

    def test_missing_empty_non_utf8(self):
        r = subprocess.run([sys.executable, str(GUARD), "/nonexistent/x"],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 2)
        rc, _ = run("Task closure.\n", b"\xff\xfe")
        self.assertEqual(rc, 2)
        rc2, _ = run("  \n")
        self.assertEqual(rc2, 2)

    def test_samples(self):
        clean = (HERE / "samples/clean.txt").read_text(encoding="utf-8")
        planted = (HERE / "samples/planted.txt").read_text(encoding="utf-8")
        rc, out = run(clean, planted)
        self.assertEqual(rc, 1)
        self.assertEqual(codes(out, 0), [])
        self.assertEqual(set(codes(out, 1)), {
            "CLOSURE_WITHOUT_EVIDENCE",
            "CLOSURE_WITHOUT_NON_EXECUTOR_REVIEW",
            "NOT_TESTED_NOT_SPLIT",
            "DOUBLE_CLOSURE",
            "SECRET_LITERAL"})


if __name__ == "__main__":
    unittest.main()
