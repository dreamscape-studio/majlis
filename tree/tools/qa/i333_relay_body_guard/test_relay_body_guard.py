"""Tests for relay_body_guard (I-333). Run: python3 -m unittest -v"""

import asyncio
import unittest

from relay_body_guard import (
    BodyTooLarge,
    IncompleteBody,
    ReadDeadlineExceeded,
    RelayBodyGuard,
    RelayGuardConfig,
    RelayGuardError,
    read_body_limited,
    read_body_limited_async,
)


def guard(**overrides):
    cfg = RelayGuardConfig(
        max_body_bytes=10, burst=3, refill_per_second=1.0, chunk_bytes=4, **overrides
    )
    return RelayBodyGuard(cfg), cfg


class AdmissionTests(unittest.TestCase):
    def test_declared_within_cap_allowed(self):
        g, _ = guard()
        a = g.admit("peer-a", {"Content-Length": "10"}, now=0.0)
        self.assertTrue(a.allowed)
        self.assertEqual(a.declared_length, 10)

    def test_declared_over_cap_rejected_413_before_reading(self):
        g, _ = guard()
        a = g.admit("peer-a", {"content-length": "11"}, now=0.0)
        self.assertFalse(a.allowed)
        self.assertEqual((a.status, a.reason), (413, "declared_body_too_large"))

    def test_huge_declared_length_rejected_without_big_int(self):
        g, _ = guard()
        a = g.admit("peer-a", {"content-length": "9" * 100_000}, now=0.0)
        self.assertEqual(a.status, 413)

    def test_leading_zeros_ok(self):
        g, _ = guard()
        a = g.admit("peer-a", {"content-length": "0007"}, now=0.0)
        self.assertTrue(a.allowed)
        self.assertEqual(a.declared_length, 7)

    def test_invalid_lengths_rejected(self):
        for raw in ("", "-1", "+1", "1.0", "1e3", "1 0", "0x10", "١٢"):
            g, _ = guard()
            a = g.admit("peer-a", {"content-length": raw}, now=0.0)
            self.assertEqual(a.status, 400, raw)

    def test_duplicate_content_length_rejected_even_when_equal(self):
        g, _ = guard()
        a = g.admit(
            "peer-a",
            [("Content-Length", "5"), ("content-length", "5")],
            now=0.0,
        )
        self.assertEqual((a.status, a.reason), (400, "duplicate_content_length"))

    def test_chunked_allowed_without_declared_length(self):
        g, _ = guard()
        a = g.admit("peer-a", {"Transfer-Encoding": "Chunked"}, now=0.0)
        self.assertTrue(a.allowed)
        self.assertIsNone(a.declared_length)

    def test_content_length_with_chunked_rejected(self):
        g, _ = guard()
        a = g.admit(
            "peer-a",
            {"content-length": "5", "transfer-encoding": "chunked"},
            now=0.0,
        )
        self.assertEqual(a.status, 400)

    def test_unknown_transfer_encoding_rejected(self):
        g, _ = guard()
        a = g.admit("peer-a", {"transfer-encoding": "gzip"}, now=0.0)
        self.assertEqual(a.status, 501)

    def test_missing_framing_rejected_by_default(self):
        g, _ = guard()
        a = g.admit("peer-a", {}, now=0.0)
        self.assertEqual((a.status, a.reason), (411, "length_required"))

    def test_missing_framing_allowed_only_when_opted_out(self):
        g, _ = guard(require_framing=False)
        self.assertTrue(g.admit("peer-a", {}, now=0.0).allowed)

    def test_invalid_peer_key_rejected(self):
        g, _ = guard()
        for key in ("", "has space", "x" * 257, "a\nb"):
            self.assertEqual(g.admit(key, {"content-length": "1"}, now=0.0).status, 400)

    def test_zero_cap_admits_only_empty_body(self):
        g = RelayBodyGuard(RelayGuardConfig(max_body_bytes=0, burst=5))
        self.assertTrue(g.admit("p", {"content-length": "0"}, now=0.0).allowed)
        self.assertEqual(g.admit("p", {"content-length": "1"}, now=0.0).status, 413)


class RateLimitTests(unittest.TestCase):
    def test_burst_then_429_with_retry_after(self):
        g, _ = guard()
        for _ in range(3):
            self.assertTrue(g.admit("peer-a", {"content-length": "1"}, now=0.0).allowed)
        a = g.admit("peer-a", {"content-length": "1"}, now=0.0)
        self.assertEqual((a.status, a.reason), (429, "rate_limited"))
        self.assertAlmostEqual(a.retry_after_seconds, 1.0)

    def test_refill_over_time(self):
        g, _ = guard()
        for _ in range(3):
            g.admit("peer-a", {"content-length": "1"}, now=0.0)
        self.assertTrue(g.admit("peer-a", {"content-length": "1"}, now=1.0).allowed)

    def test_peers_are_independent(self):
        g, _ = guard()
        for _ in range(3):
            g.admit("peer-a", {"content-length": "1"}, now=0.0)
        self.assertTrue(g.admit("peer-b", {"content-length": "1"}, now=0.0).allowed)

    def test_oversized_requests_consume_tokens(self):
        # Rate limit runs first, so an oversized flood cannot bypass it.
        g, _ = guard()
        for _ in range(3):
            self.assertEqual(
                g.admit("peer-a", {"content-length": "999"}, now=0.0).status, 413
            )
        self.assertEqual(
            g.admit("peer-a", {"content-length": "999"}, now=0.0).status, 429
        )

    def test_clock_going_backwards_grants_no_refill(self):
        g, _ = guard()
        for _ in range(3):
            g.admit("peer-a", {"content-length": "1"}, now=100.0)
        self.assertEqual(g.admit("peer-a", {"content-length": "1"}, now=0.0).status, 429)

    def test_peer_table_full_fails_closed_then_evicts_full_buckets(self):
        g = RelayBodyGuard(
            RelayGuardConfig(
                max_body_bytes=10, burst=1, refill_per_second=1.0, max_tracked_peers=2
            )
        )
        self.assertTrue(g.admit("a", {"content-length": "1"}, now=0.0).allowed)
        self.assertTrue(g.admit("b", {"content-length": "1"}, now=0.0).allowed)
        # Both buckets empty: a new peer is refused, not silently unrated.
        self.assertEqual(g.admit("c", {"content-length": "1"}, now=0.0).status, 429)
        # After refill both buckets are full == new peers, so eviction
        # frees the table and c is admitted.
        self.assertTrue(g.admit("c", {"content-length": "1"}, now=2.0).allowed)


class ConfigTests(unittest.TestCase):
    def test_invalid_config_rejected(self):
        for kwargs in (
            {"max_body_bytes": -1},
            {"max_body_bytes": True},
            {"burst": 0},
            {"refill_per_second": 0},
            {"refill_per_second": float("inf")},
            {"chunk_bytes": 0},
            {"body_deadline_seconds": -1},
            {"require_framing": "yes"},
        ):
            with self.assertRaises(ValueError, msg=str(kwargs)):
                RelayGuardConfig(**kwargs)


class Reader:
    """Scripted read_chunk that records every requested size."""

    def __init__(self, data: bytes):
        self.data = data
        self.requests = []

    def __call__(self, n: int) -> bytes:
        self.requests.append(n)
        chunk, self.data = self.data[:n], self.data[n:]
        return chunk


class ReadBodyTests(unittest.TestCase):
    def test_exact_declared_body(self):
        _, cfg = guard()
        reader = Reader(b"0123456789")
        self.assertEqual(read_body_limited(reader, cfg, declared_length=10), b"0123456789")

    def test_never_requests_more_than_cap_plus_one_total(self):
        _, cfg = guard()
        reader = Reader(b"x" * 1_000_000)
        with self.assertRaises(BodyTooLarge):
            read_body_limited(reader, cfg)  # chunked/unframed path
        self.assertLessEqual(sum(reader.requests), cfg.max_body_bytes + 1)

    def test_lying_small_declared_length_cannot_overread(self):
        _, cfg = guard()
        reader = Reader(b"x" * 100)
        body = read_body_limited(reader, cfg, declared_length=3)
        self.assertEqual(body, b"xxx")
        self.assertEqual(sum(reader.requests), 3)

    def test_short_body_rejected(self):
        _, cfg = guard()
        with self.assertRaises(IncompleteBody):
            read_body_limited(Reader(b"abc"), cfg, declared_length=10)

    def test_empty_chunked_body_ok(self):
        _, cfg = guard()
        self.assertEqual(read_body_limited(Reader(b""), cfg), b"")

    def test_read_returning_more_than_requested_rejected(self):
        _, cfg = guard()
        with self.assertRaises(RelayGuardError):
            read_body_limited(lambda n: b"x" * (n + 1), cfg)

    def test_deadline_exceeded(self):
        _, cfg = guard(body_deadline_seconds=5.0)
        times = iter([0.0, 100.0])
        with self.assertRaises(ReadDeadlineExceeded):
            read_body_limited(Reader(b"abcd"), cfg, clock=lambda: next(times, 100.0))

    def test_async_reader_enforces_cap(self):
        _, cfg = guard()
        data = [b"x" * 100]

        async def read_chunk(n):
            chunk, data[0] = data[0][:n], data[0][n:]
            return chunk

        with self.assertRaises(BodyTooLarge):
            asyncio.run(read_body_limited_async(read_chunk, cfg))

    def test_async_reader_exact_body(self):
        _, cfg = guard()
        data = [b"hello"]

        async def read_chunk(n):
            chunk, data[0] = data[0][:n], data[0][n:]
            return chunk

        body = asyncio.run(read_body_limited_async(read_chunk, cfg, declared_length=5))
        self.assertEqual(body, b"hello")


if __name__ == "__main__":
    unittest.main()
