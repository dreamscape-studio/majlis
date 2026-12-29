import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).parent
TOOL = HERE / "knowledge_dup_hash.py"
A, B = "a" * 64, "b" * 64


def run(payload):
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as fh:
        fh.write(payload if isinstance(payload, str) else json.dumps(payload))
        path = fh.name
    proc = subprocess.run([sys.executable, str(TOOL), path],
                          capture_output=True, text=True)
    return proc.returncode, json.loads(proc.stdout)


class TestDupHash(unittest.TestCase):
    def test_clean(self):
        code, out = run([{"name": "x.md", "bytes": 3, "sha256": A},
                         {"name": "y.md", "bytes": 4, "sha256": B}])
        self.assertEqual((code, out["status"], out["findings"]), (0, "PASS", []))

    def test_duplicate_hash(self):
        code, out = run([{"name": "x.md", "bytes": 3, "sha256": A},
                         {"name": "copy.md", "bytes": 3, "sha256": A.upper()}])
        self.assertEqual(code, 1)
        self.assertEqual(out["findings"][0]["code"], "DUPLICATE_HASH")
        self.assertEqual(out["findings"][0]["count"], 2)

    def test_same_name_different_size_casefold(self):
        code, out = run([{"name": "Notes.md", "bytes": 3, "sha256": A},
                         {"name": "notes.md", "bytes": 9, "sha256": B}])
        self.assertEqual(code, 1)
        f = out["findings"][0]
        self.assertEqual((f["code"], f["sizes"]), ("SAME_NAME_DIFFERENT_SIZE", [3, 9]))

    def test_same_name_same_size_no_finding(self):
        code, out = run([{"name": "x.md", "bytes": 3, "sha256": A},
                         {"name": "x.md", "bytes": 3, "sha256": B}])
        self.assertEqual((code, out["findings"]), (0, []))

    def test_pachat_shape_unhashed_counted(self):
        code, out = run({"knowledge": {"items": [
            {"name": "x.md", "bytes": 3}, {"name": "y.md", "bytes": 4}]}})
        self.assertEqual((code, out["unhashed"]), (0, 2))

    def test_items_wrapper_and_size_key(self):
        code, out = run({"items": [{"name": "x.md", "size": 3, "hash": A}]})
        self.assertEqual((code, out["hashed"]), (0, 1))

    def test_both_findings_sorted(self):
        code, out = run([{"name": "x.md", "bytes": 3, "sha256": A},
                         {"name": "x.md", "bytes": 9, "sha256": A}])
        self.assertEqual([f["code"] for f in out["findings"]],
                         ["DUPLICATE_HASH", "SAME_NAME_DIFFERENT_SIZE"])

    def test_malformed_cases_fail_closed(self):
        bad = ["{not json", "[]", "{}", '[{"bytes":3}]',
               '[{"name":"x.md"}]', '[{"name":"x.md","bytes":-1}]',
               '[{"name":"x.md","bytes":true}]',
               '[{"name":"x.md","bytes":"3"}]',
               '[{"name":" ","bytes":3}]',
               '[{"name":"x.md","bytes":3,"sha256":"short"}]',
               '[{"name":"x.md","bytes":3,"sha256":123}]', "[42]"]
        for payload in bad:
            with self.subTest(payload=payload):
                code, out = run(payload)
                self.assertEqual((code, out["status"]), (2, "ERROR"))

    def test_missing_file(self):
        proc = subprocess.run([sys.executable, str(TOOL), "/nonexistent.json"],
                              capture_output=True, text=True)
        self.assertEqual(proc.returncode, 2)

    def test_samples(self):
        for name, want in (("clean.json", 0), ("planted.json", 1)):
            proc = subprocess.run(
                [sys.executable, str(TOOL), str(HERE / "samples" / name)],
                capture_output=True, text=True)
            self.assertEqual(proc.returncode, want, name)


if __name__ == "__main__":
    unittest.main()
