"""Probe tests for the I-72 connection state machine mirror."""
import unittest

from agent_connection_mirror import (
    AgentConnectionMachine,
    AgentConnectionState as S,
    ConnectionFailure as F,
    backoff_seconds,
)


def connected_machine():
    m = AgentConnectionMachine()
    g = m.connect()
    assert m.mark_verifying(g)
    assert m.mark_connected(g)
    return m


class ConnectVerifyTest(unittest.TestCase):
    def test_happy_path_connect_verify_connected(self):
        m = connected_machine()
        self.assertEqual(m.state, S.connected)
        self.assertTrue(m.is_connected)
        self.assertEqual(m.failed_attempts, 0)

    def test_connected_requires_verifying_first(self):
        m = AgentConnectionMachine()
        g = m.connect()
        with self.assertRaises(RuntimeError):
            m.mark_connected(g)

    def test_double_connect_rejected_while_busy(self):
        m = AgentConnectionMachine()
        m.connect()
        with self.assertRaises(RuntimeError):
            m.connect()

    def test_connect_rejected_while_connected(self):
        with self.assertRaises(RuntimeError):
            connected_machine().connect()

    def test_verification_rejected_fails_with_reason(self):
        m = AgentConnectionMachine()
        g = m.connect()
        m.mark_verifying(g)
        self.assertTrue(m.fail(g, F.verificationRejected))
        self.assertEqual(m.state, S.failed)
        self.assertEqual(m.failure, F.verificationRejected)
        self.assertEqual(m.failed_attempts, 1)

    def test_fail_with_none_becomes_unknown(self):
        m = AgentConnectionMachine()
        g = m.connect()
        m.fail(g, F.none)
        self.assertEqual(m.failure, F.unknown)

    def test_retry_after_failure_resets_on_success(self):
        m = AgentConnectionMachine()
        g = m.connect()
        m.fail(g, F.network)
        g = m.connect()
        m.mark_verifying(g)
        m.mark_connected(g)
        self.assertEqual(m.failed_attempts, 0)
        self.assertEqual(m.failure, F.none)


class StaleGenerationTest(unittest.TestCase):
    def test_stale_success_after_disconnect_ignored(self):
        m = AgentConnectionMachine()
        g = m.connect()
        m.mark_verifying(g)
        m.disconnect()
        self.assertFalse(m.mark_connected(g))
        self.assertEqual(m.state, S.disconnecting)

    def test_stale_failure_after_new_attempt_ignored(self):
        m = AgentConnectionMachine()
        g1 = m.connect()
        m.fail(g1, F.timeout)
        g2 = m.connect()
        self.assertFalse(m.fail(g1, F.network))
        self.assertEqual(m.state, S.connecting)
        self.assertEqual(m.generation, g2)

    def test_stale_disconnect_completion_ignored(self):
        m = connected_machine()
        g = m.disconnect()
        self.assertFalse(m.mark_disconnected(g - 1))
        self.assertEqual(m.state, S.disconnecting)
        self.assertTrue(m.mark_disconnected(g))
        self.assertEqual(m.state, S.disconnected)


class DisconnectReconnectTest(unittest.TestCase):
    def test_disconnect_from_connected(self):
        m = connected_machine()
        g = m.disconnect()
        self.assertTrue(m.is_busy)
        m.mark_disconnected(g)
        self.assertTrue(m.can_connect)
        self.assertFalse(m.can_disconnect)

    def test_disconnect_rejected_when_disconnected(self):
        with self.assertRaises(RuntimeError):
            AgentConnectionMachine().disconnect()

    def test_reconnect_from_connected_goes_through_verifying(self):
        m = connected_machine()
        g = m.reconnect()
        self.assertEqual(m.state, S.reconnecting)
        m.mark_verifying(g)
        m.mark_connected(g)
        self.assertEqual(m.state, S.connected)

    def test_reconnect_from_disconnected_rejected(self):
        with self.assertRaises(RuntimeError):
            AgentConnectionMachine().reconnect()

    def test_reconnect_budget_exhausted_after_max_failures(self):
        m = AgentConnectionMachine()
        for _ in range(5):
            g = m.connect() if m.can_connect and m.failed_attempts == 0 else m.reconnect()
            m.fail(g, F.network)
        self.assertEqual(m.failed_attempts, 5)
        self.assertFalse(m.can_reconnect)
        # Manual connect remains possible; only auto-reconnect is capped.
        self.assertTrue(m.can_connect)
        # R3: disconnect from failed must not reset the counter/bypass.
        self.assertFalse(m.can_disconnect)
        with self.assertRaises(RuntimeError):
            m.disconnect()
        self.assertEqual(m.failed_attempts, 5)


class BackoffAndRestoreTest(unittest.TestCase):
    def test_backoff_table_and_cap(self):
        # R3: five steps unified with the 5-attempt limit, cap 16.
        self.assertEqual([backoff_seconds(n) for n in range(0, 9)],
                         [0, 1, 2, 4, 8, 16, 16, 16, 16])

    def test_snapshot_roundtrip_failed(self):
        m = AgentConnectionMachine()
        g = m.connect()
        m.fail(g, F.verificationExpired)
        r = AgentConnectionMachine.restore(m.snapshot())
        self.assertEqual(r.state, S.failed)
        self.assertEqual(r.failure, F.verificationExpired)
        self.assertEqual(r.failed_attempts, 1)

    def test_transient_states_restore_as_interrupted_disconnected(self):
        for state in ("connecting", "verifying", "disconnecting", "reconnecting"):
            r = AgentConnectionMachine.restore(
                {"state": state, "failure": "none", "failedAttempts": 2})
            self.assertEqual(r.state, S.disconnected, state)
            self.assertEqual(r.failure, F.interrupted, state)
            self.assertEqual(r.failed_attempts, 2, state)

    def test_unknown_snapshot_state_is_safe(self):
        r = AgentConnectionMachine.restore({"state": "bogus"})
        self.assertEqual(r.state, S.disconnected)
        self.assertEqual(r.failure, F.unknown)

    def test_negative_attempts_clamped(self):
        r = AgentConnectionMachine.restore(
            {"state": "failed", "failure": "network", "failedAttempts": -3})
        self.assertEqual(r.failed_attempts, 0)



class SettledDuplicateTest(unittest.TestCase):
    """R1: settled/duplicate results, same generation -> False."""

    def test_duplicate_verifying_and_connected_ignored(self):
        m = AgentConnectionMachine()
        g = m.connect()
        self.assertTrue(m.mark_verifying(g))
        self.assertFalse(m.mark_verifying(g))
        self.assertTrue(m.mark_connected(g))
        self.assertFalse(m.mark_connected(g))
        self.assertFalse(m.mark_verifying(g))
        self.assertEqual(m.state, S.connected)

    def test_duplicate_fail_ignored_without_recount(self):
        m = AgentConnectionMachine()
        g = m.connect()
        self.assertTrue(m.fail(g, F.network))
        self.assertFalse(m.fail(g, F.timeout))
        self.assertFalse(m.mark_connected(g))
        self.assertEqual(m.state, S.failed)
        self.assertEqual(m.failure, F.network)
        self.assertEqual(m.failed_attempts, 1)

    def test_duplicate_disconnected_ignored(self):
        m = connected_machine()
        g = m.disconnect()
        self.assertTrue(m.mark_disconnected(g))
        self.assertFalse(m.mark_disconnected(g))
        self.assertFalse(m.fail(g, F.network))
        self.assertEqual(m.state, S.disconnected)
        self.assertEqual(m.failed_attempts, 0)


class FailureExitTest(unittest.TestCase):
    """R2: failure exits from connected and disconnecting."""

    def test_connected_session_drop_fails_closed(self):
        m = connected_machine()
        g = m.generation
        self.assertTrue(m.fail(g, F.network))
        self.assertEqual(m.state, S.failed)
        self.assertEqual(m.failed_attempts, 1)
        self.assertTrue(m.can_reconnect)
        self.assertFalse(m.can_disconnect)

    def test_disconnect_timeout_exits_to_failed(self):
        m = connected_machine()
        g = m.disconnect()
        self.assertTrue(m.fail(g, F.timeout))
        self.assertEqual(m.state, S.failed)
        self.assertEqual(m.failure, F.timeout)
        # Late disconnect completion for the same generation: ignored.
        self.assertFalse(m.mark_disconnected(g))
        # Manual connect is the documented exit from failed.
        g2 = m.connect()
        self.assertTrue(m.mark_verifying(g2))
        self.assertTrue(m.mark_connected(g2))
        self.assertEqual(m.failed_attempts, 0)


if __name__ == "__main__":
    unittest.main(verbosity=2)
