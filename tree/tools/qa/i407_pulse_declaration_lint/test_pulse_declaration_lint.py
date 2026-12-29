import json, os, subprocess, sys, tempfile, unittest
HERE = os.path.dirname(os.path.abspath(__file__))
LINT = os.path.join(HERE, "pulse_declaration_lint.py")
CLEAN = "نوع النبضة: فحص مجدول. المهمة I-407. غير المقروء 0. المتبقي 39%."

def run(content, binary=False):
    with tempfile.TemporaryDirectory() as d:
        p = os.path.join(d, "pulse.txt")
        with open(p, "wb" if binary else "w") as f:
            f.write(content)
        r = subprocess.run([sys.executable, LINT, p], capture_output=True, text=True)
        return r.returncode, [json.loads(x) for x in r.stdout.splitlines() if x], r.stdout

class Lint(unittest.TestCase):
    def test_clean_arabic(self):
        self.assertEqual(run(CLEAN)[0], 0)
    def test_clean_english_not_known(self):
        code, _, _ = run("pulse type: scheduled. task I-407. unread: 3. limit NOT KNOWN")
        self.assertEqual(code, 0)
    def test_planted_all_missing_no_echo(self):
        code, rows, out = run("secret pulse text")
        self.assertEqual(code, 1)
        self.assertEqual(rows[0]["violations"],
                         ["MISSING_UNREAD", "MISSING_PULSE_TYPE",
                          "MISSING_TASK_NUMBER", "MISSING_LIMIT_DECLARATION"])
        self.assertNotIn("secret", out)
    def test_each_missing_named(self):
        cases = [
            ("نوع النبضة: فحص. I-407. المتبقي 39%.", "MISSING_UNREAD"),
            ("I-407. غير المقروء 0. المتبقي 39%.", "MISSING_PULSE_TYPE"),
            ("نوع النبضة: فحص. غير المقروء 0. المتبقي 39%.", "MISSING_TASK_NUMBER"),
            ("نوع النبضة: فحص. I-407. غير المقروء 0.", "MISSING_LIMIT_DECLARATION"),
        ]
        for text, code_name in cases:
            code, rows, _ = run(text)
            self.assertEqual((code, rows[0]["violations"]), (1, [code_name]))
    def test_unread_without_number_fails(self):
        code, rows, _ = run("نوع النبضة: فحص. I-407. غير المقروء قليل. NOT KNOWN")
        self.assertEqual(rows[0]["violations"], ["MISSING_UNREAD"])
        self.assertEqual(code, 1)
    def test_fail_closed(self):
        for content, binary, err in [("", False, "EMPTY_FILE"),
                                     (b"\xff\xfe", True, "NON_UTF8")]:
            code, rows, _ = run(content, binary)
            self.assertEqual((code, rows[0]["error"]), (2, err))
    def test_missing_no_args_batch(self):
        r = subprocess.run([sys.executable, LINT, "/nonexistent/x.txt"], capture_output=True, text=True)
        self.assertEqual(r.returncode, 2)
        r = subprocess.run([sys.executable, LINT], capture_output=True, text=True)
        self.assertEqual(r.returncode, 2)
        with tempfile.TemporaryDirectory() as d:
            bad = os.path.join(d, "bad.txt"); open(bad, "w").write("x")
            r = subprocess.run([sys.executable, LINT, bad, os.path.join(d, "missing.txt")],
                               capture_output=True, text=True)
            self.assertEqual(r.returncode, 2)

if __name__ == "__main__":
    unittest.main()
