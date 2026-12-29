import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from licence_register_guard import (
    check,
    parse_package_json,
    parse_pubspec,
    parse_register,
    parse_requirements,
)

HERE = Path(__file__).parent
GUARD = HERE / "licence_register_guard.py"

REGISTER = """# Third-party licences
| Name | Licence |
| --- | --- |
| http | BSD-3-Clause |
| Foo_Bar | MIT |
- left-pad — MIT
"""

PUBSPEC = """name: majlis
dependencies:
  flutter:
    sdk: flutter
  http: ^1.2.0
  foo-bar: ^0.1.0
dev_dependencies:
  flutter_test:
    sdk: flutter
"""


class ParseTests(unittest.TestCase):
    def test_register_table_and_bullets(self):
        self.assertEqual(
            parse_register(REGISTER),
            [("http", "BSD-3-Clause"), ("Foo_Bar", "MIT"), ("left-pad", "MIT")],
        )

    def test_pubspec_excludes_sdk(self):
        self.assertEqual(parse_pubspec(PUBSPEC), {"http", "foo-bar"})

    def test_package_json(self):
        text = json.dumps({"dependencies": {"a": "1"}, "devDependencies": {"b": "2"}})
        self.assertEqual(parse_package_json(text), {"a", "b"})

    def test_requirements_strips_extras_and_markers(self):
        text = "requests[security]>=2 ; python_version>'3'\n# note\n-r other.txt\nflask==3\n"
        self.assertEqual(parse_requirements(text), {"requests", "flask"})


class CheckTests(unittest.TestCase):
    def codes(self, register, declared):
        return [f["code"] for f in check(register, declared)]

    def test_clean_with_normalization(self):
        self.assertEqual(check(REGISTER, {"http", "foo-bar", "left_pad"}), [])

    def test_unregistered_dependency(self):
        self.assertIn("UNREGISTERED_DEPENDENCY",
                      self.codes(REGISTER, {"http", "foo-bar", "left-pad", "new-dep"}))

    def test_stale_register_entry(self):
        self.assertIn("STALE_REGISTER_ENTRY", self.codes(REGISTER, {"http"}))

    def test_missing_licence(self):
        reg = "| http | TBD |\n"
        self.assertEqual(self.codes(reg, {"http"}), ["MISSING_LICENCE"])

    def test_unknown_licence(self):
        reg = "| http | Do-Whatever-You-Want |\n"
        self.assertEqual(self.codes(reg, {"http"}), ["UNKNOWN_LICENCE"])

    def test_compound_spdx_accepted(self):
        reg = "| http | (MIT OR Apache-2.0) |\n"
        self.assertEqual(check(reg, {"http"}), [])

    def test_duplicate_entry(self):
        reg = "| http | MIT |\n| HTTP | MIT |\n"
        self.assertEqual(self.codes(reg, {"http"}), ["DUPLICATE_REGISTER_ENTRY"])


class CliTests(unittest.TestCase):
    def run_guard(self, files):
        with tempfile.TemporaryDirectory() as tmp:
            paths = []
            for name, text in files.items():
                p = Path(tmp) / name
                p.write_text(text, encoding="utf-8")
                paths.append(str(p))
            r = subprocess.run([sys.executable, str(GUARD), *paths],
                               capture_output=True, text=True)
            return r.returncode, json.loads(r.stdout)

    def test_cli_clean_exit_0(self):
        code, out = self.run_guard({
            "THIRD-PARTY-LICENCES.md": REGISTER,
            "pubspec.yaml": PUBSPEC,
            "package.json": json.dumps({"dependencies": {"left-pad": "1"}}),
        })
        self.assertEqual(code, 0)
        self.assertTrue(out["ok"])

    def test_cli_planted_exit_1(self):
        code, out = self.run_guard({
            "THIRD-PARTY-LICENCES.md": "| http | MIT |\n| ghost | MIT |\n",
            "pubspec.yaml": PUBSPEC,
        })
        self.assertEqual(code, 1)
        codes = {f["code"] for f in out["findings"]}
        self.assertEqual(codes, {"UNREGISTERED_DEPENDENCY", "STALE_REGISTER_ENTRY"})

    def test_cli_missing_register_exit_2(self):
        with tempfile.TemporaryDirectory() as tmp:
            dep = Path(tmp) / "requirements.txt"
            dep.write_text("flask\n", encoding="utf-8")
            r = subprocess.run(
                [sys.executable, str(GUARD), str(Path(tmp) / "nope.md"), str(dep)],
                capture_output=True, text=True)
            self.assertEqual(r.returncode, 2)

    def test_cli_no_declared_exit_2(self):
        code, _ = self.run_guard({
            "THIRD-PARTY-LICENCES.md": REGISTER,
            "requirements.txt": "# nothing\n",
        })
        self.assertEqual(code, 2)

    def test_cli_examples_clean_and_planted(self):
        clean = subprocess.run(
            [sys.executable, str(GUARD),
             str(HERE / "examples/clean/THIRD-PARTY-LICENCES.md"),
             str(HERE / "examples/clean/pubspec.yaml"),
             str(HERE / "examples/clean/package.json")],
            capture_output=True, text=True)
        self.assertEqual(clean.returncode, 0, clean.stdout)
        planted = subprocess.run(
            [sys.executable, str(GUARD),
             str(HERE / "examples/planted/THIRD-PARTY-LICENCES.md"),
             str(HERE / "examples/planted/pubspec.yaml")],
            capture_output=True, text=True)
        self.assertEqual(planted.returncode, 1, planted.stdout)
        codes = {f["code"] for f in json.loads(planted.stdout)["findings"]}
        self.assertTrue({"UNREGISTERED_DEPENDENCY", "STALE_REGISTER_ENTRY",
                         "MISSING_LICENCE", "UNKNOWN_LICENCE"} <= codes)


if __name__ == "__main__":
    unittest.main()
