#!/usr/bin/env python3
"""Static boundary checks for e2ee_session_state.dart (I-234).

No Dart SDK is available in this environment, so these measured checks
verify the fail-closed structure of the Dart source and its fake-source
test file. They do not execute Dart; that remains NOT TESTED here.
Standard library only.
"""
import re
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = (HERE / "e2ee_session_state.dart").read_text(encoding="utf-8")
TEST = (HERE / "e2ee_session_state_test.dart").read_text(encoding="utf-8")


class WiringStructureTests(unittest.TestCase):
    def test_only_unverified_and_locked_states(self):
        self.assertIn("enum SessionUiState { unverified, locked }", SRC)
        self.assertNotRegex(SRC, r"SessionUiState\.(verified|secure|trusted)")

    def test_no_sender_auth_claim(self):
        self.assertIn("makes no sender-authentication claim", SRC)
        self.assertIn("verification_not_asserted", SRC)

    def test_claimed_verified_downgraded(self):
        self.assertIn("claimedVerifiedIgnored", SRC)
        self.assertLess(SRC.index("if (snapshot.claimedVerified)"),
                        SRC.index("sessionUnverified,\n      '"))

    def test_all_fail_closed_reasons_present(self):
        for code in ("no_session", "session_locked", "key_changed",
                     "invalid_snapshot", "fingerprint_malformed",
                     "session_expired", "clock_skew",
                     "source_timeout", "source_error"):
            self.assertIn(code, SRC)

    def test_locked_hides_fingerprint(self):
        locked = SRC[SRC.index("SessionUiOutcome _locked"):
                     SRC.index("SessionUiOutcome _unverified")]
        self.assertNotIn("fingerprintShort:", locked)

    def test_trust_action_never_allowed(self):
        self.assertIn("bool get allowsTrustAction => false;", SRC)

    def test_state_not_colour_alone(self):
        for token in ("labelAr", "iconName", "semanticsLabelAr"):
            self.assertIn(token, SRC)

    def test_timeout_and_catch_lock(self):
        self.assertIn("on TimeoutException", SRC)
        self.assertIn("SessionReason.sourceError", SRC)

    def test_no_logging_or_network(self):
        self.assertNotRegex(SRC, r"\bprint\s*\(")
        for forbidden in ("HttpClient", "Socket", "File(", "dart:io"):
            self.assertNotIn(forbidden, SRC)

    def test_fake_source_tests_cover_boundary(self):
        for name in ("session present is unverified only",
                     "claimed verified downgraded", "no session locks",
                     "key changed unverified", "source throw locks",
                     "source timeout locks", "zero timeout rejected"):
            self.assertIn(name, TEST)

    def test_positive_timeout_enforced(self):
        self.assertIn("fetchTimeout <= Duration.zero", SRC)


if __name__ == "__main__":
    unittest.main()
