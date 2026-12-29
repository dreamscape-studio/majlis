import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).parent
GUARD = HERE / "invite_link_expiry_guard.py"
OK = ("Invite link for Majlis.\ninvite-link-expiry: 72h\n"
      "invite-max-uses: 1\n")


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
        rc, out = run(OK + "An expired invite link is rejected.\n")
        self.assertEqual((rc, codes(out)), (0, []))

    def test_no_topic_clean(self):
        rc, out = run("Relay setup only.\n")
        self.assertEqual((rc, codes(out)), (0, []))

    def test_expired_accepted(self):
        rc, out = run(OK + "An expired invite link is accepted.\n")
        self.assertIn("EXPIRED_OR_USED_INVITE_ACCEPTED", codes(out))

    def test_used_allowed(self):
        rc, out = run(OK + "Allow used invite links.\n")
        self.assertIn("EXPIRED_OR_USED_INVITE_ACCEPTED", codes(out))

    def test_arabic_expired_accepted(self):
        rc, out = run("رابط دعوة منتهي مقبول.\n"
                      "مدة صلاحية رابط الدعوة: 72 ساعة، حد استخدام واحد.\n")
        self.assertIn("EXPIRED_OR_USED_INVITE_ACCEPTED", codes(out))

    def test_reuse_allowed(self):
        rc, out = run(OK + "The invite link is reusable.\n")
        self.assertIn("INVITE_REUSE_ALLOWED", codes(out))

    def test_missing_expiry(self):
        rc, out = run("Invite link.\ninvite-max-uses: 1\n")
        self.assertIn("MISSING_INVITE_EXPIRY", codes(out))

    def test_empty_expiry_marker(self):
        rc, out = run("Invite link.\ninvite-link-expiry:\ninvite-max-uses: 1\n")
        self.assertIn("MISSING_INVITE_EXPIRY", codes(out))

    def test_missing_single_use(self):
        rc, out = run("Invite link.\ninvite-link-expiry: 72h\n")
        self.assertIn("MISSING_INVITE_SINGLE_USE", codes(out))

    def test_max_uses_above_one_not_single(self):
        rc, out = run("Invite link.\ninvite-link-expiry: 72h\n"
                      "invite-max-uses: 5\n")
        self.assertIn("MISSING_INVITE_SINGLE_USE", codes(out))

    def test_secret_literal_not_echoed(self):
        rc, out = run(OK + 'invite_secret = "planted-literal-secret"\n')
        self.assertIn("INVITE_SECRET_LITERAL", codes(out))
        self.assertNotIn("planted-literal-secret", json.dumps(out))

    def test_secret_placeholder_ok(self):
        rc, out = run(OK + 'invite_secret = "${INVITE_SECRET}"\n')
        self.assertEqual((rc, codes(out)), (0, []))

    def test_missing_empty_non_utf8(self):
        r = subprocess.run([sys.executable, str(GUARD), "/nonexistent/x"],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 2)
        rc, _ = run("Invite link.\n", b"\xff\xfe")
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
            "EXPIRED_OR_USED_INVITE_ACCEPTED",
            "INVITE_REUSE_ALLOWED",
            "INVITE_SECRET_LITERAL"})


if __name__ == "__main__":
    unittest.main()
