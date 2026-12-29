import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from exclusive_path_scope_guard import check

CLEAN = """Delivery manifest. Exclusive path `tree/tools/qa/i507_exclusive_path_scope/` only.
{"path": "tree/tools/qa/i507_exclusive_path_scope/guard.py"}
tree/tools/qa/i507_exclusive_path_scope/examples/clean/REPORT.md
"""
PLANTED = CLEAN + '{"path": "tree/tools/qa/other/guard.py"}\n'


class CheckTests(unittest.TestCase):
    def test_clean(self):
        self.assertEqual(check([CLEAN]), [])

    def test_outside_entry(self):
        self.assertIn("OUTSIDE_EXCLUSIVE_PATH", check([PLANTED]))

    def test_traversal_entry(self):
        text = CLEAN + "tree/tools/qa/i507_exclusive_path_scope/../secret.txt\n"
        self.assertIn("PATH_TRAVERSAL", check([text]))

    def test_traversal_json(self):
        text = CLEAN + '{"path": "../etc/passwd"}\n'
        self.assertIn("PATH_TRAVERSAL", check([text]))

    def test_absolute_entry(self):
        text = CLEAN + '{"path": "/etc/passwd"}\n'
        self.assertIn("OUTSIDE_EXCLUSIVE_PATH", check([text]))

    def test_missing_declaration(self):
        text = 'Delivery manifest.\n{"path": "tree/a/b.py"}\n'
        self.assertIn("MISSING_EXCLUSIVE_PATH", check([text]))

    def test_arabic_declaration(self):
        text = ("تسليم. مسار حصري tree/tools/qa/i507_exclusive_path_scope/ فقط.\n"
                "tree/tools/qa/i507_exclusive_path_scope/guard.py\n")
        self.assertEqual(check([text]), [])

    def test_missing_entries(self):
        text = "Delivery. Exclusive path `tree/tools/qa/x/` only.\n"
        self.assertIn("MISSING_ENTRIES", check([text]))

    def test_no_marker(self):
        self.assertEqual(check(["tree/a/b.py\n"]), ["NO_DELIVERY_OR_MANIFEST"])

    def test_prefix_sibling_not_inside(self):
        text = CLEAN + "tree/tools/qa/i507_exclusive_path_scope_evil/guard.py\n"
        self.assertIn("OUTSIDE_EXCLUSIVE_PATH", check([text]))

    def test_across_files(self):
        a = "Delivery. Exclusive path `tree/tools/qa/x/` only.\n"
        b = 'Manifest {"path": "tree/tools/qa/y/guard.py"}\n'
        self.assertIn("OUTSIDE_EXCLUSIVE_PATH", check([a, b]))

    def test_json_unicode_escape_traversal(self):
        text = CLEAN + ('{"path": "tree/tools/qa/i507_exclusive_path_scope/'
                        '\\u002e\\u002e/secret.txt"}\n')
        self.assertIn("PATH_TRAVERSAL", check([text]))

    def test_json_unicode_escape_slash_traversal(self):
        text = CLEAN + ('{"path": "tree/tools/qa/i507_exclusive_path_scope'
                        '\\u002f..\\u002fsecret.txt"}\n')
        self.assertIn("PATH_TRAVERSAL", check([text]))

    def test_negated_declaration_english(self):
        text = ("Delivery manifest. No exclusive path `tree/tools/qa/x/` "
                "was declared.\ntree/tools/qa/x/guard.py\n")
        self.assertIn("MISSING_EXCLUSIVE_PATH", check([text]))

    def test_declaration_not_declared_suffix(self):
        text = ("Delivery manifest. Exclusive path `tree/tools/qa/x/` "
                "not declared.\ntree/tools/qa/x/guard.py\n")
        self.assertIn("MISSING_EXCLUSIVE_PATH", check([text]))

    def test_negated_declaration_arabic(self):
        text = ("تسليم. لا مسار حصري tree/tools/qa/x/ معلن.\n"
                "tree/tools/qa/x/guard.py\n")
        self.assertIn("MISSING_EXCLUSIVE_PATH", check([text]))

    def test_declaration_in_fence_only(self):
        text = ("Delivery manifest.\n```\n"
                "Exclusive path `tree/tools/qa/x/` only.\n```\n"
                "tree/tools/qa/x/guard.py\n")
        self.assertIn("MISSING_EXCLUSIVE_PATH", check([text]))

    def test_declaration_in_html_comment_only(self):
        text = ("Delivery manifest.\n"
                "<!-- Exclusive path `tree/tools/qa/x/` only. -->\n"
                "tree/tools/qa/x/guard.py\n")
        self.assertIn("MISSING_EXCLUSIVE_PATH", check([text]))

    def test_genuine_declaration_after_fenced_example(self):
        text = ("Delivery manifest.\n```\n"
                "Exclusive path `tree/tools/qa/y/` only.\n```\n"
                "Exclusive path `tree/tools/qa/x/` only.\n"
                "tree/tools/qa/x/guard.py\n")
        self.assertEqual(check([text]), [])

    def test_declared_repeated_clean(self):
        text = CLEAN + "tree/tools/qa/i507_exclusive_path_scope/\n"
        self.assertEqual(check([text]), [])

    def test_planted_entry_in_fence_fails(self):
        self.assertIn("OUTSIDE_EXCLUSIVE_PATH",
                      check([CLEAN + "```\ntree/other/guard.py\n```\n"]))

    def test_planted_entry_in_html_comment_fails(self):
        self.assertIn("OUTSIDE_EXCLUSIVE_PATH",
                      check([CLEAN + "<!-- tree/other/guard.py -->\n"]))

    def test_traversal_entry_in_fence_fails(self):
        text = CLEAN + ("```\ntree/tools/qa/i507_exclusive_path_scope/"
                        "../secret.txt\n```\n")
        self.assertIn("PATH_TRAVERSAL", check([text]))

    def test_traversal_entry_in_html_comment_fails(self):
        text = CLEAN + ("<!-- tree/tools/qa/i507_exclusive_path_scope/"
                        "../secret.txt -->\n")
        self.assertIn("PATH_TRAVERSAL", check([text]))

    def test_declaration_in_unclosed_fence_only(self):
        text = ("Delivery manifest.\n```\n"
                "Exclusive path `tree/tools/qa/x/` only.\n"
                "tree/tools/qa/x/guard.py\n")
        self.assertIn("MISSING_EXCLUSIVE_PATH", check([text]))

    def test_declaration_in_unclosed_html_comment_only(self):
        text = ("Delivery manifest.\n"
                "<!-- Exclusive path `tree/tools/qa/x/` only.\n"
                "tree/tools/qa/x/guard.py\n")
        self.assertIn("MISSING_EXCLUSIVE_PATH", check([text]))


class CliTests(unittest.TestCase):
    def run_guard(self, *args):
        guard = Path(__file__).parent / "exclusive_path_scope_guard.py"
        return subprocess.run([sys.executable, str(guard), *args],
                              capture_output=True, text=True)

    def write(self, text):
        f = tempfile.NamedTemporaryFile("w", suffix=".md", delete=False,
                                        encoding="utf-8")
        f.write(text); f.close(); return f.name

    def test_cli_clean_exit_0(self):
        self.assertEqual(self.run_guard(self.write(CLEAN)).returncode, 0)

    def test_cli_planted_exit_1(self):
        r = self.run_guard(self.write(PLANTED))
        self.assertEqual(r.returncode, 1)
        self.assertIn("OUTSIDE_EXCLUSIVE_PATH", r.stdout)

    def test_cli_missing_exit_2_no_traceback(self):
        r = self.run_guard("/nonexistent/manifest.json")
        self.assertEqual(r.returncode, 2)
        self.assertNotIn("Traceback", r.stderr)

    def test_cli_no_args_exit_2(self):
        self.assertEqual(self.run_guard().returncode, 2)

    def test_cli_empty_exit_2(self):
        self.assertEqual(self.run_guard(self.write(" \n")).returncode, 2)

    def test_cli_bad_utf8_exit_2(self):
        f = tempfile.NamedTemporaryFile("wb", suffix=".md", delete=False)
        f.write(b"\xff\xfe delivery"); f.close()
        r = self.run_guard(f.name)
        self.assertEqual(r.returncode, 2)
        self.assertNotIn("Traceback", r.stderr)


if __name__ == "__main__":
    unittest.main()
