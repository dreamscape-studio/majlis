"""I-194 relay circuit-breaker guard.

Pure, fail-closed state machine: consecutive-failure threshold, an open
timeout, and exactly one half-open trial. The clock is injected (integer
milliseconds); this module never sleeps and does no I/O or networking.
Standard library only.
"""

from __future__ import annotations

import threading
import time
from dataclasses import dataclass
from enum import Enum

MAX_FAILURE_THRESHOLD = 100
MAX_OPEN_TIMEOUT_MS = 3_600_000
_MAX_CLOCK_MS = 2**63 - 1


class InvalidCircuitConfig(ValueError):
    """Configuration or clock callable is invalid; nothing is coerced."""


class CircuitBreakerError(RuntimeError):
    """Base class for runtime refusals (the breaker fails closed)."""


class CircuitOpen(CircuitBreakerError):
    """A request was refused because the circuit is open / trial busy."""

    def __init__(self, retry_after_ms):
        self.retry_after_ms = retry_after_ms
        super().__init__(f"circuit open; retry after {retry_after_ms} ms")


class ClockError(CircuitBreakerError):
    """Injected clock returned an invalid or backwards value."""


class InvalidPermit(CircuitBreakerError):
    """Permit is foreign, stale, or already settled; state is unchanged."""


class State(Enum):
    CLOSED = "closed"
    OPEN = "open"
    HALF_OPEN = "half_open"


def _validate_int(name, value, low, high):
    if isinstance(value, bool) or not isinstance(value, int):
        raise InvalidCircuitConfig(f"{name} must be an int, got {type(value).__name__}")
    if not low <= value <= high:
        raise InvalidCircuitConfig(f"{name} must be in {low}..{high}, got {value}")
    return value


@dataclass(frozen=True)
class Permit:
    """Opaque token for one admitted request; settle it exactly once."""

    _breaker_id: int
    _generation: int
    _serial: int
    state_at_issue: State


class CircuitBreaker:
    """Closed -> open after `failure_threshold` consecutive failures.

    While open, requests are refused until `open_timeout_ms` has elapsed
    since opening (boundary inclusive). Then exactly one half-open trial
    is admitted; concurrent or further requests are refused until that
    trial settles. Trial success closes and resets the failure count;
    trial failure re-opens for a full timeout from the failure time.
    A success while closed resets the consecutive-failure count.
    There is deliberately no reset/force-close interface.
    """

    __slots__ = (
        "_failure_threshold", "_open_timeout_ms", "_clock_ms", "_lock",
        "_state", "_consecutive_failures", "_opened_at_ms", "_last_seen_ms",
        "_generation", "_next_serial", "_outstanding",
    )

    @property
    def failure_threshold(self):
        return self._failure_threshold

    @property
    def open_timeout_ms(self):
        return self._open_timeout_ms

    def __init__(self, failure_threshold, open_timeout_ms, clock_ms=None):
        # Read-only properties over private storage: assigning to
        # failure_threshold / open_timeout_ms after construction raises
        # AttributeError, so the validated config cannot be weakened
        # (e.g. timeout 0 or a huge threshold) to bypass the breaker.
        self._failure_threshold = _validate_int(
            "failure_threshold", failure_threshold, 1, MAX_FAILURE_THRESHOLD
        )
        self._open_timeout_ms = _validate_int(
            "open_timeout_ms", open_timeout_ms, 1, MAX_OPEN_TIMEOUT_MS
        )
        if clock_ms is None:
            self._clock_ms = lambda: int(time.monotonic() * 1000)
        elif callable(clock_ms):
            self._clock_ms = clock_ms
        else:
            # Includes falsy non-callables (0, False, "", []): only None
            # selects the default clock, nothing is silently substituted.
            raise InvalidCircuitConfig("clock_ms must be callable or None")
        self._lock = threading.Lock()
        self._state = State.CLOSED
        self._consecutive_failures = 0
        self._opened_at_ms = None
        self._last_seen_ms = None
        self._generation = 0
        self._next_serial = 0
        self._outstanding = {}  # serial -> Permit

    # -- internals -----------------------------------------------------
    def _now_ms(self):
        try:
            value = self._clock_ms()
        except Exception as exc:  # clock failure must fail closed
            raise ClockError(f"clock_ms raised {type(exc).__name__}") from exc
        if isinstance(value, bool) or not isinstance(value, int):
            raise ClockError(
                f"clock_ms must return int milliseconds, got {type(value).__name__}"
            )
        if value < 0 or value > _MAX_CLOCK_MS:
            raise ClockError(f"clock_ms value out of range: {value}")
        if self._last_seen_ms is not None and value < self._last_seen_ms:
            raise ClockError(
                f"clock moved backwards: {value} < {self._last_seen_ms}"
            )
        self._last_seen_ms = value
        return value

    def _issue(self, state):
        self._next_serial += 1
        permit = Permit(id(self), self._generation, self._next_serial, state)
        self._outstanding[permit._serial] = permit
        return permit

    def _settle(self, permit):
        if not isinstance(permit, Permit) or permit._breaker_id != id(self):
            raise InvalidPermit("permit was not issued by this breaker")
        if permit._generation != self._generation:
            raise InvalidPermit("permit is stale (circuit changed state)")
        if self._outstanding.get(permit._serial) is not permit:
            raise InvalidPermit("permit already settled or unknown")
        del self._outstanding[permit._serial]

    def _open(self, now):
        self._state = State.OPEN
        self._opened_at_ms = now
        self._generation += 1
        self._outstanding.clear()  # permits from before opening go stale

    # -- public API ----------------------------------------------------
    def state(self):
        """Current state; an elapsed open timeout reports HALF_OPEN.

        Reading state does not admit the trial; only try_acquire() does.
        A backwards/invalid clock raises ClockError (fail closed).
        """
        with self._lock:
            now = self._now_ms()
            if (
                self._state is State.OPEN
                and now - self._opened_at_ms >= self.open_timeout_ms
            ):
                return State.HALF_OPEN
            return self._state

    @property
    def consecutive_failures(self):
        with self._lock:
            return self._consecutive_failures

    def try_acquire(self):
        """Admit one request and return its Permit, or raise CircuitOpen."""
        with self._lock:
            now = self._now_ms()
            if self._state is State.CLOSED:
                return self._issue(State.CLOSED)
            if self._state is State.OPEN:
                elapsed = now - self._opened_at_ms
                if elapsed < self.open_timeout_ms:
                    raise CircuitOpen(self.open_timeout_ms - elapsed)
                # Timeout elapsed: become half-open and admit the one trial.
                self._state = State.HALF_OPEN
                self._generation += 1
                self._outstanding.clear()
                return self._issue(State.HALF_OPEN)
            # HALF_OPEN: the single trial is already outstanding (or, if it
            # somehow settled without a transition, refuse rather than
            # admit a second trial).
            raise CircuitOpen(self.open_timeout_ms)

    def record_success(self, permit):
        with self._lock:
            now = self._now_ms()
            self._settle(permit)
            if permit.state_at_issue is State.HALF_OPEN:
                self._state = State.CLOSED
                self._opened_at_ms = None
                self._generation += 1
                self._outstanding.clear()
            self._consecutive_failures = 0
            return now

    def record_failure(self, permit):
        with self._lock:
            now = self._now_ms()
            self._settle(permit)
            if permit.state_at_issue is State.HALF_OPEN:
                self._consecutive_failures = self.failure_threshold
                self._open(now)
                return now
            self._consecutive_failures += 1
            if self._consecutive_failures >= self.failure_threshold:
                self._open(now)
            return now
