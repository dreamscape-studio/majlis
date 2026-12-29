#!/usr/bin/env python3
"""I-456: Majlis read-receipt opt-out guard (QA, stdlib only, read-only).

Input: a JSON snapshot of what every surface exposes about read receipts.

    {
      "users": {"u1": {"read_receipts": "opt_out"},
                "u2": {"read_receipts": "opt_in"}},
      "surfaces": [
        {"surface": "message_list",
         "receipts": [{"reader_id": "u2", "message_id": "m1",
                       "read_at": "2026-12-28T10:00:00Z"}],
         "counted_reader_ids": ["u2"]},
        ... one entry per canonical surface ...
      ]
    }

Canonical surfaces (all required, so "every surface" is checked, not
assumed): message_list, message_detail, push_notification,
email_digest, api_response, websocket_event.

Fail-closed rules (closed violation codes):
  OPT_OUT_LEAK        a receipt for an opt_out reader on any surface
  OPT_OUT_COUNT_LEAK  an opt_out reader inside counted_reader_ids
                      (aggregate read counts must not include them)
  UNKNOWN_READER      a receipt/count naming a reader not in users
  UNKNOWN_SURFACE     a surface outside the canonical set
  MISSING_SURFACE     a canonical surface absent from the snapshot
  DUPLICATE_SURFACE   the same surface listed twice
  INVALID_OPT_VALUE   read_receipts not exactly "opt_in"/"opt_out"
                      (booleans, "false", null, ... never coerce)
  PLACEHOLDER_READER  reader/user id is a placeholder (tbd, todo, ...)
  DUPLICATE_COUNTED_READER  same reader twice in counted_reader_ids
  SECRET_LITERAL_PRESENT  a secret literal (Bearer/sk-/ghp_/...) in any
                      string value; the value itself is never printed
  MALFORMED_RECEIPT   receipt not an object / missing reader_id /
                      message_id / read_at, non-string ids, or read_at
                      not a timezone-aware ISO-8601 timestamp
  MALFORMED_INPUT     top level / users / surfaces of the wrong shape,
                      duplicate JSON keys, extra unknown top keys

Exit codes: 0 clean, 1 violations, 2 error (unreadable / not JSON /
no argument). An error is never a pass.
"""
import json
import re
import sys
from datetime import datetime

PLACEHOLDER_IDS = {
    "tbd", "todo", "placeholder", "xxx", "xx", "x", "test", "example",
    "none", "null", "na", "n/a", "dummy", "unknown", "fixme", "lorem",
}
_SECRET = re.compile(
    r"(?i)\bBearer\s+\S+|\bsk-[A-Za-z0-9_-]{8,}|\bgh[pousr]_[A-Za-z0-9]{8,}"
    r"|\bgithub_pat_[A-Za-z0-9_]{8,}|\bAKIA[0-9A-Z]{16}\b"
    r"|\bxox[baprs]-[A-Za-z0-9-]{8,}|-----BEGIN [A-Z ]*PRIVATE KEY-----")


def _is_placeholder(value):
    norm = value.strip().strip("\u200b\u200c\u200d\ufeff").lower()
    if norm in PLACEHOLDER_IDS or not norm:
        return True
    return any(seg in PLACEHOLDER_IDS
               for seg in re.split(r"[^a-z0-9/]+", norm) if seg)


def _has_secret(value):
    if isinstance(value, str):
        return bool(_SECRET.search(value))
    if isinstance(value, dict):
        return any(_has_secret(k) or _has_secret(v)
                   for k, v in value.items())
    if isinstance(value, list):
        return any(_has_secret(v) for v in value)
    return False


def _valid_read_at(value):
    if "T" not in value:
        return False
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return False
    return parsed.tzinfo is not None


SURFACES = (
    "message_list",
    "message_detail",
    "push_notification",
    "email_digest",
    "api_response",
    "websocket_event",
)


class DuplicateKey(Exception):
    pass


def _no_dupes(pairs):
    obj = {}
    for k, v in pairs:
        if k in obj:
            raise DuplicateKey(k)
        obj[k] = v
    return obj


def check(data):
    """Return a sorted list of violation codes (empty == clean)."""
    codes = []
    if not isinstance(data, dict) or set(data) != {"users", "surfaces"}:
        return ["MALFORMED_INPUT"]
    users, surfaces = data["users"], data["surfaces"]
    if not isinstance(users, dict) or not isinstance(surfaces, list):
        return ["MALFORMED_INPUT"]
    if _has_secret(data):
        codes.append("SECRET_LITERAL_PRESENT")

    opt = {}
    for uid, rec in users.items():
        if not isinstance(uid, str) or not uid or not isinstance(rec, dict) \
                or set(rec) != {"read_receipts"}:
            codes.append("MALFORMED_INPUT")
            continue
        if _is_placeholder(uid) or uid != uid.strip():
            codes.append("PLACEHOLDER_READER")
            continue
        if rec["read_receipts"] not in ("opt_in", "opt_out"):
            codes.append("INVALID_OPT_VALUE")
            continue
        opt[uid] = rec["read_receipts"]

    seen = []
    for entry in surfaces:
        if not isinstance(entry, dict) \
                or not set(entry) <= {"surface", "receipts",
                                      "counted_reader_ids"} \
                or "surface" not in entry:
            codes.append("MALFORMED_INPUT")
            continue
        name = entry["surface"]
        if name not in SURFACES:
            codes.append("UNKNOWN_SURFACE")
            continue
        if name in seen:
            codes.append("DUPLICATE_SURFACE")
        seen.append(name)

        receipts = entry.get("receipts", [])
        counted = entry.get("counted_reader_ids", [])
        if not isinstance(receipts, list) or not isinstance(counted, list):
            codes.append("MALFORMED_INPUT")
            continue
        for r in receipts:
            if not isinstance(r, dict) \
                    or set(r) != {"reader_id", "message_id", "read_at"} \
                    or not all(isinstance(r[k], str) and r[k] for k in r):
                codes.append("MALFORMED_RECEIPT")
                continue
            if not _valid_read_at(r["read_at"]):
                codes.append("MALFORMED_RECEIPT")
                continue
            reader = r["reader_id"]
            if _is_placeholder(reader) or reader != reader.strip():
                codes.append("PLACEHOLDER_READER")
                continue
            if reader not in users:
                codes.append("UNKNOWN_READER")
            elif opt.get(reader) == "opt_out":
                codes.append("OPT_OUT_LEAK")
            elif reader not in opt:
                codes.append("INVALID_OPT_VALUE")
        counted_strs = [r for r in counted if isinstance(r, str)]
        if len(counted_strs) != len(set(counted_strs)):
            codes.append("DUPLICATE_COUNTED_READER")
        for reader in counted:
            if not isinstance(reader, str) or not reader:
                codes.append("MALFORMED_INPUT")
            elif _is_placeholder(reader) or reader != reader.strip():
                codes.append("PLACEHOLDER_READER")
            elif reader not in users:
                codes.append("UNKNOWN_READER")
            elif opt.get(reader) == "opt_out":
                codes.append("OPT_OUT_COUNT_LEAK")
            elif reader not in opt:
                codes.append("INVALID_OPT_VALUE")

    for name in SURFACES:
        if name not in seen:
            codes.append("MISSING_SURFACE")
    return sorted(set(codes))


def main(argv):
    if len(argv) != 2:
        print("ERROR: usage: read_receipt_optout_guard.py <snapshot.json>")
        return 2
    try:
        with open(argv[1], encoding="utf-8") as fh:
            data = json.load(fh, object_pairs_hook=_no_dupes)
    except DuplicateKey:
        print("FAIL: MALFORMED_INPUT")
        return 1
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        print(f"ERROR: {exc}")
        return 2
    codes = check(data)
    if codes:
        print("FAIL: " + " ".join(codes))
        return 1
    print(f"OK: opt-out respected on {len(SURFACES)} surfaces")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
