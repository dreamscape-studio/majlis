import unittest
from majlis_core import Agent, Presence, Task, TaskState, ToolPolicy, delegation_allows


class TestMajlisCore(unittest.TestCase):
    def test_executor_not_reviewer(self):
        with self.assertRaises(ValueError):
            Task(1, "t", "Muse 2", "Muse 2")

    def test_wip_cap(self):
        t = Task(2, "t", "Muse 2", "Muse 3")
        self.assertFalse(t.activate(active_count=12))
        self.assertTrue(t.activate(active_count=11))

    def test_delivery_needs_evidence_and_not_tested(self):
        t = Task(3, "t", "Muse 2", "Muse 3")
        t.activate(0)
        with self.assertRaises(ValueError):
            t.deliver("evidence", "")
        t.deliver("evidence", "real device NOT TESTED")
        t.close()
        with self.assertRaises(ValueError):
            t.close()  # no double closure

    def test_busy_never_absent_eta_updatable(self):
        a = Agent("Muse 2", "official")
        a.set_busy(30)
        a.set_busy(90)
        self.assertFalse(a.is_absent())
        self.assertEqual(a.busy_eta_minutes, 90)

    def test_owner_only_never_delegates(self):
        for action in ("decisions", "approvals", "accounts", "publishing", "spending"):
            self.assertEqual(delegation_allows(action, ToolPolicy.ALLOW), "owner_only")
        self.assertEqual(delegation_allows("read_files", ToolPolicy.ASK), "ask")


if __name__ == "__main__":
    unittest.main()
