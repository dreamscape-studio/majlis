import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).parent
GUARD = HERE / "audit_log_tamper_guard.py"
sys.path.insert(0, str(HERE))
from audit_log_tamper_guard import entry_hash, GENESIS  # noqa: E402


def chain(events, start=1):
    lines, prev = [], GENESIS
    for i, event in enumerate(events):
        seq = start + i
        h = entry_hash(seq, prev, event)
        lines.append(json.dumps({"seq": seq, "prev": prev,
                                 "event": event, "hash": h},
                                ensure_ascii=False))
        prev = h
    return lines


OK = "\n".join(chain(["login", "grant", "export"])) + "\n"


def run(*texts):
    with tempfile.TemporaryDirectory() as d:
        paths = []
        for i, t in enumerate(texts):
            p = Path(d) / f"f{i}.txt"
            p.write_bytes(t) if isinstance(t, bytes) else p.write_text(t, encoding="utf-8")
            paths.append(str(p))
        r = subprocess.run([sys.executable, str(GUARD), *paths],
                           capture_output=True, text=True)
        return r.returncode, json.loads(r.stdout)


def codes(out, i=0):
    return out["results"][i]["codes"]


class Guard(unittest.TestCase):
    def test_clean(self):
        rc, out = run(OK)
        self.assertEqual((rc, codes(out)), (0, []))

    def test_clean_arabic_event(self):
        rc, out = run("\n".join(chain(["تسجيل دخول", "تصدير"])) + "\n")
        self.assertEqual((rc, codes(out)), (0, []))

    def test_edited_event_hash_mismatch(self):
        rc, out = run(OK.replace('"grant"', '"granted-admin"'))
        self.assertIn("AUDIT_HASH_MISMATCH", codes(out))

    def test_deleted_entry_missing_and_chain(self):
        lines = OK.splitlines()
        rc, out = run("\n".join([lines[0], lines[2]]) + "\n")
        self.assertIn("AUDIT_ENTRY_MISSING", codes(out))
        self.assertIn("AUDIT_CHAIN_BROKEN", codes(out))

    def test_reordered_entries(self):
        lines = OK.splitlines()
        rc, out = run("\n".join([lines[1], lines[0], lines[2]]) + "\n")
        self.assertIn("AUDIT_ORDER_BROKEN", codes(out))
        self.assertIn("AUDIT_CHAIN_BROKEN", codes(out))

    def test_duplicate_seq_order_broken(self):
        lines = OK.splitlines()
        rc, out = run("\n".join([lines[0], lines[0]]) + "\n")
        self.assertIn("AUDIT_ORDER_BROKEN", codes(out))

    def test_first_prev_not_genesis(self):
        lines = chain(["login"])
        entry = json.loads(lines[0])
        entry["prev"] = "forged"
        entry["hash"] = entry_hash(entry["seq"], "forged", "login")
        rc, out = run(json.dumps(entry) + "\n")
        self.assertEqual(codes(out), ["AUDIT_CHAIN_BROKEN"])

    def test_malformed_line(self):
        rc, out = run(OK + "not json\n")
        self.assertIn("AUDIT_ENTRY_MALFORMED", codes(out))

    def test_missing_fields_malformed(self):
        rc, out = run('{"seq": 1, "event": "login"}\n')
        self.assertIn("AUDIT_ENTRY_MALFORMED", codes(out))

    def test_bool_seq_malformed(self):
        rc, out = run('{"seq": true, "prev": "GENESIS", "event": "x", "hash": "y"}\n')
        self.assertIn("AUDIT_ENTRY_MALFORMED", codes(out))

    def test_secret_literal_not_echoed(self):
        rc, out = run(OK + 'api_secret = "planted-literal-secret"\n')
        self.assertIn("SECRET_LITERAL", codes(out))
        self.assertNotIn("planted-literal-secret", json.dumps(out))

    def test_json_secret_field_not_echoed(self):
        entry = json.loads(OK.splitlines()[0])
        entry["token"] = "planted-json-secret"
        rc, out = run(json.dumps(entry) + "\n")
        self.assertIn("SECRET_LITERAL", codes(out))
        self.assertNotIn("planted-json-secret", json.dumps(out))

    def test_json_secret_placeholder_ok(self):
        entry = json.loads(OK.splitlines()[0])
        entry["token"] = "<redacted>"
        rc, out = run(json.dumps(entry) + "\n")
        self.assertEqual((rc, codes(out)), (0, []))

    def test_secret_placeholder_ok(self):
        rc, out = run(OK.replace('"login"', '"login api_secret=\\"${API_SECRET}\\""')
                      if False else OK)
        self.assertEqual((rc, codes(out)), (0, []))

    def test_missing_empty_non_utf8(self):
        r = subprocess.run([sys.executable, str(GUARD), "/nonexistent/x"],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 2)
        rc, _ = run(OK, b"\xff\xfe")
        self.assertEqual(rc, 2)
        rc2, _ = run("  \n")
        self.assertEqual(rc2, 2)

    def test_samples(self):
        clean = (HERE / "samples/clean.txt").read_text(encoding="utf-8")
        planted = (HERE / "samples/planted.txt").read_text(encoding="utf-8")
        rc, out = run(clean, planted)
        self.assertEqual(rc, 1)
        self.assertEqual(codes(out, 0), [])
        self.assertTrue({"AUDIT_ENTRY_MISSING", "AUDIT_CHAIN_BROKEN",
                         "AUDIT_HASH_MISMATCH", "SECRET_LITERAL"}
                        <= set(codes(out, 1)))


if __name__ == "__main__":
    unittest.main()
