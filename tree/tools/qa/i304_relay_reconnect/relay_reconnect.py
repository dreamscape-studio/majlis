"""I-304 (scope of I-267): relay reconnection state contract for the UI.

Pure, deterministic state machine. No I/O, no timers, no randomness:
the caller supplies a monotonic millisecond clock and performs the
actual connection attempt. Unknown events and invalid transitions
fail closed (raise, state unchanged) so the UI can never show a
reconnect state that the contract did not sanction.

Path: staging/wiring-relay/muse3/ (taken over by Muse 9 per Leader
seq 19823; first documented delivery closes I-304, no double close).
"""
from __future__ import annotations

STATES = ("idle", "connected", "waiting", "connecting", "exhausted", "stopped")
TERMINAL = ("exhausted", "stopped")
EVENTS = ("connection_lost", "attempt_due_begin", "attempt_succeeded",
          "attempt_failed", "stop", "manual_reset")

_MESSAGES = {
    "idle": ("relay.reconnect.idle", "غير متصل", "Not connected"),
    "connected": ("relay.reconnect.connected", "متصل", "Connected"),
    "waiting": ("relay.reconnect.waiting", "جارٍ إعادة الاتصال…", "Reconnecting…"),
    "connecting": ("relay.reconnect.connecting", "جارٍ الاتصال…", "Connecting…"),
    "exhausted": ("relay.reconnect.exhausted",
                  "تعذّرت إعادة الاتصال. حاول يدويًا.",
                  "Could not reconnect. Try manually."),
    "stopped": ("relay.reconnect.stopped", "أُوقفت إعادة الاتصال",
                "Reconnect stopped"),
}


class ReconnectError(ValueError):
    """Invalid config, event, transition, or clock. State is unchanged."""


def _check_int(name, value, lo, hi):
    if isinstance(value, bool) or not isinstance(value, int):
        raise ReconnectError(f"{name} must be an int")
    if not lo <= value <= hi:
        raise ReconnectError(f"{name} out of range [{lo}, {hi}]")
    return value


class RelayReconnect:
    """Backoff + attempt cap + terminal state, as a UI-facing contract."""

    def __init__(self, base_delay_ms=1000, max_delay_ms=30000,
                 max_attempts=5, multiplier=2):
        self.base_delay_ms = _check_int("base_delay_ms", base_delay_ms, 100, 60000)
        self.max_delay_ms = _check_int("max_delay_ms", max_delay_ms,
                                       self.base_delay_ms, 300000)
        self.max_attempts = _check_int("max_attempts", max_attempts, 1, 20)
        self.multiplier = _check_int("multiplier", multiplier, 1, 10)
        self.state = "idle"
        self.attempt = 0               # attempts already failed in this cycle
        self.next_attempt_at_ms = None
        self._last_now_ms = None

    # -- clock ---------------------------------------------------------
    def _now(self, now_ms):
        _check_int("now_ms", now_ms, 0, 2**63 - 1)
        if self._last_now_ms is not None and now_ms < self._last_now_ms:
            raise ReconnectError("clock went backwards")
        self._last_now_ms = now_ms
        return now_ms

    # -- schedule ------------------------------------------------------
    def delay_for_attempt(self, attempt):
        """Delay before retry number `attempt` (1-based), capped."""
        _check_int("attempt", attempt, 1, self.max_attempts)
        delay = self.base_delay_ms * (self.multiplier ** (attempt - 1))
        return min(delay, self.max_delay_ms)

    def schedule_ms(self):
        return [self.delay_for_attempt(n)
                for n in range(1, self.max_attempts + 1)]

    # -- transitions ---------------------------------------------------
    def apply(self, event, now_ms):
        if event not in EVENTS:
            raise ReconnectError(f"unknown event: {event!r}")
        now = self._now(now_ms)
        handler = getattr(self, "_on_" + event)
        handler(now)
        return self.snapshot(now)

    def _schedule_or_exhaust(self, now):
        if self.attempt >= self.max_attempts:
            self.state = "exhausted"
            self.next_attempt_at_ms = None
        else:
            self.state = "waiting"
            self.next_attempt_at_ms = now + self.delay_for_attempt(self.attempt + 1)

    def _on_connection_lost(self, now):
        if self.state not in ("idle", "connected"):
            raise ReconnectError(f"connection_lost not allowed from {self.state}")
        self.attempt = 0
        self._schedule_or_exhaust(now)

    def _on_attempt_due_begin(self, now):
        if self.state != "waiting":
            raise ReconnectError(f"attempt_due_begin not allowed from {self.state}")
        if now < self.next_attempt_at_ms:
            raise ReconnectError("attempt not due yet")
        self.state = "connecting"
        self.next_attempt_at_ms = None

    def _on_attempt_failed(self, now):
        if self.state != "connecting":
            raise ReconnectError(f"attempt_failed not allowed from {self.state}")
        self.attempt += 1
        self._schedule_or_exhaust(now)

    def _on_attempt_succeeded(self, now):
        if self.state != "connecting":
            raise ReconnectError(f"attempt_succeeded not allowed from {self.state}")
        self.state = "connected"
        self.attempt = 0
        self.next_attempt_at_ms = None

    def _on_stop(self, now):
        if self.state in TERMINAL:
            raise ReconnectError(f"stop not allowed from {self.state}")
        self.state = "stopped"
        self.next_attempt_at_ms = None

    def _on_manual_reset(self, now):
        # Only an explicit user action out of a terminal state; a reset
        # mid-cycle would silently grant a fresh attempt budget.
        if self.state not in TERMINAL:
            raise ReconnectError(f"manual_reset not allowed from {self.state}")
        self.state = "idle"
        self.attempt = 0
        self.next_attempt_at_ms = None

    # -- UI snapshot ---------------------------------------------------
    def snapshot(self, now_ms):
        now = self._now(now_ms)
        key, ar, en = _MESSAGES[self.state]
        remaining = None
        if self.state == "waiting":
            remaining = max(0, self.next_attempt_at_ms - now)
        return {
            "state": self.state,
            "is_terminal": self.state in TERMINAL,
            "attempt": self.attempt,
            "max_attempts": self.max_attempts,
            "attempts_left": max(0, self.max_attempts - self.attempt),
            "next_attempt_in_ms": remaining,
            "can_retry_manually": self.state in TERMINAL,
            "message_key": key,
            "message_ar": ar,
            "message_en": en,
        }
