#!/usr/bin/env python3
"""I-449 knowledge-move receipt guard (read-only, stdlib only).

Validates move receipts: explicit actor, explicit non-pattern source and
destination that differ, valid SHA-256 checksum, timezone-aware timestamp,
declared state, and no literal secrets (values are never printed).
Exit codes: 0 clean, 1 violations, 2 unreadable/invalid input.
"""
import json
import re
import sys
from datetime import datetime

DECLARED_STATES = {"moved", "completed", "pending", "failed", "rolled_back"}
SECRET_KEYS = {
    "token", "secret", "password", "apikey", "privatekey",
    "accesstoken", "refreshtoken", "authorization", "clientsecret",
}
PLACEHOLDERS = {"[redacted]", "redacted", "***", "<redacted>", "placeholder"}
SECRET_PATTERNS = [
    re.compile(r"Bearer\s+[A-Za-z0-9._\-]{8,}", re.IGNORECASE),
    re.compile(r"\bsk-[A-Za-z0-9_\-]{8,}"),
    re.compile(r"\bghp_[A-Za-z0-9]{8,}"),
]
CHECKSUM_RE = re.compile(r"^(sha256:)?[0-9a-fA-F]{64}$")
PATTERN_CHARS = set("*?[]{}")


def _norm_key(key):
    return re.sub(r"[^a-z0-9]", "", str(key).lower())


def _is_placeholder(value):
    return isinstance(value, str) and value.strip().lower() in PLACEHOLDERS


def _has_secret(node):
    if isinstance(node, dict):
        for key, value in node.items():
            if _norm_key(key) in SECRET_KEYS and value not in (None, "", [], {}):
                if not _is_placeholder(value):
                    return True
            if _has_secret(value):
                return True
        return False
    if isinstance(node, list):
        return any(_has_secret(item) for item in node)
    if isinstance(node, str):
        if _is_placeholder(node):
            return False
        return any(p.search(node) for p in SECRET_PATTERNS)
    return False


def _receipts(data):
    if isinstance(data, list):
        return data
    if isinstance(data, dict):
        for key in ("receipts", "moves", "move_receipts"):
            if isinstance(data.get(key), list):
                return data[key]
        return [data]
    return None


def _explicit(value):
    return (
        isinstance(value, str)
        and bool(value.strip())
        and not (set(value) & PATTERN_CHARS)
        and value.strip().lower() not in {"all", "any", "everything"}
    )


def _timestamp_ok(value):
    if not isinstance(value, str) or not value.strip():
        return "MISSING_TIMESTAMP"
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return "INVALID_TIMESTAMP"
    if parsed.tzinfo is None:
        return "INVALID_TIMESTAMP"
    return None


def validate(data):
    receipts = _receipts(data)
    if receipts is None:
        return ["INPUT_UNREADABLE"]
    if not receipts:
        return ["MOVE_RECEIPT_EMPTY"]
    violations = []
    for receipt in receipts:
        if not isinstance(receipt, dict) or not receipt:
            violations.append("MOVE_RECEIPT_EMPTY")
            continue
        actor = receipt.get("actor") or receipt.get("moved_by")
        if not (isinstance(actor, str) and actor.strip()):
            violations.append("MOVE_WITHOUT_ACTOR")
        source = receipt.get("source") or receipt.get("from")
        destination = receipt.get("destination") or receipt.get("to")
        if not (isinstance(source, str) and source.strip()):
            violations.append("MOVE_WITHOUT_SOURCE")
        elif not _explicit(source):
            violations.append("MOVE_SOURCE_NOT_EXPLICIT")
        if not (isinstance(destination, str) and destination.strip()):
            violations.append("MOVE_WITHOUT_DESTINATION")
        elif not _explicit(destination):
            violations.append("MOVE_DESTINATION_NOT_EXPLICIT")
        if (
            isinstance(source, str) and isinstance(destination, str)
            and source.strip() and source.strip() == destination.strip()
        ):
            violations.append("MOVE_SOURCE_EQUALS_DESTINATION")
        checksum = receipt.get("checksum") or receipt.get("sha256")
        if not (isinstance(checksum, str) and CHECKSUM_RE.match(checksum.strip())):
            violations.append("MOVE_INVALID_CHECKSUM")
        stamp = (
            receipt.get("moved_at") or receipt.get("timestamp")
            or receipt.get("exported_at")
        )
        code = _timestamp_ok(stamp)
        if code:
            violations.append(code)
        state = receipt.get("state") or receipt.get("status")
        if not (isinstance(state, str) and state.strip()):
            violations.append("MOVE_WITHOUT_STATE")
        elif state.strip().lower() not in DECLARED_STATES:
            violations.append("MOVE_STATE_NOT_DECLARED")
        if _has_secret(receipt):
            violations.append("SECRET_LITERAL")
    seen = []
    for code in violations:
        if code not in seen:
            seen.append(code)
    return seen


def main(argv):
    if len(argv) != 2:
        print(json.dumps({"violations": ["INPUT_UNREADABLE"]}))
        return 2
    try:
        with open(argv[1], "r", encoding="utf-8") as handle:
            data = json.load(handle)
    except (OSError, ValueError, UnicodeDecodeError):
        print(json.dumps({"violations": ["INPUT_UNREADABLE"]}))
        return 2
    violations = validate(data)
    print(json.dumps({"violations": violations}))
    if violations == ["INPUT_UNREADABLE"]:
        return 2
    return 1 if violations else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
