import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from guard import MIB, PER_FILE_LIMIT, TOTAL_LIMIT, check  # noqa: E402


def entry(name, size):
    return {"name": name, "bytes": size}


class CheckTests(unittest.TestCase):
    def test_clean_small_inventory_passes(self):
        self.assertEqual(check([entry("a.md", 10), entry("b.md", 20)]), [])

    def test_empty_inventory_passes(self):
        self.assertEqual(check([]), [])

    def test_exact_duplicate_name_fails(self):
        issues = check([entry("a.md", 1), entry("a.md", 2)])
        self.assertTrue(any(i.startswith("DUPLICATE_NAME") for i in issues))

    def test_case_insensitive_duplicate_fails(self):
        issues = check([entry("Status.md", 1), entry("status.MD", 2)])
        self.assertTrue(any(i.startswith("DUPLICATE_NAME") for i in issues))

    def test_whitespace_duplicate_fails(self):
        issues = check([entry(" a.md ", 1), entry("a.md", 2)])
        self.assertTrue(any(i.startswith("DUPLICATE_NAME") for i in issues))

    def test_file_exactly_at_20mib_passes(self):
        self.assertEqual(check([entry("big.bin", PER_FILE_LIMIT)]), [])

    def test_file_one_byte_over_20mib_fails(self):
        issues = check([entry("big.bin", PER_FILE_LIMIT + 1)])
        self.assertTrue(any(i.startswith("FILE_TOO_LARGE") for i in issues))

    def test_total_at_90_percent_fails_approaching(self):
        files = [entry(f"f{i}.bin", 18 * MIB) for i in range(10)]  # 180 MiB
        issues = check(files)
        self.assertTrue(any(i.startswith("APPROACHING_TOTAL_LIMIT") for i in issues))

    def test_total_just_below_90_percent_passes(self):
        files = [entry(f"f{i}.bin", 18 * MIB) for i in range(9)]
        files.append(entry("last.bin", 17 * MIB))  # 179 MiB
        self.assertEqual(check(files), [])

    def test_total_over_200mib_fails_exceeded(self):
        files = [entry(f"f{i}.bin", 20 * MIB) for i in range(11)]  # 220 MiB
        issues = check(files)
        self.assertTrue(any(i.startswith("TOTAL_LIMIT_EXCEEDED") for i in issues))

    def test_more_than_200_files_is_not_a_limit(self):
        files = [entry(f"f{i}.md", 100) for i in range(201)]
        self.assertEqual(check(files), [])

    def test_missing_name_fails_closed(self):
        self.assertTrue(check([{"bytes": 1}]))

    def test_empty_name_fails_closed(self):
        self.assertTrue(check([entry("  ", 1)]))

    def test_negative_size_fails_closed(self):
        self.assertTrue(check([entry("a.md", -1)]))

    def test_bool_size_fails_closed(self):
        self.assertTrue(check([entry("a.md", True)]))

    def test_float_size_fails_closed(self):
        self.assertTrue(check([entry("a.md", 1.5)]))

    def test_string_size_fails_closed(self):
        self.assertTrue(check([entry("a.md", "10")]))

    def test_non_object_entry_fails_closed(self):
        self.assertTrue(check(["a.md"]))

    def test_size_alias_accepted(self):
        self.assertEqual(check([{"name": "a.md", "size": 5}]), [])


class CliTests(unittest.TestCase):
    def run_cli(self, payload_text):
        with tempfile.NamedTemporaryFile(
            "w", suffix=".json", delete=False, encoding="utf-8"
        ) as fh:
            fh.write(payload_text)
            path = fh.name
        return subprocess.run(
            [sys.executable, str(ROOT / "guard.py"), path],
            capture_output=True, text=True,
        )

    def test_cli_clean_exit_0(self):
        r = self.run_cli(json.dumps([entry("a.md", 1)]))
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("PASS", r.stdout)

    def test_cli_duplicate_exit_1(self):
        r = self.run_cli(json.dumps([entry("a.md", 1), entry("a.md", 1)]))
        self.assertEqual(r.returncode, 1)
        self.assertIn("DUPLICATE_NAME", r.stdout)

    def test_cli_invalid_json_exit_2(self):
        r = self.run_cli("{not json")
        self.assertEqual(r.returncode, 2)

    def test_cli_files_object_exit_0(self):
        r = self.run_cli(json.dumps({"files": [entry("a.md", 1)]}))
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)


if __name__ == "__main__":
    unittest.main()
