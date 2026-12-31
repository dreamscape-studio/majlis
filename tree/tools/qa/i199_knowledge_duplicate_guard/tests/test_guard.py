import hashlib
import json
import os
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from guard import check

GUARD = os.path.join(os.path.dirname(__file__), "..", "guard.py")


def codes(violations):
    return [v.split(" ", 1)[0] for v in violations]


class CheckTests(unittest.TestCase):
    def test_clean_distinct_names(self):
        v, inv = check([{"name": "a.md"}, {"name": "b.md", "live": True}])
        self.assertEqual((v, inv), ([], []))

    def test_empty_list_passes(self):
        self.assertEqual(check([]), ([], []))

    def test_exact_duplicate(self):
        v, inv = check([{"name": "Notes.md"}, {"name": "Notes.md"}])
        self.assertEqual(inv, [])
        self.assertEqual(codes(v), ["DUPLICATE_NAME"])

    def test_case_only_duplicate(self):
        v, _ = check([{"name": "Notes.md"}, {"name": "notes.MD"}])
        self.assertEqual(codes(v), ["CASE_ONLY_DUPLICATE"])

    def test_whitespace_only_difference_is_exact_duplicate(self):
        v, _ = check([{"name": " Notes.md "}, {"name": "Notes.md"}])
        self.assertEqual(codes(v), ["DUPLICATE_NAME"])

    def test_nfc_only_difference_is_exact_duplicate(self):
        v, _ = check([{"name": "cafe\u0301.md"}, {"name": "caf\u00e9.md"}])
        self.assertEqual(codes(v), ["DUPLICATE_NAME"])

    def test_casefold_unicode_duplicate(self):
        # German sharp s casefolds to "ss": differs only by case folding.
        v, _ = check([{"name": "STRASSE.md"}, {"name": "straße.md"}])
        self.assertEqual(codes(v), ["CASE_ONLY_DUPLICATE"])

    def test_multiple_live_copies_exact(self):
        v, _ = check([
            {"name": "a.md", "live": True},
            {"name": "a.md", "live": True},
        ])
        self.assertEqual(codes(v), ["DUPLICATE_NAME", "MULTIPLE_LIVE_COPIES"])
        self.assertIn("live_copies=2", v[1])

    def test_multiple_live_copies_case_variant(self):
        v, _ = check([
            {"name": "A.md", "live": True},
            {"name": "a.md", "live": True},
            {"name": "a.MD", "live": True},
        ])
        self.assertIn("MULTIPLE_LIVE_COPIES", codes(v))
        self.assertTrue(any("live_copies=3" in x for x in v))

    def test_one_live_one_archived_still_duplicate_but_not_multiple_live(self):
        v, _ = check([
            {"name": "a.md", "live": True},
            {"name": "a.md", "live": False},
        ])
        self.assertEqual(codes(v), ["DUPLICATE_NAME"])

    def test_no_live_flag_no_live_violation(self):
        v, _ = check([{"name": "a.md"}, {"name": "A.md"}])
        self.assertEqual(codes(v), ["CASE_ONLY_DUPLICATE"])

    def test_over_200_files_never_a_violation(self):
        files = [{"name": f"f{i}.md", "live": True} for i in range(500)]
        self.assertEqual(check(files), ([], []))

    def test_violations_sorted_deterministically(self):
        files = [
            {"name": "z.md"}, {"name": "Z.md"},
            {"name": "a.md"}, {"name": "a.md"},
        ]
        v1, _ = check(files)
        v2, _ = check(list(reversed(files)))
        self.assertEqual(v1, sorted(v1))
        self.assertEqual(codes(v1), codes(v2))

    def test_malformed_entries_are_invalid_not_violations(self):
        bad_inputs = [
            [{"bytes": 1}],                       # missing name
            [{"name": "  "}],                     # empty name
            [{"name": 42}],                       # non-string name
            [{"name": "a\nb.md"}],                # newline in name
            [{"name": "a\tb.md"}],                # control char in name
            [{"name": "a\x7fb.md"}],              # DEL control char
            [{"name": "a.md", "live": "yes"}],    # non-boolean live
            [{"name": "a.md", "bytes": -1}],      # negative bytes
            [{"name": "a.md", "bytes": True}],    # bool bytes
            [{"name": "a.md", "size": 1.5}],      # non-integer size
            [{"name": "a.md", "bytes": 1, "size": 2}],  # disagreeing size
            [{"name": "a.md", "id": ""}],         # empty id
            [{"name": "a.md", "id": ["x"]}],      # malformed id
            ["nope"],                             # entry not an object
        ]
        for bad in bad_inputs:
            v, inv = check(bad)
            self.assertEqual(v, [], bad)
            self.assertTrue(inv, bad)


class CliTests(unittest.TestCase):
    def run_cli(self, payload):
        with tempfile.NamedTemporaryFile(
            "w", suffix=".json", delete=False, encoding="utf-8"
        ) as fh:
            fh.write(payload)
            path = fh.name
        try:
            with open(path, "rb") as fh:
                before = hashlib.sha256(fh.read()).hexdigest()
            r = subprocess.run(
                [sys.executable, GUARD, path], capture_output=True, text=True
            )
            # Read-only: input file must be untouched (never deleted/edited).
            with open(path, "rb") as fh:
                after = hashlib.sha256(fh.read()).hexdigest()
            self.assertEqual(before, after)
            return r.returncode, r.stdout, r.stderr
        finally:
            os.unlink(path)

    def test_cli_pass(self):
        rc, out, _ = self.run_cli(json.dumps(
            {"files": [{"name": "a.md", "live": True}, {"name": "b.md"}]}
        ))
        self.assertEqual(rc, 0)
        self.assertEqual(out.strip(), "PASS files=2")

    def test_cli_empty_passes(self):
        rc, out, _ = self.run_cli('{"files": []}')
        self.assertEqual(rc, 0)
        self.assertEqual(out.strip(), "PASS files=0")

    def test_cli_bare_list_and_entries_key(self):
        rc, out, _ = self.run_cli(json.dumps([{"name": "a.md"}]))
        self.assertEqual((rc, out.strip()), (0, "PASS files=1"))
        rc, out, _ = self.run_cli(json.dumps({"entries": [{"name": "a.md"}]}))
        self.assertEqual((rc, out.strip()), (0, "PASS files=1"))

    def test_cli_fail_exact_case_and_live(self):
        rc, out, _ = self.run_cli(json.dumps({"files": [
            {"name": "Notes.md", "live": True},
            {"name": "Notes.md", "live": True},
            {"name": "Readme.md"},
            {"name": "README.MD"},
        ]}))
        self.assertEqual(rc, 1)
        self.assertIn("DUPLICATE_NAME", out)
        self.assertIn("CASE_ONLY_DUPLICATE", out)
        self.assertIn("MULTIPLE_LIVE_COPIES", out)
        self.assertIn("FAIL files=4 problems=3", out)

    def test_cli_over_200_files_passes(self):
        rc, out, _ = self.run_cli(json.dumps(
            {"files": [{"name": f"f{i}.md"} for i in range(201)]}
        ))
        self.assertEqual(rc, 0)
        self.assertEqual(out.strip(), "PASS files=201")

    def test_cli_invalid_json_exit_2(self):
        rc, out, err = self.run_cli("{nope")
        self.assertEqual(rc, 2)
        self.assertIn("INVALID_INPUT", out)
        self.assertNotIn("Traceback", err)

    def test_cli_wrong_shape_exit_2(self):
        for payload in ('{"nope": 1}', '{"files": {}}', '"text"', "42"):
            rc, out, _ = self.run_cli(payload)
            self.assertEqual(rc, 2, payload)
            self.assertIn("INVALID_INPUT", out)

    def test_cli_malformed_entry_exit_2(self):
        rc, out, err = self.run_cli(json.dumps(
            {"files": [{"name": "a\nb.md"}]}
        ))
        self.assertEqual(rc, 2)
        self.assertIn("INVALID_INPUT", out)
        self.assertNotIn("Traceback", err)

    def test_cli_deeply_nested_json_exit_2_no_traceback(self):
        payload = "[" * 10000 + "]" * 10000
        rc, out, err = self.run_cli(payload)
        self.assertEqual(rc, 2)
        self.assertIn("INVALID_INPUT", out)
        self.assertNotIn("Traceback", err)

    def test_cli_files_and_entries_both_checked(self):
        # Duplicates hiding in "entries" must not be ignored when "files"
        # is also present.
        rc, out, _ = self.run_cli(json.dumps({
            "files": [{"name": "a.md"}],
            "entries": [{"name": "b.md"}, {"name": "b.md"}],
        }))
        self.assertEqual(rc, 1)
        self.assertIn("DUPLICATE_NAME", out)
        self.assertIn("FAIL files=3", out)
        rc, out, _ = self.run_cli(json.dumps({
            "files": [{"name": "a.md"}], "entries": [{"name": "b.md"}],
        }))
        self.assertEqual((rc, out.strip()), (0, "PASS files=2"))
        rc, out, _ = self.run_cli('{"files": [], "entries": {}}')
        self.assertEqual(rc, 2)
        self.assertIn("INVALID_INPUT", out)

    def test_cli_duplicate_json_keys_exit_2(self):
        for payload in (
            '{"files": [{"name": "a.md"}, {"name": "a.md"}], "files": []}',
            '{"files": [], "files": []}',
            '{"files": [{"name": "a.md", "name": "b.md"}]}',
        ):
            rc, out, err = self.run_cli(payload)
            self.assertEqual(rc, 2, payload)
            self.assertIn("INVALID_INPUT", out)
            self.assertIn("duplicate JSON key", out)
            self.assertNotIn("Traceback", err)

    def test_cli_missing_file_exit_2(self):
        r = subprocess.run(
            [sys.executable, GUARD, "/nonexistent/i199-nope.json"],
            capture_output=True, text=True,
        )
        self.assertEqual(r.returncode, 2)
        self.assertIn("INVALID_INPUT", r.stdout)
        self.assertNotIn("Traceback", r.stderr)


if __name__ == "__main__":
    unittest.main()
