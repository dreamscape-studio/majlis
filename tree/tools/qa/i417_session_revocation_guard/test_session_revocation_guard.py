import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).parent
GUARD = HERE / "session_revocation_guard.py"
OK = ("Session revocation.\nrevocation-service-unavailable: "
      "reject-fail-closed\n")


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
        rc, out = run(OK + "A revoked session is rejected.\n")
        self.assertEqual((rc, codes(out)), (0, []))

    def test_no_topic_clean(self):
        rc, out = run("Relay setup only.\n")
        self.assertEqual((rc, codes(out)), (0, []))

    def test_revoked_accepted(self):
        rc, out = run(OK + "A revoked session is accepted.\n")
        self.assertIn("REVOKED_OR_EXPIRED_SESSION_ACCEPTED", codes(out))

    def test_expired_allowed(self):
        rc, out = run(OK + "Allow expired session tokens.\n")
        self.assertIn("REVOKED_OR_EXPIRED_SESSION_ACCEPTED", codes(out))

    def test_arabic_revoked_accepted(self):
        rc, out = run("إلغاء الجلسة: جلسة ملغاة مقبولة.\n"
                      "تعذر الوصول لخدمة الإلغاء: رفض مغلق.\n")
        self.assertIn("REVOKED_OR_EXPIRED_SESSION_ACCEPTED", codes(out))

    def test_unscoped_device_revocation(self):
        rc, out = run(OK + "Revoking one device revokes all devices.\n")
        self.assertIn("DEVICE_REVOCATION_NOT_SCOPED", codes(out))

    def test_scoped_device_revocation_ok(self):
        rc, out = run(OK + "Revoking one device affects only that device.\n")
        self.assertEqual((rc, codes(out)), (0, []))

    def test_token_literal_not_echoed(self):
        rc, out = run(OK + 'session_token = "planted-literal-token"\n')
        self.assertIn("SESSION_TOKEN_LITERAL", codes(out))
        self.assertNotIn("planted-literal-token", json.dumps(out))

    def test_token_placeholder_ok(self):
        rc, out = run(OK + 'session_token = "${SESSION_TOKEN}"\n')
        self.assertEqual((rc, codes(out)), (0, []))

    def test_missing_unavailable_behavior(self):
        rc, out = run("Session revocation on logout.\n")
        self.assertIn("MISSING_REVOCATION_UNAVAILABLE_BEHAVIOR", codes(out))

    def test_empty_unavailable_marker(self):
        rc, out = run("Session revocation.\nrevocation-service-unavailable:\n")
        self.assertIn("MISSING_REVOCATION_UNAVAILABLE_BEHAVIOR", codes(out))

    def test_fail_open_rejected(self):
        rc, out = run("Session revocation. If the revocation service "
                      "unavailable, allow the session.\n")
        self.assertIn("REVOCATION_UNAVAILABLE_FAIL_OPEN", codes(out))

    def test_missing_empty_non_utf8(self):
        r = subprocess.run([sys.executable, str(GUARD), "/nonexistent/x"],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 2)
        rc, _ = run("Session revocation.\n", b"\xff\xfe")
        self.assertEqual(rc, 2)
        rc2, _ = run("  \n")
        self.assertEqual(rc2, 2)

    def test_samples(self):
        clean = (HERE / "samples/clean.txt").read_text(encoding="utf-8")
        planted = (HERE / "samples/planted.txt").read_text(encoding="utf-8")
        rc, out = run(clean, planted)
        self.assertEqual(rc, 1)
        self.assertEqual(codes(out, 0), [])
        self.assertEqual(set(codes(out, 1)), {
            "REVOKED_OR_EXPIRED_SESSION_ACCEPTED",
            "DEVICE_REVOCATION_NOT_SCOPED",
            "SESSION_TOKEN_LITERAL",
            "REVOCATION_UNAVAILABLE_FAIL_OPEN"})


if __name__ == "__main__":
    unittest.main()
