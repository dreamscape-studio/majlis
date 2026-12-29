import json, subprocess, sys, tempfile, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from guard import scan_text, scan_sources, load_json_manifest, InvalidInput

def rules(text):
    return {f["rule"] for f in scan_text(text, "t.log")}

class GuardTests(unittest.TestCase):
    def test_clean_log(self):
        self.assertEqual(rules("INFO start ok\nDEBUG retry 2/3 status=200\n"), set())
    def test_email(self):
        self.assertIn("EMAIL", rules("user alice.smith@example.org logged in"))
    def test_bearer(self):
        self.assertIn("BEARER_TOKEN", rules("Authorization: Bearer abcDEF1234567890"))
    def test_bearer_placeholder_clean(self):
        self.assertEqual(rules("Authorization: Bearer [REDACTED]"), set())
    def test_api_key_assignment(self):
        self.assertIn("SECRET_ASSIGNMENT", rules("api_key=live_1234567890abcdef"))
    def test_password_placeholder_clean(self):
        self.assertEqual(rules("password=[REDACTED] token=***"), set())
    def test_url_credentials(self):
        self.assertIn("URL_CREDENTIALS", rules("db postgres://svc:s3cretpass@host:5432/x"))
    def test_query_secret(self):
        self.assertIn("QUERY_SECRET", rules("GET /cb?token=abc123456789 HTTP/1.1"))
    def test_jwt(self):
        self.assertIn("JWT", rules("jwt eyJhbGciOiJIUzI1NiJ9.eyJzdWIiOiIxMjM0NTY3ODkwIn0.signaturepart"))
    def test_aws_key(self):
        self.assertIn("AWS_ACCESS_KEY", rules("key AKIAIOSFODNN7EXAMPLE end"))
    def test_private_key_block(self):
        self.assertIn("PRIVATE_KEY_BLOCK", rules("-----BEGIN RSA PRIVATE KEY-----"))
    def test_github_and_slack(self):
        self.assertIn("GITHUB_TOKEN", rules("ghp_" + "A" * 36))
        self.assertIn("SLACK_TOKEN", rules("xoxb-1234567890-abcd"))
    def test_findings_never_echo_secret(self):
        secret = "live_1234567890abcdef"
        out = json.dumps(scan_text(f"api_key={secret}", "t"))
        self.assertNotIn(secret, out)
    def test_line_and_column(self):
        f = scan_text("ok\nmail bob@example.net\n", "t")[0]
        self.assertEqual((f["line"], f["source"]), (2, "t"))
    def test_nul_invalid(self):
        with self.assertRaises(InvalidInput):
            scan_text("a\x00b")
    def test_non_string_invalid(self):
        with self.assertRaises(InvalidInput):
            scan_sources([("a", 42)])
    def test_duplicate_source_invalid(self):
        with self.assertRaises(InvalidInput):
            scan_sources([("a", "ok"), ("a", "ok")])
    def test_empty_sources_invalid(self):
        with self.assertRaises(InvalidInput):
            scan_sources([])
    def test_manifest_ok_and_bad(self):
        self.assertEqual(load_json_manifest('{"logs":[{"name":"a","text":"ok"}]}'), [("a", "ok")])
        with self.assertRaises(InvalidInput):
            load_json_manifest('{"logs":[{"name":"a","text":"ok","x":1}]}')
        with self.assertRaises(InvalidInput):
            load_json_manifest('{"logs":[],"logs":[]}')
    def test_r1_quoted_json_keys(self):
        self.assertIn("SECRET_ASSIGNMENT", rules('{"password": "hunter2secret"}'))
        self.assertIn("SECRET_ASSIGNMENT", rules('{"token":"abc123456789"}'))
        self.assertIn("SECRET_ASSIGNMENT", rules("{'api_key': 'live_1234567890'}"))
    def test_r1_quoted_json_placeholders_clean(self):
        self.assertEqual(rules('{"password": "[REDACTED]", "token": "***"}'), set())
    def test_r2_quoted_values(self):
        self.assertIn("SECRET_ASSIGNMENT", rules("password='hunter2secret'"))
        self.assertIn("SECRET_ASSIGNMENT", rules('password="hunter2secret"'))
        self.assertIn("BEARER_TOKEN", rules('Authorization: Bearer "abcDEF1234567890"'))
        self.assertIn("BEARER_TOKEN", rules("Authorization: Bearer 'abcDEF1234567890'"))
    def test_r2_quoted_placeholders_clean(self):
        self.assertEqual(rules("password='[REDACTED]' token=\"[REDACTED]\" Authorization: Bearer \"[REDACTED]\" Bearer '***'"), set())
    def test_r3_encrypted_and_dsa_private_key(self):
        self.assertIn("PRIVATE_KEY_BLOCK", rules("-----BEGIN ENCRYPTED PRIVATE KEY-----"))
        self.assertIn("PRIVATE_KEY_BLOCK", rules("-----BEGIN DSA PRIVATE KEY-----"))
        self.assertIn("PRIVATE_KEY_BLOCK", rules("-----BEGIN PRIVATE KEY-----"))
    def test_cli_exit_codes(self):
        d = Path(tempfile.mkdtemp())
        clean = d / "clean.log"; clean.write_text("INFO ok\n")
        dirty = d / "dirty.log"; dirty.write_text("mail bob@example.net\n")
        g = str(Path(__file__).parent / "guard.py")
        self.assertEqual(subprocess.run([sys.executable, g, str(clean)], capture_output=True).returncode, 0)
        r = subprocess.run([sys.executable, g, str(dirty)], capture_output=True, text=True)
        self.assertEqual(r.returncode, 1); self.assertNotIn("bob@example.net", r.stdout)
        self.assertEqual(subprocess.run([sys.executable, g, str(d / "missing.log")], capture_output=True).returncode, 2)
        self.assertEqual(subprocess.run([sys.executable, g], capture_output=True).returncode, 2)

if __name__ == "__main__":
    unittest.main()
