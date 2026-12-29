#!/usr/bin/env python3
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
from knowledge_guard import MAX_FILE_BYTES, MAX_TOTAL_BYTES, check, parse_inventory, BadInput

REQ = [{"name": n, "size": 10} for n in
       ("STUDIO.md", "TASK-LIST.md", "IMPLEMENTATION-LANES.md")]


def codes(entries):
    return [v["code"] for v in check(parse_inventory(entries))["violations"]]


class GuardTests(unittest.TestCase):
    def test_clean_passes(self):
        r = check(parse_inventory(REQ + [{"name": "extra.md", "size": 5}]))
        self.assertEqual(r["verdict"], "PASS")
        self.assertEqual(r["total_bytes"], 35)

    def test_files_wrapper_and_size_bytes(self):
        data = {"files": [{"name": n, "size_bytes": 1} for n in
                          ("STUDIO.md", "TASK-LIST.md", "IMPLEMENTATION-LANES.md")]}
        self.assertEqual(check(parse_inventory(data))["verdict"], "PASS")

    def test_duplicate_name_fails(self):
        self.assertIn("DUPLICATE_NAME", codes(REQ + [{"name": "STUDIO.md", "size": 1}]))

    def test_file_at_limit_passes_over_fails(self):
        at = [dict(e) for e in REQ]; at[0]["size"] = MAX_FILE_BYTES
        self.assertNotIn("FILE_TOO_LARGE", codes(at))
        over = [dict(e) for e in REQ]; over[0]["size"] = MAX_FILE_BYTES + 1
        self.assertIn("FILE_TOO_LARGE", codes(over))

    def test_total_at_limit_passes_over_fails(self):
        # 10 files at the per-file limit = exactly the total limit.
        entries = REQ[:]
        entries[0]["size"] = MAX_FILE_BYTES
        entries += [{"name": f"f{i}.md", "size": MAX_FILE_BYTES} for i in range(9)]
        entries[1]["size"] = entries[2]["size"] = 0
        self.assertEqual(sum(e["size"] for e in entries), MAX_TOTAL_BYTES)
        self.assertNotIn("TOTAL_TOO_LARGE", codes(entries))
        entries.append({"name": "one-more.md", "size": 1})
        self.assertIn("TOTAL_TOO_LARGE", codes(entries))

    def test_missing_required_fails(self):
        self.assertIn("MISSING_REQUIRED", codes(REQ[:2]))

    def test_file_count_is_not_a_limit(self):
        entries = REQ + [{"name": f"n{i}.md", "size": 1} for i in range(500)]
        self.assertEqual(check(parse_inventory(entries))["verdict"], "PASS")

    def test_bad_inputs_fail_closed(self):
        for bad in ([], {}, [{"name": "x.md"}], [{"name": "x.md", "size": -1}],
                    [{"name": "x.md", "size": True}], [{"name": "", "size": 1}],
                    [{"name": "x.md", "size": 1.5}], ["x.md"]):
            with self.assertRaises(BadInput):
                parse_inventory(bad)

    def test_cli_exit_codes(self):
        def run(payload):
            with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as f:
                f.write(payload); path = f.name
            p = subprocess.run([sys.executable, str(HERE / "knowledge_guard.py"), path],
                               capture_output=True, text=True)
            return p.returncode, json.loads(p.stdout)
        code, out = run(json.dumps(REQ)); self.assertEqual((code, out["verdict"]), (0, "PASS"))
        code, out = run(json.dumps(REQ + REQ[:1])); self.assertEqual((code, out["verdict"]), (1, "FAIL"))
        code, out = run("not json"); self.assertEqual((code, out["verdict"]), (2, "ERROR"))


if __name__ == "__main__":
    unittest.main(verbosity=2)
