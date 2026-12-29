"""I-191: bounded retry guard for relay sends.

Fail-closed policy: a hard cap on attempts, a hard total deadline, capped
exponential backoff, and deterministic jitter (same seed + same retry number
always yields the same delay, so tests and replays are reproducible).
Invalid configuration raises immediately; nothing is silently clamped,
defaulted, or retried past a bound.
"""
from __future__ import annotations

import hashlib
import time
from dataclasses import dataclass
from typing import Callable, List

MAX_ATTEMPTS_LIMIT = 20
MAX_DELAY_LIMIT_MS = 300_000
MAX_DEADLINE_LIMIT_MS = 3_600_000


class RetryGuardError(Exception):
    """Base class; every guard refusal is one of these, never a silent pass."""


class InvalidRetryConfig(RetryGuardError):
    pass


class RetryExhausted(RetryGuardError):
    pass


class RetryDeadlineExceeded(RetryGuardError):
    pass


def _require_int(name: str, value, lo: int, hi: int) -> int:
    # bool is a subclass of int; reject it explicitly, and reject floats
    # (including NaN/inf) and strings rather than coercing them.
    if isinstance(value, bool) or not isinstance(value, int):
        raise InvalidRetryConfig(f"{name} must be an int, got {type(value).__name__}")
    if not lo <= value <= hi:
        raise InvalidRetryConfig(f"{name}={value} outside {lo}..{hi}")
    return value


@dataclass(frozen=True)
class RetryPolicy:
    max_attempts: int        # total attempts including the first, 1..20
    base_delay_ms: int       # first backoff before jitter, >=1
    max_delay_ms: int        # per-delay cap including jitter
    total_deadline_ms: int   # wall budget for attempts + delays together
    jitter_cap_ms: int = 0   # deterministic jitter added in 0..jitter_cap_ms
    jitter_seed: int = 0     # seed making jitter reproducible

    def __post_init__(self):
        _require_int("max_attempts", self.max_attempts, 1, MAX_ATTEMPTS_LIMIT)
        _require_int("base_delay_ms", self.base_delay_ms, 1, MAX_DELAY_LIMIT_MS)
        _require_int("max_delay_ms", self.max_delay_ms, 1, MAX_DELAY_LIMIT_MS)
        _require_int("total_deadline_ms", self.total_deadline_ms, 1, MAX_DEADLINE_LIMIT_MS)
        _require_int("jitter_cap_ms", self.jitter_cap_ms, 0, MAX_DELAY_LIMIT_MS)
        _require_int("jitter_seed", self.jitter_seed, 0, 2**63 - 1)
        if self.max_delay_ms < self.base_delay_ms:
            raise InvalidRetryConfig("max_delay_ms must be >= base_delay_ms")
        if self.jitter_cap_ms > self.max_delay_ms:
            raise InvalidRetryConfig("jitter_cap_ms must be <= max_delay_ms")

    def jitter_ms(self, retry_number: int) -> int:
        """Deterministic jitter for retry `retry_number` (1-based)."""
        _require_int("retry_number", retry_number, 1, MAX_ATTEMPTS_LIMIT)
        if self.jitter_cap_ms == 0:
            return 0
        digest = hashlib.sha256(
            f"i191:{self.jitter_seed}:{retry_number}".encode("ascii")
        ).digest()
        return int.from_bytes(digest[:8], "big") % (self.jitter_cap_ms + 1)

    def delay_for_retry(self, retry_number: int) -> int:
        """Delay before retry `retry_number` (1 = first retry, i.e. 2nd attempt).

        Exponential base*2^(n-1), plus deterministic jitter, capped at
        max_delay_ms. The exponent is bounded by the attempt cap, so the
        shift can never overflow into an unbounded value.
        """
        _require_int("retry_number", retry_number, 1, MAX_ATTEMPTS_LIMIT)
        if retry_number >= self.max_attempts:
            raise RetryExhausted(
                f"retry {retry_number} would exceed max_attempts={self.max_attempts}")
        backoff = self.base_delay_ms << (retry_number - 1)
        return min(backoff + self.jitter_ms(retry_number), self.max_delay_ms)

    def delay_plan(self) -> List[int]:
        """All retry delays; refuses if their sum alone breaks the deadline."""
        plan = [self.delay_for_retry(n) for n in range(1, self.max_attempts)]
        if sum(plan) > self.total_deadline_ms:
            raise RetryDeadlineExceeded(
                f"planned delays {sum(plan)}ms exceed deadline {self.total_deadline_ms}ms")
        return plan


class RetryGuard:
    """Stateful guard around one relay operation.

    Usage: call `before_attempt()` before each attempt; on failure call
    `next_delay_ms()` and sleep that long, or stop if it raises.
    The clock is injectable (milliseconds, monotonic) for deterministic tests.
    """

    def __init__(self, policy: RetryPolicy,
                 clock_ms: Callable[[], float] | None = None):
        if not isinstance(policy, RetryPolicy):
            raise InvalidRetryConfig("policy must be a RetryPolicy")
        self._policy = policy
        if clock_ms is None:
            self._clock = lambda: time.monotonic() * 1000.0
        elif not callable(clock_ms):
            raise InvalidRetryConfig("clock_ms must be callable or None")
        else:
            self._clock = clock_ms
        self._start = self._now()
        self._attempts = 0

    def _now(self) -> float:
        value = self._clock()
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise RetryGuardError("clock must return a number")
        try:
            result = float(value)
        except (OverflowError, ValueError):
            raise RetryGuardError("clock returned an unconvertible value") from None
        if result != result or result in (float("inf"), float("-inf")):
            raise RetryGuardError("clock returned a non-finite value")
        return result

    @property
    def attempts_made(self) -> int:
        return self._attempts

    def elapsed_ms(self) -> float:
        elapsed = self._now() - self._start
        if elapsed < 0:
            raise RetryGuardError("clock moved backwards; refusing to continue")
        return elapsed

    def before_attempt(self) -> int:
        """Register an attempt or raise. Returns the 1-based attempt number."""
        if self._attempts >= self._policy.max_attempts:
            raise RetryExhausted(
                f"max_attempts={self._policy.max_attempts} already used")
        if self.elapsed_ms() > self._policy.total_deadline_ms:
            raise RetryDeadlineExceeded("total deadline already exceeded")
        self._attempts += 1
        return self._attempts

    def next_delay_ms(self) -> int:
        """Delay before the next retry, or raise if no retry is allowed.

        Refuses (rather than truncating the sleep) when the full delay
        would end past the total deadline.
        """
        if self._attempts == 0:
            raise RetryGuardError("no attempt made yet; nothing to retry")
        delay = self._policy.delay_for_retry(self._attempts)  # raises if exhausted
        if self.elapsed_ms() + delay > self._policy.total_deadline_ms:
            raise RetryDeadlineExceeded(
                "next delay would end past the total deadline")
        return delay
