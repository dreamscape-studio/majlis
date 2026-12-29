import pathlib, unittest
from verify_wiring_tracking import check
GOOD = "\n".join(
    f"| I-{n} | مدمج | seq {19000+n} دليل | خطوة — Leader |" for n in range(228, 249))
class T(unittest.TestCase):
    def test_good_21_rows(self):
        rows, errors = check(GOOD); self.assertEqual(len(rows), 21); self.assertEqual(errors, [])
    def test_missing_row_fails(self):
        _, errors = check(GOOD.replace("I-248", "I-999")); self.assertTrue(any("I-248" in e for e in errors))
    def test_no_source_fails(self):
        _, errors = check(GOOD.replace("seq 19228 دليل", "بلا مصدر", 1))
        self.assertTrue(any("no seq evidence" in e for e in errors))
    def test_bad_status_fails(self):
        _, errors = check(GOOD.replace("مدمج", "منتهي", 1))
        self.assertTrue(any("status not allowed" in e for e in errors))
    def test_no_owner_fails(self):
        _, errors = check(GOOD.replace("خطوة — Leader", "خطوة", 1))
        self.assertTrue(any("next step/owner" in e for e in errors))
    def test_duplicate_fails(self):
        _, errors = check(GOOD + "\n| I-228 | مدمج | seq 1 دليل | خطوة — Leader |")
        self.assertTrue(any("duplicate" in e for e in errors))
    def test_r1_rows_and_distribution(self):
        text = pathlib.Path(__file__).with_name("WIRING-TRACKING.md").read_text(encoding="utf-8")
        rows, errors = check(text); self.assertEqual(errors, [])
        self.assertEqual(rows["I-246"][0], "مقبول على الدليل غير مدمج")
        self.assertIn("Muse 13", rows["I-236"][2])
        statuses = [v[0] for v in rows.values()]
        self.assertEqual(statuses.count("مقبول على الدليل غير مدمج"), 14)
        self.assertEqual(statuses.count("قيد المراجعة"), 3)
if __name__ == "__main__":
    unittest.main()
