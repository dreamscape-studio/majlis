import datetime
import json
import subprocess
import sys
import unittest

import blocker_owner_lint as lint

TODAY = datetime.date(2026, 12, 28)


def codes(result):
    return [v["code"] for v in result["violations"]]


class LintTests(unittest.TestCase):
    def run_check(self, data):
        return lint.check(lint.parse_register(data), TODAY)

    def test_clean_passes(self):
        r = self.run_check([{"id": "B-1", "owner": "Muse 15",
                             "review_date": "2026-12-28"}])
        self.assertEqual(r["verdict"], "PASS")
        self.assertEqual(r["violations"], [])

    def test_missing_owner_fails(self):
        for owner in (None, "", "   ", 7):
            r = self.run_check([{"id": "B-1", "owner": owner,
                                 "review_date": "2027-01-01"}])
            self.assertEqual(codes(r), ["MISSING_OWNER"])

    def test_missing_review_date_fails(self):
        for raw in (None, "", "  "):
            r = self.run_check([{"id": "B-1", "owner": "Leader",
                                 "review_date": raw}])
            self.assertEqual(codes(r), ["MISSING_REVIEW_DATE"])

    def test_overdue_fails_with_days(self):
        r = self.run_check([{"id": "B-2", "owner": "Leader",
                             "review_date": "2026-12-20"}])
        self.assertEqual(codes(r), ["OVERDUE_REVIEW"])
        self.assertEqual(r["violations"][0]["days_overdue"], 8)

    def test_due_today_and_future_pass(self):
        r = self.run_check([
            {"id": "B-1", "owner": "A", "review_date": "2026-12-28"},
            {"id": "B-2", "owner": "B", "review_date": "2027-06-01"}])
        self.assertEqual(r["verdict"], "PASS")

    def test_blockers_wrapper(self):
        r = self.run_check({"blockers": [
            {"owner": "A", "review_date": "2027-01-01"}]})
        self.assertEqual(r["verdict"], "PASS")
        self.assertEqual(r["blocker_count"], 1)

    def test_bad_inputs_fail_closed(self):
        for bad in ([], {}, "x", [1], [{"id": 3}],
                    [{"id": "B", "owner": "A", "review_date": "28-12-2026"}],
                    [{"id": "B", "owner": "A", "review_date": "2026-13-01"}],
                    [{"id": "B", "owner": "A", "review_date": 20261228}]):
            with self.assertRaises((lint.BadInput, ValueError)):
                self.run_check(bad)

    def test_cli_exit_codes(self):
        def cli(payload, extra=()):
            p = subprocess.run(
                [sys.executable, "blocker_owner_lint.py", "-",
                 "--today", "2026-12-28", *extra],
                input=json.dumps(payload), capture_output=True, text=True)
            return p.returncode, json.loads(p.stdout)
        code, out = cli([{"id": "B", "owner": "A",
                          "review_date": "2026-12-28"}])
        self.assertEqual((code, out["verdict"]), (0, "PASS"))
        code, out = cli([{"id": "B", "review_date": "2026-12-01"}])
        self.assertEqual((code, out["verdict"]), (1, "FAIL"))
        self.assertEqual(codes(out), ["MISSING_OWNER", "OVERDUE_REVIEW"])
        code, out = cli([])
        self.assertEqual((code, out["verdict"]), (2, "ERROR"))


if __name__ == "__main__":
    unittest.main()
