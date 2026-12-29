import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCRIPT = HERE / "deferred_marker_check.py"


def run(*args):
    return subprocess.run([sys.executable, str(SCRIPT), *map(str, args)],
                          capture_output=True, text=True)


class DeferredMarkerGuardTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def write(self, name, text):
        p = self.root / name
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding="utf-8")
        return p

    def test_clean_dart_and_md_pass(self):
        a = self.write("a.dart", "// TODO(I-185): wire the guard\nvoid main() {}\n")
        b = self.write("b.md", "FIXME tracked as I-042 in this line.\nPlain text.\n")
        r = run(a, b)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("OK", r.stdout)

    def test_unreferenced_todo_fails_naming_file_and_line(self):
        a = self.write("a.dart", "void main() {}\n// TODO: later\n")
        r = run(a)
        self.assertEqual(r.returncode, 1)
        self.assertIn("a.dart:2", r.stdout)
        self.assertIn("TODO", r.stdout)

    def test_unreferenced_fixme_in_md_fails(self):
        b = self.write("b.md", "intro\nFIXME broken\n")
        r = run(b)
        self.assertEqual(r.returncode, 1)
        self.assertIn("b.md:2", r.stdout)
        self.assertIn("FIXME", r.stdout)

    def test_reference_on_other_line_does_not_count(self):
        a = self.write("a.dart", "// see I-185\n// TODO: later\n")
        r = run(a)
        self.assertEqual(r.returncode, 1)
        self.assertIn("a.dart:2", r.stdout)

    def test_malformed_reference_does_not_count(self):
        a = self.write("a.dart", "// TODO I-85 too short\n// FIXME I-1855 too long\n")
        r = run(a)
        self.assertEqual(r.returncode, 1)
        self.assertIn("a.dart:1", r.stdout)
        self.assertIn("a.dart:2", r.stdout)

    def test_lowercase_and_embedded_words_are_not_markers(self):
        a = self.write("a.dart", "// todo later\n// TODOLIST is a name\n")
        r = run(a)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_unsupported_type_exits_2(self):
        p = self.write("c.txt", "TODO\n")
        r = run(p)
        self.assertEqual(r.returncode, 2)
        self.assertIn("unsupported", r.stderr)

    def test_missing_path_and_no_args_exit_2(self):
        self.assertEqual(run(self.root / "nope.dart").returncode, 2)
        self.assertEqual(run().returncode, 2)

    def test_directory_recursion_checks_only_supported(self):
        self.write("sub/ok.md", "TODO with I-185 reference\n")
        self.write("sub/skip.txt", "TODO unreferenced but unsupported in tree\n")
        r = run(self.root)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.write("sub/bad.dart", "// FIXME\n")
        r = run(self.root)
        self.assertEqual(r.returncode, 1)
        self.assertIn("bad.dart:1", r.stdout)


if __name__ == "__main__":
    unittest.main()
