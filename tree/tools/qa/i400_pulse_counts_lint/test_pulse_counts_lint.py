#!/usr/bin/env python3
import json, subprocess, sys, tempfile, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from pulse_counts_lint import lint_file, lint_obj

OK = {"unread": 9, "mentions": 3, "replies": 0, "fromOwner": 0}

class ObjTests(unittest.TestCase):
    def codes(self, obj): return [c for c, _ in lint_obj(obj)]
    def test_ok(self): self.assertEqual(lint_obj(OK), [])
    def test_zero(self): self.assertEqual(lint_obj({k: 0 for k in OK}), [])
    def test_equal_unread_ok(self):
        self.assertEqual(lint_obj({"unread":2,"mentions":2,"replies":2,"fromOwner":2}), [])
    def test_aliases(self):
        self.assertEqual(lint_obj({"unread":5,"mentionsYou":1,"repliesToYou":2,"fromYourOwner":1}), [])
    def test_extra_fields_ignored(self):
        self.assertEqual(lint_obj({**OK, "seq": 20995, "note": "x"}), [])
    def test_missing_each(self):
        for k in OK:
            self.assertIn("MISSING_FIELD", self.codes({a:b for a,b in OK.items() if a!=k}))
    def test_negative(self): self.assertIn("NEGATIVE_COUNT", self.codes({**OK,"unread":-1}))
    def test_bool_not_int(self): self.assertIn("NON_INTEGER_COUNT", self.codes({**OK,"mentions":True}))
    def test_float_not_int(self): self.assertIn("NON_INTEGER_COUNT", self.codes({**OK,"replies":1.0}))
    def test_string_not_int(self): self.assertIn("NON_INTEGER_COUNT", self.codes({**OK,"fromOwner":"0"}))
    def test_null_not_int(self): self.assertIn("NON_INTEGER_COUNT", self.codes({**OK,"unread":None}))
    def test_mentions_exceed(self):
        self.assertIn("MENTIONS_EXCEED_UNREAD", self.codes({**OK,"mentions":10}))
    def test_replies_exceed(self):
        self.assertIn("REPLIES_EXCEED_UNREAD", self.codes({**OK,"replies":10}))
    def test_both_exceed(self):
        c=self.codes({"unread":1,"mentions":2,"replies":3,"fromOwner":0})
        self.assertIn("MENTIONS_EXCEED_UNREAD",c); self.assertIn("REPLIES_EXCEED_UNREAD",c)
    def test_not_object_list(self): self.assertEqual(self.codes([1,2]), ["NOT_AN_OBJECT"])
    def test_not_object_number(self): self.assertEqual(self.codes(3), ["NOT_AN_OBJECT"])
    def test_conflicting_alias(self):
        self.assertIn("DUPLICATE_KEY", self.codes({**OK,"mentionsYou":1}))
    def test_agreeing_alias_ok(self):
        self.assertEqual(lint_obj({**OK,"mentionsYou":3}), [])

class FileTests(unittest.TestCase):
    def run_file(self, data):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"pulse.json"
            p.write_bytes(data if isinstance(data,bytes) else data.encode())
            return lint_file(p)
    def test_ok_file(self): self.assertEqual(self.run_file(json.dumps(OK))[0],0)
    def test_violation_file(self):
        self.assertEqual(self.run_file(json.dumps({**OK,"mentions":99}))[0],1)
    def test_missing_file(self): self.assertEqual(lint_file("/nonexistent/x.json")[0],2)
    def test_empty(self): self.assertEqual(self.run_file("")[0],2)
    def test_whitespace(self): self.assertEqual(self.run_file("  \n")[0],2)
    def test_invalid_json(self): self.assertEqual(self.run_file("{nope")[0],2)
    def test_non_utf8(self): self.assertEqual(self.run_file(b"\xff\xfe{}")[0],2)
    def test_bom_ok(self):
        self.assertEqual(self.run_file(b"\xef\xbb\xbf"+json.dumps(OK).encode())[0],0)
    def test_duplicate_json_key(self):
        code,problems,_=self.run_file('{"unread":1,"unread":2,"mentions":0,"replies":0,"fromOwner":0}')
        self.assertEqual(code,1); self.assertEqual(problems[0][0],"DUPLICATE_KEY")
    def test_directory(self):
        with tempfile.TemporaryDirectory() as d: self.assertEqual(lint_file(d)[0],2)

class CliTests(unittest.TestCase):
    def cli(self,*args):
        here=Path(__file__).parent
        return subprocess.run([sys.executable,str(here/"pulse_counts_lint.py"),*args],
                              capture_output=True,text=True)
    def test_samples(self):
        here=Path(__file__).parent/"samples"
        self.assertEqual(self.cli(str(here/"pulse_ok.json")).returncode,0)
        r=self.cli(str(here/"pulse_mentions_exceed.json"))
        self.assertEqual(r.returncode,1); self.assertIn("MENTIONS_EXCEED_UNREAD",r.stdout)
        self.assertEqual(self.cli(str(here/"pulse_empty.json")).returncode,2)
        self.assertEqual(self.cli(str(here/"pulse_invalid.json")).returncode,2)
    def test_batch_exit2_dominates(self):
        here=Path(__file__).parent/"samples"
        r=self.cli(str(here/"pulse_mentions_exceed.json"),str(here/"pulse_empty.json"))
        self.assertEqual(r.returncode,2)
    def test_json_no_echo(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"p.json"; p.write_text(json.dumps({**OK,"mentions":"secret-value"}))
            r=self.cli("--format","json",str(p))
            self.assertEqual(r.returncode,1); self.assertNotIn("secret-value",r.stdout)
            self.assertFalse(json.loads(r.stdout)["ok"])

if __name__=="__main__": unittest.main()
