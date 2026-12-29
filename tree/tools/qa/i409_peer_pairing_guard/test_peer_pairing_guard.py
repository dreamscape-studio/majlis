import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).parent
GUARD = HERE / "peer_pairing_guard.py"


def run(*texts):
    with tempfile.TemporaryDirectory() as d:
        paths = []
        for i, t in enumerate(texts):
            p = Path(d) / f"f{i}.txt"
            if isinstance(t, bytes):
                p.write_bytes(t)
            else:
                p.write_text(t, encoding="utf-8")
            paths.append(str(p))
        r = subprocess.run([sys.executable, str(GUARD), *paths],
                           capture_output=True, text=True)
        return r.returncode, json.loads(r.stdout)


def codes(out, i=0):
    return out["results"][i]["codes"]


class Guard(unittest.TestCase):
    def test_clean_signed_identity(self):
        rc, out = run("Peer pairing.\nsigned-identity-evidence: cert-qa\n"
                      "NOT TESTED: real device.\n")
        self.assertEqual((rc, codes(out)), (0, []))

    def test_no_pairing_mention_clean(self):
        rc, out = run("Relay setup only.\n")
        self.assertEqual((rc, codes(out)), (0, []))

    def test_unsigned_pairing_rejected(self):
        rc, out = run("Peer pairing enabled.\nNOT TESTED: identity.\n")
        self.assertEqual(rc, 1)
        self.assertIn("PAIRING_WITHOUT_SIGNED_IDENTITY", codes(out))
        self.assertNotIn("MISSING_NOT_TESTED_FOR_UNSIGNED_PAIRING",
                         codes(out))

    def test_unsigned_without_not_tested(self):
        rc, out = run("Peer pairing enabled.\n")
        self.assertIn("MISSING_NOT_TESTED_FOR_UNSIGNED_PAIRING", codes(out))

    def test_secure_claim_before_decision(self):
        rc, out = run("Secure peer pairing.\n"
                      "signed-identity-evidence: cert-qa\n")
        self.assertEqual(rc, 1)
        self.assertIn("PAIRING_SECURE_CLAIM_BEFORE_SIGNATURE_DECISION",
                      codes(out))

    def test_secure_claim_with_decision_evidence(self):
        rc, out = run("Secure peer pairing.\n"
                      "signed-identity-evidence: cert-qa\n"
                      "signature-decision-evidence: owner-decision-ref\n")
        self.assertEqual((rc, codes(out)), (0, []))

    def test_arabic_unsigned(self):
        rc, out = run("إقران الأقران مفعّل.\n")
        self.assertEqual(rc, 1)
        self.assertIn("PAIRING_WITHOUT_SIGNED_IDENTITY", codes(out))

    def test_arabic_signed_identity(self):
        rc, out = run("إقران الأقران بهوية موقعة.\nNOT TESTED: جهاز حقيقي.\n")
        self.assertEqual((rc, codes(out)), (0, []))

    def test_arabic_secure_claim(self):
        rc, out = run("إقران آمن للأقران بهوية موقعة.\n")
        self.assertIn("PAIRING_SECURE_CLAIM_BEFORE_SIGNATURE_DECISION",
                      codes(out))

    def test_secret_literal_rejected_not_echoed(self):
        rc, out = run('Peer pairing.\nsigned-identity-evidence: x\n'
                      'pairing_secret = "planted-literal-value"\n')
        self.assertIn("PAIRING_SECRET_LITERAL", codes(out))
        self.assertNotIn("planted-literal-value", json.dumps(out))

    def test_secret_placeholder_ok(self):
        rc, out = run('Peer pairing.\nsigned-identity-evidence: x\n'
                      'pairing_secret = "${PAIRING_SECRET}"\n')
        self.assertEqual((rc, codes(out)), (0, []))

    def test_empty_signed_marker_not_evidence(self):
        rc, out = run("Peer pairing.\nsigned-identity-evidence:\n"
                      "NOT TESTED: identity.\n")
        self.assertIn("PAIRING_WITHOUT_SIGNED_IDENTITY", codes(out))

    def test_missing_file_exit2(self):
        r = subprocess.run([sys.executable, str(GUARD), "/nonexistent/x"],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 2)

    def test_empty_and_non_utf8_exit2_beats_1(self):
        rc, out = run("Peer pairing enabled.\n", b"\xff\xfe\x00")
        self.assertEqual(rc, 2)
        rc2, _ = run("   \n")
        self.assertEqual(rc2, 2)

    def test_samples(self):
        clean = (HERE / "samples/clean.txt").read_text(encoding="utf-8")
        planted = (HERE / "samples/planted.txt").read_text(encoding="utf-8")
        rc, out = run(clean, planted)
        self.assertEqual(rc, 1)
        self.assertEqual(codes(out, 0), [])
        self.assertEqual(set(codes(out, 1)), {
            "PAIRING_WITHOUT_SIGNED_IDENTITY",
            "MISSING_NOT_TESTED_FOR_UNSIGNED_PAIRING",
            "PAIRING_SECURE_CLAIM_BEFORE_SIGNATURE_DECISION",
            "PAIRING_SECRET_LITERAL"})


if __name__ == "__main__":
    unittest.main()
