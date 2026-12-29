#!/usr/bin/env python3
"""I-250 — request timeout / retry bounds guard from a JSON policy.

Pure stdlib, no network, no wall clock: elapsed time is injected.
Fail-closed: unknown/missing keys, non-integer or out-of-bound values
are rejected; a retry is allowed only when the status is retryable,
attempts remain, and the backoff plus one connect fits the total
budget. The guard never extends a deadline.
"""
import json
import sys

_FIELDS = {
    "connect_timeout_ms", "read_timeout_ms", "total_timeout_ms",
    "max_retries", "retry_backoff_ms", "max_backoff_ms",
    "retryable_statuses",
}
_MAX_RETRIES_CAP = 10
_MAX_TIMEOUT_MS = 600_000


class PolicyError(ValueError):
    pass


def _pos_int(policy, key, cap=_MAX_TIMEOUT_MS):
    value = policy[key]
    if isinstance(value, bool) or not isinstance(value, int):
        raise PolicyError(f"{key} must be an integer")
    if value <= 0 or value > cap:
        raise PolicyError(f"{key} must be in 1..{cap}")
    return value


class RequestTimeoutGuard:
    def __init__(self, policy):
        if not isinstance(policy, dict):
            raise PolicyError("policy must be a JSON object")
        non_string = [k for k in policy if not isinstance(k, str)]
        if non_string:
            raise PolicyError(
                "policy keys must be strings: "
                + ", ".join(sorted(repr(k) for k in non_string)))
        unknown = set(policy) - _FIELDS
        missing = _FIELDS - set(policy)
        if unknown:
            raise PolicyError(f"unknown policy keys: {sorted(unknown)}")
        if missing:
            raise PolicyError(f"missing policy keys: {sorted(missing)}")
        self.connect_ms = _pos_int(policy, "connect_timeout_ms")
        self.read_ms = _pos_int(policy, "read_timeout_ms")
        self.total_ms = _pos_int(policy, "total_timeout_ms")
        self.backoff_ms = _pos_int(policy, "retry_backoff_ms")
        self.max_backoff_ms = _pos_int(policy, "max_backoff_ms")
        retries = policy["max_retries"]
        if isinstance(retries, bool) or not isinstance(retries, int):
            raise PolicyError("max_retries must be an integer")
        if retries < 0 or retries > _MAX_RETRIES_CAP:
            raise PolicyError(f"max_retries must be in 0..{_MAX_RETRIES_CAP}")
        self.max_retries = retries
        statuses = policy["retryable_statuses"]
        if not isinstance(statuses, list) or not statuses:
            raise PolicyError("retryable_statuses must be a non-empty list")
        for s in statuses:
            if isinstance(s, bool) or not isinstance(s, int) or not 100 <= s <= 599:
                raise PolicyError("retryable_statuses must be HTTP status ints")
        if len(set(statuses)) != len(statuses):
            raise PolicyError("retryable_statuses must be unique")
        self.retryable_statuses = frozenset(statuses)
        if self.connect_ms > self.total_ms:
            raise PolicyError("connect_timeout_ms exceeds total_timeout_ms")
        if self.read_ms > self.total_ms:
            raise PolicyError("read_timeout_ms exceeds total_timeout_ms")
        if self.backoff_ms > self.max_backoff_ms:
            raise PolicyError("retry_backoff_ms exceeds max_backoff_ms")
        if self.max_backoff_ms > self.total_ms:
            raise PolicyError("max_backoff_ms exceeds total_timeout_ms")

    @classmethod
    def from_json(cls, text):
        def no_duplicates(pairs):
            obj = {}
            for key, value in pairs:
                if key in obj:
                    raise PolicyError(f"duplicate policy key: {key}")
                obj[key] = value
            return obj

        try:
            policy = json.loads(text, object_pairs_hook=no_duplicates)
        except PolicyError:
            raise
        except (ValueError, TypeError, RecursionError) as exc:
            raise PolicyError(f"invalid JSON: {exc}") from exc
        return cls(policy)

    def attempt_deadline_ms(self, elapsed_ms):
        """Per-attempt budget left; 0 when the total budget is spent."""
        if isinstance(elapsed_ms, bool) or not isinstance(elapsed_ms, int) or elapsed_ms < 0:
            raise PolicyError("elapsed_ms must be a non-negative integer")
        return max(0, min(self.connect_ms + self.read_ms, self.total_ms - elapsed_ms))

    def plan_retry(self, attempt, elapsed_ms, status):
        """Decide the next retry. attempt = retries already used (0-based count).

        Returns {"retry": bool, "delay_ms": int, "reason": str}.
        Fail-closed: any doubt stops retrying.
        """
        if isinstance(attempt, bool) or not isinstance(attempt, int) or attempt < 0:
            raise PolicyError("attempt must be a non-negative integer")
        if isinstance(elapsed_ms, bool) or not isinstance(elapsed_ms, int) or elapsed_ms < 0:
            raise PolicyError("elapsed_ms must be a non-negative integer")
        if status is not None and (isinstance(status, bool)
                                   or not isinstance(status, int)
                                   or not 100 <= status <= 599):
            raise PolicyError("status must be an HTTP status int or None")
        if status is not None and status not in self.retryable_statuses:
            return {"retry": False, "delay_ms": 0, "reason": "status_not_retryable"}
        if attempt >= self.max_retries:
            return {"retry": False, "delay_ms": 0, "reason": "retries_exhausted"}
        delay = min(self.backoff_ms * (2 ** attempt), self.max_backoff_ms)
        if elapsed_ms + delay + self.connect_ms > self.total_ms:
            return {"retry": False, "delay_ms": 0, "reason": "total_budget_exceeded"}
        return {"retry": True, "delay_ms": delay, "reason": "ok"}


def main(argv):
    if len(argv) != 2:
        print(json.dumps({"ok": False, "error": "usage: request_timeout_guard.py POLICY.json"}))
        return 2
    try:
        with open(argv[1], encoding="utf-8") as fh:
            guard = RequestTimeoutGuard.from_json(fh.read())
    except (OSError, PolicyError, UnicodeDecodeError, RecursionError) as exc:
        print(json.dumps({"ok": False, "error": str(exc)}))
        return 1
    print(json.dumps({
        "ok": True,
        "connect_timeout_ms": guard.connect_ms,
        "read_timeout_ms": guard.read_ms,
        "total_timeout_ms": guard.total_ms,
        "max_retries": guard.max_retries,
        "retryable_statuses": sorted(guard.retryable_statuses),
    }))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
