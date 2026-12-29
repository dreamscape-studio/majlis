#!/usr/bin/env python3
import json, os, subprocess, sys, tempfile, unittest
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from arb_placeholder_parity_guard import check, placeholders_in

REF = ("en", {"@@locale": "en",
              "greeting": "Hello {name}, {count, plural, other{{count} msgs}}",
              "@greeting": {"placeholders": {"name": {"type": "String"},
                                             "count": {"type": "int"}}},
              "bye": "Bye {name}"})
AR_OK = ("ar", {"greeting": "مرحبًا {name} {count, plural, other{{count}}}",
                "@greeting": {"placeholders": {"name": {"type": "String"},
                                               "count": {"type": "int"}}},
                "bye": "وداعًا {name}"})


def codes(files, **kw):
    findings, errors = check(files, **kw)
    assert not errors, errors
    return [f["code"] for f in findings]


class Parity(unittest.TestCase):
    def test_clean_pair(self):
        self.assertEqual(codes([REF, AR_OK]), [])

    def test_missing_key(self):
        bad = ("ar", {"greeting": AR_OK[1]["greeting"]})
        self.assertIn("MISSING_KEY", codes([REF, bad]))

    def test_extra_key(self):
        bad = ("ar", dict(AR_OK[1], extra="x"))
        self.assertIn("EXTRA_KEY", codes([REF, bad]))

    def test_placeholder_renamed(self):
        bad = ("ar", dict(AR_OK[1], bye="وداعًا {username}"))
        self.assertIn("PLACEHOLDER_MISMATCH", codes([REF, bad]))

    def test_placeholder_dropped(self):
        bad = ("ar", dict(AR_OK[1], greeting="مرحبًا {name}"))
        self.assertIn("PLACEHOLDER_MISMATCH", codes([REF, bad]))

    def test_placeholder_added(self):
        bad = ("ar", dict(AR_OK[1], bye="وداعًا {name} {city}"))
        self.assertIn("PLACEHOLDER_MISMATCH", codes([REF, bad]))

    def test_plural_nested_count_not_double(self):
        names, _ = placeholders_in("{count, plural, other{{count} items}}")
        self.assertEqual(names, {"count"})

    def test_quoted_brace_ignored(self):
        names, _ = placeholders_in("Use '{name}' literally, {real}")
        self.assertEqual(names, {"real"})

    def test_empty_value(self):
        bad = ("ar", dict(AR_OK[1], bye="  "))
        self.assertIn("EMPTY_OR_NONSTRING_VALUE", codes([REF, bad]))

    def test_nonstring_value(self):
        bad = ("ar", dict(AR_OK[1], bye=3))
        self.assertIn("EMPTY_OR_NONSTRING_VALUE", codes([REF, bad]))

    def test_orphan_metadata(self):
        bad = ("ar", dict(AR_OK[1], **{"@ghost": {}}))
        self.assertIn("ORPHAN_METADATA", codes([REF, bad]))

    def test_declared_not_used(self):
        bad = ("ar", dict(AR_OK[1], **{"@greeting": {"placeholders":
                 {"name": {"type": "String"}, "count": {"type": "int"},
                  "city": {"type": "String"}}}}))
        self.assertIn("DECLARED_PLACEHOLDER_MISMATCH", codes([REF, bad]))

    def test_type_mismatch(self):
        bad = ("ar", dict(AR_OK[1], **{"@greeting": {"placeholders":
                 {"name": {"type": "String"}, "count": {"type": "String"}}}}))
        self.assertIn("PLACEHOLDER_TYPE_MISMATCH", codes([REF, bad]))

    def test_printf_mismatch(self):
        ref = ("en", {"k": "%s has %d"})
        bad = ("ar", {"k": "%s فقط"})
        self.assertIn("PRINTF_MISMATCH", codes([ref, bad]))

    def test_printf_clean(self):
        ref = ("en", {"k": "%s has %d"})
        ok = ("ar", {"k": "%d لدى %s"})
        self.assertEqual(codes([ref, ok]), [])

    def test_expect_count_14(self):
        self.assertIn("FILE_COUNT_MISMATCH",
                      codes([REF, AR_OK], expect_count=14))

    def test_expect_count_match(self):
        self.assertEqual(codes([REF, AR_OK], expect_count=2), [])

    def test_empty_reference(self):
        self.assertIn("EMPTY_REFERENCE", codes([("en", {"@@locale": "en"})]))

    def test_reference_outside_list(self):
        self.assertEqual(codes([AR_OK], reference=REF), [])

    def test_cli_clean_planted_absent(self):
        here = os.path.dirname(os.path.abspath(__file__))
        script = os.path.join(here, "arb_placeholder_parity_guard.py")
        clean = [os.path.join(here, "examples/clean", f)
                 for f in ("app_en.arb.json", "app_ar.arb.json", "app_fr.arb.json")]
        planted = [os.path.join(here, "examples/planted", f)
                   for f in ("app_en.arb.json", "app_ar.arb.json")]
        r = subprocess.run([sys.executable, script, *clean],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        r = subprocess.run([sys.executable, script, *planted],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 1, r.stdout)
        found = {f["code"] for f in json.loads(r.stdout)["findings"]}
        self.assertTrue({"MISSING_KEY", "EXTRA_KEY", "PLACEHOLDER_MISMATCH",
                         "ORPHAN_METADATA", "PLACEHOLDER_TYPE_MISMATCH",
                         "DECLARED_PLACEHOLDER_MISMATCH"} <= found, found)
        r = subprocess.run([sys.executable, script, "/nonexistent/x.arb"],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 2, r.stdout)

    def test_cli_duplicate_key_and_nan_exit2(self):
        here = os.path.dirname(os.path.abspath(__file__))
        script = os.path.join(here, "arb_placeholder_parity_guard.py")
        with tempfile.TemporaryDirectory() as td:
            for name, body in (("dup.arb", '{"k":"a","k":"b"}'),
                               ("nan.arb", '{"k": NaN}'),
                               ("arr.arb", '["k"]')):
                p = os.path.join(td, name)
                with open(p, "w") as fh:
                    fh.write(body)
                r = subprocess.run([sys.executable, script, p],
                                   capture_output=True, text=True)
                self.assertEqual(r.returncode, 2, (name, r.stdout))


if __name__ == "__main__":
    unittest.main()
