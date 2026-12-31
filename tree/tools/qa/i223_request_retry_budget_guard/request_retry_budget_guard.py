"""Fail-closed request retry budget guard (I-223, Muse 10).

One guard instance bounds one logical request's retries by BOTH a maximum
attempt count and a total deadline measured on an injected clock.  A
one-shot ticket carries the budget; once it settles (success, give-up, or
budget exhaustion) it can never be extended, reset, or reused.

Python standard library only.  No network, no real sleeping: time comes
from the injected ``clock_ms`` callable (monotonic milliseconds).
"""

import threading
import time

MAX_ATTEMPTS_LIMIT = 20
MAX_DEADLINE_MS = 3_600_000
_MAX_CLOCK_MS = 10**15


class RetryBudgetError(Exception):
    """Base class for all guard errors."""


class InvalidBudgetConfig(RetryBudgetError):
    """Configuration or clock callable is invalid; nothing was created."""


class ClockError(RetryBudgetError):
    """Clock returned an invalid or backwards value; no state changed."""


class InvalidTicket(RetryBudgetError):
    """Ticket is foreign, not a ticket, or already settled."""


class AlreadyStarted(RetryBudgetError):
    """start() was already called on this guard; no state changed.

    One guard bounds one logical request: a second start() must never
    issue a fresh full-budget ticket, whether the first ticket is
    still live, settled, or exhausted.
    """


class BudgetExhausted(RetryBudgetError):
    """Attempt budget or total deadline exhausted; ticket is settled."""

    def __init__(self, reason, attempts_used, elapsed_ms):
        super().__init__(
            "retry budget exhausted (%s): attempts_used=%d elapsed_ms=%d"
            % (reason, attempts_used, elapsed_ms)
        )
        self.reason = reason
        self.attempts_used = attempts_used
        self.elapsed_ms = elapsed_ms


def _strict_int(value, name, low, high):
    if isinstance(value, bool) or not isinstance(value, int):
        raise InvalidBudgetConfig("%s must be an int" % name)
    if value < low or value > high:
        raise InvalidBudgetConfig(
            "%s must be in %d..%d" % (name, low, high))
    return value


def _default_clock_ms():
    return time.monotonic_ns() // 1_000_000


class _Ticket:
    __slots__ = ("_owner", "_started_ms", "_last_seen_ms",
                 "_attempts_used", "_settled")

    def __init__(self, owner, started_ms):
        self._owner = owner
        self._started_ms = started_ms
        self._last_seen_ms = started_ms
        self._attempts_used = 0
        self._settled = False


class Attempt:
    """Immutable record of one consumed attempt."""

    __slots__ = ("_number", "_remaining_attempts", "_remaining_ms")

    def __init__(self, number, remaining_attempts, remaining_ms):
        self._number = number
        self._remaining_attempts = remaining_attempts
        self._remaining_ms = remaining_ms

    @property
    def number(self):
        return self._number

    @property
    def remaining_attempts(self):
        return self._remaining_attempts

    @property
    def remaining_ms(self):
        return self._remaining_ms


class RequestRetryBudgetGuard:
    """Bounds retries of one logical request; config is read-only."""

    __slots__ = ("_max_attempts", "_total_deadline_ms", "_clock_ms",
                 "_lock", "_token", "_started")

    def __init__(self, max_attempts, total_deadline_ms, clock_ms=None):
        self._max_attempts = _strict_int(
            max_attempts, "max_attempts", 1, MAX_ATTEMPTS_LIMIT)
        self._total_deadline_ms = _strict_int(
            total_deadline_ms, "total_deadline_ms", 1, MAX_DEADLINE_MS)
        if clock_ms is None:
            self._clock_ms = _default_clock_ms
        elif callable(clock_ms):
            self._clock_ms = clock_ms
        else:
            # Only None selects the default; falsy non-callables included.
            raise InvalidBudgetConfig("clock_ms must be callable or None")
        self._lock = threading.Lock()
        self._token = object()
        self._started = False

    @property
    def max_attempts(self):
        return self._max_attempts

    @property
    def total_deadline_ms(self):
        return self._total_deadline_ms

    # -- internals -----------------------------------------------------
    def _now(self, ticket=None):
        try:
            value = self._clock_ms()
        except Exception as exc:
            raise ClockError("clock_ms raised") from exc
        if isinstance(value, bool) or not isinstance(value, int):
            raise ClockError("clock_ms must return an int")
        if value < 0 or value > _MAX_CLOCK_MS:
            raise ClockError("clock_ms value out of range")
        if ticket is not None and value < ticket._last_seen_ms:
            raise ClockError("clock_ms moved backwards")
        return value

    def _live_ticket(self, ticket):
        if not isinstance(ticket, _Ticket) or ticket._owner is not self._token:
            raise InvalidTicket("foreign or non-ticket")
        if ticket._settled:
            raise InvalidTicket("ticket already settled")
        return ticket

    def _elapsed_or_settle(self, ticket, now):
        """Return elapsed, or settle + raise if the deadline is reached.

        The deadline boundary is inclusive: elapsed == deadline is out
        of budget, so no attempt may start at the deadline instant.
        """
        elapsed = now - ticket._started_ms
        if elapsed >= self._total_deadline_ms:
            ticket._settled = True
            raise BudgetExhausted("deadline", ticket._attempts_used, elapsed)
        ticket._last_seen_ms = now
        return elapsed

    # -- public API ----------------------------------------------------
    def start(self):
        """Issue the one-shot budget ticket; the deadline starts now.

        Callable exactly once per guard: a second call raises
        AlreadyStarted and changes no state, so a settled or exhausted
        budget can never be replaced by a fresh one on the same guard.
        A first call whose clock reading fails issues nothing and does
        not consume the single start.
        """
        with self._lock:
            if self._started:
                raise AlreadyStarted(
                    "start() already called on this guard; "
                    "one guard bounds one logical request")
            ticket = _Ticket(self._token, self._now())
            self._started = True
            return ticket

    def begin_attempt(self, ticket):
        """Consume one attempt, or settle + raise BudgetExhausted."""
        with self._lock:
            ticket = self._live_ticket(ticket)
            now = self._now(ticket)
            elapsed = self._elapsed_or_settle(ticket, now)
            if ticket._attempts_used >= self._max_attempts:
                ticket._settled = True
                raise BudgetExhausted(
                    "attempts", ticket._attempts_used, elapsed)
            ticket._attempts_used += 1
            return Attempt(
                ticket._attempts_used,
                self._max_attempts - ticket._attempts_used,
                self._total_deadline_ms - elapsed,
            )

    def check(self, ticket):
        """Remaining (attempts, ms) without consuming or settling early.

        At/past the deadline this settles and raises BudgetExhausted,
        exactly like begin_attempt: checking cannot keep a dead budget
        looking alive.
        """
        with self._lock:
            ticket = self._live_ticket(ticket)
            now = self._now(ticket)
            elapsed = self._elapsed_or_settle(ticket, now)
            return (self._max_attempts - ticket._attempts_used,
                    self._total_deadline_ms - elapsed)

    def succeed(self, ticket):
        """Settle as success; returns (attempts_used, elapsed_ms).

        A success reported at/past the deadline is exhaustion, not a
        clean exit.
        """
        with self._lock:
            ticket = self._live_ticket(ticket)
            now = self._now(ticket)
            elapsed = self._elapsed_or_settle(ticket, now)
            ticket._settled = True
            return (ticket._attempts_used, elapsed)

    def give_up(self, ticket):
        """Settle as abandoned before the deadline; same deadline rule."""
        with self._lock:
            ticket = self._live_ticket(ticket)
            now = self._now(ticket)
            elapsed = self._elapsed_or_settle(ticket, now)
            ticket._settled = True
            return (ticket._attempts_used, elapsed)

    # Deliberately no extend/reset/refund interface: neither the attempt
    # budget nor the deadline can be widened after start(), and a settled
    # ticket rejects every further operation with InvalidTicket.
