import unittest
from relay_reconnect import RelayReconnect, ReconnectError


def drive_to_connecting(r, t=0):
    r.apply("connection_lost", t)
    snap = r.snapshot(t)
    return r.apply("attempt_due_begin", t + snap["next_attempt_in_ms"])


class ConfigTests(unittest.TestCase):
    def test_defaults_schedule(self):
        self.assertEqual(RelayReconnect().schedule_ms(),
                         [1000, 2000, 4000, 8000, 16000])

    def test_delay_capped_at_max(self):
        r = RelayReconnect(base_delay_ms=1000, max_delay_ms=3000, max_attempts=5)
        self.assertEqual(r.schedule_ms(), [1000, 2000, 3000, 3000, 3000])

    def test_planted_invalid_configs_fail_closed(self):
        for kw in ({"base_delay_ms": 0}, {"base_delay_ms": True},
                   {"base_delay_ms": 1.5}, {"max_delay_ms": 10},
                   {"max_attempts": 0}, {"max_attempts": 21},
                   {"multiplier": 0}, {"multiplier": "2"}):
            with self.assertRaises(ReconnectError, msg=str(kw)):
                RelayReconnect(**kw)


class FlowTests(unittest.TestCase):
    def test_happy_path_success_resets_budget(self):
        r = RelayReconnect(max_attempts=3)
        drive_to_connecting(r)
        snap = r.apply("attempt_failed", 1000)
        self.assertEqual((snap["state"], snap["attempt"], snap["next_attempt_in_ms"]),
                         ("waiting", 1, 2000))
        r.apply("attempt_due_begin", 3000)
        snap = r.apply("attempt_succeeded", 3100)
        self.assertEqual((snap["state"], snap["attempt"], snap["attempts_left"]),
                         ("connected", 0, 3))

    def test_exhaustion_is_terminal(self):
        r = RelayReconnect(max_attempts=2)
        drive_to_connecting(r)
        r.apply("attempt_failed", 1000)
        r.apply("attempt_due_begin", 3000)
        snap = r.apply("attempt_failed", 3000)
        self.assertEqual(snap["state"], "exhausted")
        self.assertTrue(snap["is_terminal"] and snap["can_retry_manually"])
        self.assertIsNone(snap["next_attempt_in_ms"])
        for ev in ("attempt_due_begin", "attempt_failed", "connection_lost"):
            with self.assertRaises(ReconnectError):
                r.apply(ev, 4000)
        self.assertEqual(r.state, "exhausted")

    def test_manual_reset_only_from_terminal(self):
        r = RelayReconnect(max_attempts=1)
        with self.assertRaises(ReconnectError):
            r.apply("manual_reset", 0)
        drive_to_connecting(r)
        r.apply("attempt_failed", 1000)
        self.assertEqual(r.state, "exhausted")
        snap = r.apply("manual_reset", 2000)
        self.assertEqual((snap["state"], snap["attempt"]), ("idle", 0))

    def test_begin_before_due_rejected_state_unchanged(self):
        r = RelayReconnect()
        r.apply("connection_lost", 0)
        with self.assertRaises(ReconnectError):
            r.apply("attempt_due_begin", 999)
        self.assertEqual(r.state, "waiting")
        r.apply("attempt_due_begin", 1000)
        self.assertEqual(r.state, "connecting")

    def test_unknown_event_and_bad_transitions_fail_closed(self):
        r = RelayReconnect()
        for ev in ("explode", "", None, "attempt_failed", "attempt_succeeded"):
            with self.assertRaises(ReconnectError, msg=str(ev)):
                r.apply(ev, 0)
        self.assertEqual(r.state, "idle")

    def test_stop_is_terminal_and_blocks_cycle(self):
        r = RelayReconnect()
        r.apply("connection_lost", 0)
        snap = r.apply("stop", 10)
        self.assertEqual(snap["state"], "stopped")
        with self.assertRaises(ReconnectError):
            r.apply("attempt_due_begin", 5000)

    def test_clock_backwards_and_bool_clock_rejected(self):
        r = RelayReconnect()
        r.apply("connection_lost", 1000)
        with self.assertRaises(ReconnectError):
            r.snapshot(999)
        with self.assertRaises(ReconnectError):
            r.snapshot(True)

    def test_snapshot_messages_ar_en_no_raw_codes(self):
        r = RelayReconnect(max_attempts=1)
        drive_to_connecting(r)
        snap = r.apply("attempt_failed", 1000)
        self.assertEqual(snap["message_key"], "relay.reconnect.exhausted")
        self.assertTrue(snap["message_ar"] and snap["message_en"])
        self.assertNotIn("Error", snap["message_en"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
