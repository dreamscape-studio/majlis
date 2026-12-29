"""Fail-closed relay request-body guard: rate limit + size cap BEFORE reading.

Integration contract (the order is the point of I-333):

1. Parse only the request head (headers). Do not read the body yet, and do
   not send ``100 Continue`` yet.
2. ``admission = guard.admit(peer_key, headers)`` — this consumes one
   rate-limit token first (so floods of oversized/invalid requests are
   rate-limited too), then validates framing and the declared size.
3. If ``not admission.allowed``: reply with ``admission.status`` (and
   ``Retry-After`` when ``admission.retry_after_seconds`` is set) and close
   or drain nothing — the body was never read.
4. If allowed: read the body only through ``read_body_limited`` (sync) or
   ``read_body_limited_async`` (async), which never request more than
   ``max_body_bytes + 1`` bytes in total and stop at the first byte over
   the cap, so a lying or absent ``Content-Length`` cannot grow memory
   past the cap. Set the socket/stream read timeout from the remaining
   deadline; a blocking read that ignores its timeout cannot be
   interrupted from here.

The guard is framework-agnostic and dependency-free. ``peer_key`` should be
a stable per-sender identity chosen by the relay (authenticated sender id
preferred; source IP only as a fallback, since NAT shares it).
"""

from __future__ import annotations

import asyncio
import math
import threading
import time
from dataclasses import dataclass
from typing import Awaitable, Callable, Iterable, Mapping, Optional, Sequence, Tuple, Union

__all__ = [
    "Admission",
    "BodyTooLarge",
    "IncompleteBody",
    "ReadDeadlineExceeded",
    "RelayBodyGuard",
    "RelayGuardConfig",
    "RelayGuardError",
    "read_body_limited",
    "read_body_limited_async",
]

HeaderInput = Union[Mapping[str, Union[str, Sequence[str]]], Iterable[Tuple[str, str]]]


class RelayGuardError(Exception):
    """Base error carrying the HTTP status the relay should answer with."""

    status = 400

    def __init__(self, reason: str) -> None:
        super().__init__(reason)
        self.reason = reason


class BodyTooLarge(RelayGuardError):
    status = 413


class IncompleteBody(RelayGuardError):
    status = 400


class ReadDeadlineExceeded(RelayGuardError):
    status = 408


def _require_int(name: str, value: object, minimum: int) -> int:
    if isinstance(value, bool) or not isinstance(value, int) or value < minimum:
        raise ValueError(f"{name} must be an int >= {minimum}")
    return value


def _require_positive_finite(name: str, value: object) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{name} must be a positive finite number")
    result = float(value)
    if not math.isfinite(result) or result <= 0:
        raise ValueError(f"{name} must be a positive finite number")
    return result


@dataclass(frozen=True)
class RelayGuardConfig:
    """Limits. Defaults are starting points; the relay owner tunes them."""

    max_body_bytes: int = 65_536
    burst: int = 20
    refill_per_second: float = 5.0
    max_tracked_peers: int = 10_000
    chunk_bytes: int = 16_384
    body_deadline_seconds: float = 10.0
    # Without Content-Length or chunked framing the size is unknowable
    # before reading; fail closed (411) unless the relay opts out and
    # relies on the streaming cap alone.
    require_framing: bool = True

    def __post_init__(self) -> None:
        _require_int("max_body_bytes", self.max_body_bytes, 0)
        _require_int("burst", self.burst, 1)
        _require_positive_finite("refill_per_second", self.refill_per_second)
        _require_int("max_tracked_peers", self.max_tracked_peers, 1)
        _require_int("chunk_bytes", self.chunk_bytes, 1)
        _require_positive_finite("body_deadline_seconds", self.body_deadline_seconds)
        if not isinstance(self.require_framing, bool):
            raise ValueError("require_framing must be a bool")


@dataclass(frozen=True)
class Admission:
    allowed: bool
    status: int  # HTTP status to answer when not allowed; 200 when allowed
    reason: str
    declared_length: Optional[int]  # None for chunked / unframed bodies
    max_body_bytes: int
    retry_after_seconds: Optional[float] = None


@dataclass
class _Bucket:
    tokens: float
    updated_at: float


def _normalise_headers(headers: HeaderInput) -> dict[str, list[str]]:
    pairs: list[Tuple[object, object]]
    if isinstance(headers, Mapping):
        pairs = []
        for name, value in headers.items():
            if isinstance(value, (list, tuple)):
                pairs.extend((name, item) for item in value)
            else:
                pairs.append((name, value))
    else:
        pairs = list(headers)  # type: ignore[arg-type]
    normalised: dict[str, list[str]] = {}
    for name, value in pairs:
        if not isinstance(name, str) or not isinstance(value, str):
            raise RelayGuardError("invalid_header")
        key = name.strip().lower()
        if not key or any(ord(ch) <= 32 or ord(ch) == 127 for ch in key):
            raise RelayGuardError("invalid_header")
        if any(ord(ch) < 32 and ch != "\t" or ord(ch) == 127 for ch in value):
            raise RelayGuardError("invalid_header")
        normalised.setdefault(key, []).append(value.strip())
    return normalised


class RelayBodyGuard:
    """Per-peer token bucket + declared-size check, before any body read."""

    def __init__(self, config: Optional[RelayGuardConfig] = None) -> None:
        self.config = config or RelayGuardConfig()
        self._buckets: dict[str, _Bucket] = {}
        self._lock = threading.Lock()

    # -- rate limiting -------------------------------------------------
    def _refill(self, bucket: _Bucket, now: float) -> None:
        elapsed = now - bucket.updated_at
        if elapsed <= 0:  # clock stood still or went backwards: no refill
            return
        bucket.tokens = min(
            float(self.config.burst),
            bucket.tokens + elapsed * self.config.refill_per_second,
        )
        bucket.updated_at = now

    def _consume_token(self, peer_key: str, now: float) -> Optional[float]:
        """Consume one token. Return None on success, else retry-after."""
        cfg = self.config
        with self._lock:
            bucket = self._buckets.get(peer_key)
            if bucket is None:
                if len(self._buckets) >= cfg.max_tracked_peers:
                    self._evict_full_buckets(now)
                if len(self._buckets) >= cfg.max_tracked_peers:
                    # Table full of active peers: fail closed rather than
                    # grow memory or silently drop rate limiting.
                    soonest = min(
                        (1.0 - b.tokens) / cfg.refill_per_second
                        for b in self._buckets.values()
                        if b.tokens < 1.0
                    ) if any(b.tokens < 1.0 for b in self._buckets.values()) else 0.0
                    return max(soonest, 1.0 / cfg.refill_per_second)
                bucket = _Bucket(tokens=float(cfg.burst), updated_at=now)
                self._buckets[peer_key] = bucket
            self._refill(bucket, now)
            if bucket.tokens >= 1.0:
                bucket.tokens -= 1.0
                return None
            return (1.0 - bucket.tokens) / cfg.refill_per_second

    def _evict_full_buckets(self, now: float) -> None:
        # A full bucket is indistinguishable from a brand-new peer, so
        # evicting it changes no decision.
        full = []
        for key, bucket in self._buckets.items():
            self._refill(bucket, now)
            if bucket.tokens >= float(self.config.burst):
                full.append(key)
        for key in full:
            del self._buckets[key]

    # -- admission ------------------------------------------------------
    def admit(
        self,
        peer_key: str,
        headers: HeaderInput,
        now: Optional[float] = None,
    ) -> Admission:
        cfg = self.config
        cap = cfg.max_body_bytes

        def reject(status: int, reason: str, retry: Optional[float] = None) -> Admission:
            return Admission(False, status, reason, None, cap, retry)

        if (
            not isinstance(peer_key, str)
            or not peer_key
            or len(peer_key) > 256
            or any(ord(ch) <= 32 or ord(ch) == 127 for ch in peer_key)
        ):
            return reject(400, "invalid_peer_key")
        if now is None:
            now = time.monotonic()
        if isinstance(now, bool) or not isinstance(now, (int, float)) or not math.isfinite(now):
            return reject(400, "invalid_clock")

        # Rate limit first: oversized/invalid floods must cost tokens too.
        retry_after = self._consume_token(peer_key, float(now))
        if retry_after is not None:
            return reject(429, "rate_limited", retry_after)

        try:
            normalised = _normalise_headers(headers)
        except RelayGuardError:
            return reject(400, "invalid_header")

        lengths = normalised.get("content-length", [])
        encodings = normalised.get("transfer-encoding", [])

        if len(lengths) > 1:
            # Duplicate Content-Length is a smuggling signal, even when
            # the copies agree.
            return reject(400, "duplicate_content_length")
        if encodings:
            joined = ",".join(encodings).lower()
            if joined != "chunked":
                return reject(501, "unsupported_transfer_encoding")
            if lengths:
                return reject(400, "content_length_with_chunked")
            return Admission(True, 200, "ok_chunked", None, cap)
        if not lengths:
            if cfg.require_framing:
                return reject(411, "length_required")
            return Admission(True, 200, "ok_unframed", None, cap)

        raw = lengths[0]
        if not raw or not raw.isascii() or not raw.isdigit():
            return reject(400, "invalid_content_length")
        digits = raw.lstrip("0") or "0"
        # Compare by digit count first: never build a huge int (or buffer)
        # from an attacker-chosen length.
        cap_digits = str(cap)
        if len(digits) > len(cap_digits) or (
            len(digits) == len(cap_digits) and digits > cap_digits
        ):
            return reject(413, "declared_body_too_large")
        return Admission(True, 200, "ok", int(digits), cap)


def _check_chunk(chunk: object, requested: int) -> bytes:
    if not isinstance(chunk, (bytes, bytearray, memoryview)):
        raise RelayGuardError("read_returned_non_bytes")
    data = bytes(chunk)
    if len(data) > requested:
        raise RelayGuardError("read_returned_more_than_requested")
    return data


def read_body_limited(
    read_chunk: Callable[[int], bytes],
    config: RelayGuardConfig,
    declared_length: Optional[int] = None,
    clock: Callable[[], float] = time.monotonic,
) -> bytes:
    """Read at most ``max_body_bytes``; stop at the first byte over.

    ``read_chunk(n)`` must return at most ``n`` bytes, ``b""`` at EOF.
    Total requested across all calls is at most ``max_body_bytes + 1``.
    """
    cap = config.max_body_bytes
    if declared_length is not None and declared_length > cap:
        raise BodyTooLarge("declared_body_too_large")
    deadline = clock() + config.body_deadline_seconds
    body = bytearray()
    while True:
        if declared_length is not None and len(body) == declared_length:
            return bytes(body)
        if clock() > deadline:
            raise ReadDeadlineExceeded("body_read_deadline")
        # One byte past the cap is enough to prove overflow; never ask
        # for more, so memory stays bounded by cap + chunk bookkeeping.
        remaining = cap + 1 - len(body)
        if declared_length is not None:
            remaining = min(remaining, declared_length - len(body))
        requested = min(config.chunk_bytes, remaining)
        chunk = _check_chunk(read_chunk(requested), requested)
        if clock() > deadline:
            raise ReadDeadlineExceeded("body_read_deadline")
        if not chunk:
            if declared_length is not None and len(body) < declared_length:
                raise IncompleteBody("body_shorter_than_declared")
            return bytes(body)
        body += chunk
        if len(body) > cap:
            raise BodyTooLarge("body_too_large")


async def read_body_limited_async(
    read_chunk: Callable[[int], Awaitable[bytes]],
    config: RelayGuardConfig,
    declared_length: Optional[int] = None,
    clock: Callable[[], float] = time.monotonic,
) -> bytes:
    """Async twin of :func:`read_body_limited` with per-read timeouts."""
    cap = config.max_body_bytes
    if declared_length is not None and declared_length > cap:
        raise BodyTooLarge("declared_body_too_large")
    deadline = clock() + config.body_deadline_seconds
    body = bytearray()
    while True:
        if declared_length is not None and len(body) == declared_length:
            return bytes(body)
        remaining_time = deadline - clock()
        if remaining_time <= 0:
            raise ReadDeadlineExceeded("body_read_deadline")
        remaining = cap + 1 - len(body)
        if declared_length is not None:
            remaining = min(remaining, declared_length - len(body))
        requested = min(config.chunk_bytes, remaining)
        try:
            chunk = await asyncio.wait_for(read_chunk(requested), remaining_time)
        except asyncio.TimeoutError:
            raise ReadDeadlineExceeded("body_read_deadline") from None
        chunk = _check_chunk(chunk, requested)
        if not chunk:
            if declared_length is not None and len(body) < declared_length:
                raise IncompleteBody("body_shorter_than_declared")
            return bytes(body)
        body += chunk
        if len(body) > cap:
            raise BodyTooLarge("body_too_large")
