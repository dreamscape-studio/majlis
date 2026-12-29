#!/usr/bin/env python3
import json
import os
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
GUARD = os.path.join(HERE, "agent_invite_expiry_guard.py")
NOW = "2026-12-28T12:00:00Z"
FUTURE = "2027-01-04T12:00:00Z"
PAST = "2026-12-21T12:00:00Z"


def run(data):
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as fh:
        if isinstance(data, str):
            fh.write(data)
        else:
            json.dump(data, fh)
        path = fh.name
    try:
        proc = subprocess.run([sys.executable, GUARD, path],
                              capture_output=True, text=True)
        return proc.returncode, proc.stdout
    finally:
        os.unlink(path)


def codes(out):
    return [f["code"] for f in json.loads(out)["findings"]]


def invite(**kw):
    base = {"status": "pending", "expires_at": FUTURE, "decision": "accepted"}
    base.update(kw)
    return base


class GuardTests(unittest.TestCase):
    def test_clean_pending_accepted(self):
        rc, out = run({"now": NOW, "invites": [invite()]})
        self.assertEqual(rc, 0); self.assertEqual(codes(out), [])

    def test_expired_by_time_accepted(self):
        rc, out = run({"now": NOW, "invites": [invite(expires_at=PAST)]})
        self.assertEqual(rc, 1); self.assertIn("EXPIRED_INVITE_ACCEPTED", codes(out))

    def test_expired_status_accepted(self):
        rc, out = run({"now": NOW, "invites": [invite(status="expired")]})
        self.assertEqual(rc, 1); self.assertIn("EXPIRED_INVITE_ACCEPTED", codes(out))

    def test_used_status_accepted(self):
        rc, out = run({"now": NOW, "invites": [invite(status="used")]})
        self.assertEqual(rc, 1); self.assertIn("USED_INVITE_ACCEPTED", codes(out))

    def test_used_at_accepted(self):
        rc, out = run({"now": NOW, "invites": [invite(used_at=PAST)]})
        self.assertEqual(rc, 1); self.assertIn("USED_INVITE_ACCEPTED", codes(out))

    def test_revoked_status_accepted(self):
        rc, out = run({"now": NOW, "invites": [invite(status="revoked")]})
        self.assertEqual(rc, 1); self.assertIn("REVOKED_INVITE_ACCEPTED", codes(out))

    def test_revoked_at_accepted(self):
        rc, out = run({"now": NOW, "invites": [invite(revoked_at=PAST)]})
        self.assertEqual(rc, 1); self.assertIn("REVOKED_INVITE_ACCEPTED", codes(out))

    def test_expired_rejected_is_clean(self):
        rc, out = run({"now": NOW, "invites": [
            invite(status="expired", expires_at=PAST, decision="rejected")]})
        self.assertEqual(rc, 0)

    def test_missing_expiry_fails_closed(self):
        inv = invite(); del inv["expires_at"]
        rc, out = run({"now": NOW, "invites": [inv]})
        self.assertEqual(rc, 1); self.assertIn("MISSING_EXPIRY", codes(out))

    def test_unknown_status(self):
        rc, out = run({"now": NOW, "invites": [invite(status="open")]})
        self.assertEqual(rc, 1); self.assertIn("UNKNOWN_INVITE_STATUS", codes(out))

    def test_secret_field_not_printed(self):
        rc, out = run({"now": NOW, "invites": [invite(token="literal-value-123")]})
        self.assertEqual(rc, 1); self.assertIn("SECRET_LITERAL", codes(out))
        self.assertNotIn("literal-value-123", out)

    def test_secret_in_note_not_printed(self):
        rc, out = run({"now": NOW, "invites": [
            invite(note="Bearer abcdefgh12345678")]})
        self.assertEqual(rc, 1); self.assertIn("SECRET_LITERAL", codes(out))
        self.assertNotIn("abcdefgh12345678", out)

    def test_placeholder_allowed(self):
        rc, out = run({"now": NOW, "invites": [invite(token="${INVITE_TOKEN}")]})
        self.assertEqual(rc, 0)

    def test_malformed_invite(self):
        rc, out = run({"now": NOW, "invites": ["nope"]})
        self.assertEqual(rc, 1); self.assertIn("INVITE_MALFORMED", codes(out))

    def test_missing_file_exit_2(self):
        proc = subprocess.run([sys.executable, GUARD, "/nonexistent/x.json"],
                              capture_output=True, text=True)
        self.assertEqual(proc.returncode, 2)

    def test_bad_json_exit_2(self):
        rc, _ = run("{not json")
        self.assertEqual(rc, 2)


if __name__ == "__main__":
    unittest.main()
