"""Structural checks for I-379 route_guard.dart.

Dart execution is NOT_TESTED in this lane (no Dart/Flutter SDK here), so
these checks pin the fail-closed contract in the source text: purity,
allow/redirect/deny outcomes with machine-readable reasons, locked
precedence, role denial without redirect, and construction-time config
validation. Run: python3 -m unittest test_route_guard -v
"""
import pathlib
import unittest

HERE = pathlib.Path(__file__).resolve().parent
SRC = (HERE / "route_guard.dart").read_text(encoding="utf-8")
TEST = (HERE / "route_guard_test.dart").read_text(encoding="utf-8")


class RouteGuardStructure(unittest.TestCase):
    def test_pure_no_imports_no_io_no_clock(self):
        self.assertNotIn("import ", SRC)
        for token in ("DateTime", "Random", "File(", "HttpClient", "Widget"):
            self.assertNotIn(token, SRC)

    def test_outcomes_and_requirements(self):
        self.assertIn(
            "enum RouteRequirement { publicAccess, signedIn, verified }", SRC)
        self.assertIn("enum GuardOutcome { allow, redirect, deny }", SRC)

    def test_fail_closed_denials(self):
        self.assertIn("GuardDecision.deny('invalid_path')", SRC)
        self.assertIn("GuardDecision.deny('unknown_route')", SRC)
        self.assertIn("GuardDecision.deny('insufficient_role')", SRC)

    def test_redirect_reasons(self):
        for reason in ("session_locked", "already_signed_in",
                       "authentication_required", "verification_required"):
            self.assertIn(f"'{reason}'", SRC)
            self.assertIn(f"'{reason}'", TEST)

    def test_locked_precedence_before_requirement_switch(self):
        self.assertLess(SRC.index("if (session.locked)"),
                        SRC.index("switch (spec.requirement)"))

    def test_inconsistent_session_fails_closed(self):
        self.assertIn("bool get effectivelyVerified => signedIn && verified;",
                      SRC)

    def test_path_normalization_rejections(self):
        for token in ("raw.contains('\\\\')", "raw.contains('?')",
                      "raw.contains('#')", "raw.contains('://')",
                      "'%2f'", "'%5c'", "segment == '..'"):
            self.assertIn(token, SRC)

    def test_config_validation_throws(self):
        self.assertGreaterEqual(SRC.count("throw ArgumentError"), 6)
        self.assertIn("duplicate route path", SRC)
        self.assertIn("public route cannot require a role", SRC)
        self.assertIn("guard paths must be distinct", SRC)

    def test_home_path_distinct_from_guard_paths_r1(self):
        for token in ("homePath == signInPath", "homePath == verifyPath",
                      "homePath == lockedPath"):
            self.assertIn(token, SRC)
        self.assertIn("homePath equal to guard path rejected", TEST)

    def test_return_to_only_from_validated_path(self):
        # returnTo is always the normalized path variable, never raw input.
        self.assertNotIn("returnTo: rawPath", SRC)
        self.assertIn("returnTo: path", SRC)

    def test_dart_tests_cover_boundaries(self):
        for label in ("invalid path rejected", "unknown route denied",
                      "locked wins over signed out",
                      "role does not bypass verification",
                      "duplicate normalized path rejected"):
            self.assertIn(label, TEST)


if __name__ == "__main__":
    unittest.main()
