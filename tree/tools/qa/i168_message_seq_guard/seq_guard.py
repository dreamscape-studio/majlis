#!/usr/bin/env python3
"""I-168 message seq guard (Majlis / DreamScape Studio).

Verifies a sequence of message ``seq`` values never regresses, contains no
duplicates, and reports every gap explicitly. Standard library only, no
network. Fails closed: unreadable or malformed input is an error (exit 2),
never a silent pass.

Input formats (auto-detected per file):
  - JSON array of integers:            [101, 102, 103]
  - JSON array of objects with seq:    [{"seq": 101}, {"seq": 102}]
  - JSON object with a messages list:  {"messages": [{"seq": 101}, ...]}
  - JSON Lines, one integer or {"seq": n} object per line.

Exit codes: 0 = clean, 1 = sequence issues found, 2 = input unreadable/invalid.
"""
from __future__ import annotations

import json
import sys
from dataclasses import dataclass


@dataclass(frozen=True)
class Issue:
    code: str
    index: int
    detail: str

    def __str__(self) -> str:
        return f"{self.code} index={self.index} {self.detail}"


class InputError(Exception):
    """Raised when input cannot be read or parsed (fail closed, exit 2)."""


def _no_duplicate_keys(pairs):
    obj = {}
    for key, value in pairs:
        if key in obj:
            # Never echo input keys/values: output may go to logs (R2).
            raise InputError("duplicate JSON key")
        obj[key] = value
    return obj


def _reject_constant(name):
    raise InputError("non-finite JSON constant")


def _loads(text: str):
    try:
        return json.loads(
            text,
            object_pairs_hook=_no_duplicate_keys,
            parse_constant=_reject_constant,
        )
    except RecursionError:
        # Deeply nested JSON is invalid input (exit 2), not a crash (R3).
        raise InputError("JSON nesting too deep") from None


def _extract(item, index: int) -> int:
    if isinstance(item, dict):
        if "seq" not in item:
            raise InputError(f"index {index}: object without 'seq'")
        item = item["seq"]
    if isinstance(item, bool) or not isinstance(item, int):
        # Index and type only; never echo the input value (R2).
        raise InputError(
            f"index {index}: seq is not an integer "
            f"(type={type(item).__name__})")
    if item < 0:
        raise InputError(f"index {index}: seq is negative")
    return item


def parse_seqs(text: str) -> list[int]:
    text = text.strip()
    if not text:
        raise InputError("empty input: no seq values")
    try:
        data = _loads(text)
    except InputError:
        raise
    except (json.JSONDecodeError, ValueError):
        data = None
    if data is not None:
        if isinstance(data, dict):
            messages = data.get("messages")
            if not isinstance(messages, list):
                raise InputError("JSON object without a 'messages' list")
            data = messages
        if not isinstance(data, list):
            raise InputError("top-level JSON is not a list")
        if not data:
            raise InputError("empty input: no seq values")
        return [_extract(item, i) for i, item in enumerate(data)]
    # JSON Lines fallback.
    seqs = []
    for lineno, line in enumerate(text.splitlines()):
        line = line.strip()
        if not line:
            continue
        try:
            item = _loads(line)
        except InputError:
            raise
        except (json.JSONDecodeError, ValueError) as exc:
            raise InputError(f"line {lineno + 1}: invalid JSON") from exc
        seqs.append(_extract(item, len(seqs)))
    if not seqs:
        raise InputError("empty input: no seq values")
    return seqs


def check_seqs(seqs: list[int]) -> list[Issue]:
    """Return every regression, duplicate and gap, in order. Never raises."""
    issues: list[Issue] = []
    seen: dict[int, int] = {}
    previous: int | None = None
    for index, seq in enumerate(seqs):
        if seq in seen:
            issues.append(
                Issue("DUPLICATE_SEQ", index,
                      f"seq={seq} first_seen_index={seen[seq]}")
            )
        elif previous is not None and seq < previous:
            issues.append(
                Issue("SEQ_REGRESSION", index,
                      f"seq={seq} previous={previous}")
            )
        elif previous is not None and seq > previous + 1:
            # Arithmetic only: a huge gap must not allocate a list (R1).
            issues.append(
                Issue("SEQ_GAP", index,
                      f"after={previous} before={seq} "
                      f"missing_count={seq - previous - 1} "
                      f"missing_first={previous + 1} "
                      f"missing_last={seq - 1}")
            )
        seen.setdefault(seq, index)
        previous = seq
    return issues


def check_text(text: str) -> list[Issue]:
    return check_seqs(parse_seqs(text))


def main(argv: list[str]) -> int:
    if not argv:
        print("usage: seq_guard.py FILE [FILE ...]", file=sys.stderr)
        return 2
    status = 0
    for path in argv:
        try:
            with open(path, encoding="utf-8") as handle:
                text = handle.read()
        except (OSError, UnicodeDecodeError) as exc:
            print(f"UNREADABLE {path}: {exc}")
            status = 2
            continue
        try:
            seqs = parse_seqs(text)
        except InputError as exc:
            print(f"INVALID_INPUT {path}: {exc}")
            status = 2
            continue
        issues = check_seqs(seqs)
        for issue in issues:
            print(f"{path}: {issue}")
        if issues and status == 0:
            status = 1
        if not issues:
            print(f"{path}: OK count={len(seqs)} "
                  f"first={seqs[0]} last={seqs[-1]}")
    return status


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
