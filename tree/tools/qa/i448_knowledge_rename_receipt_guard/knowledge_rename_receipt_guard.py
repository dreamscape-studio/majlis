#!/usr/bin/env python3
"""I-448 knowledge-rename receipt guard (read-only, stdlib only).

Validates rename receipts only; it never renames any Knowledge file.
Each receipt must carry: an explicit actor, an explicit non-pattern old
name and new name that differ, a valid SHA-256 checksum, an explicit
non-pattern destination, a timezone-aware timestamp, and a declared
state. Literal secrets at any depth are rejected and never printed.

Declared states: renamed, completed, pending, failed, rolled_back.
Any other state (for example "whatever") is rejected fail-closed.

Exit codes: 0 clean, 1 violations, 2 unreadable/invalid input.
Output is JSON with violation codes only; secret values never appear.
"""
import json
import re
import sys
from datetime import datetime

DECLARED_STATES = {"renamed", "completed", "pending", "failed", "rolled_back"}
# Keys are compared after normalization (lowercase, non-alphanumerics
# stripped), so apiKey, api-key, api_key and accessToken all match.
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
        for key in ("receipts", "renames", "rename_receipts"):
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
    text = value.strip()
    try:
        parsed = datetime.fromisoformat(text.replace("Z", "+00:00"))
    except ValueError:
        return "INVALID_TIMESTAMP"
    if parsed.tzinfo is None:
        return "INVALID_TIMESTAMP"
    return None


def _first(receipt, *keys):
    for key in keys:
        if receipt.get(key) is not None:
            return receipt.get(key)
    return None


def validate(data):
    receipts = _receipts(data)
    if receipts is None:
        return ["INPUT_UNREADABLE"]
    if not receipts:
        return ["RENAME_RECEIPT_EMPTY"]
    violations = []
    for receipt in receipts:
        if not isinstance(receipt, dict) or not receipt:
            violations.append("RENAME_RECEIPT_EMPTY")
            continue
        actor = _first(receipt, "actor", "renamed_by")
        if not (isinstance(actor, str) and actor.strip()):
            violations.append("RENAME_WITHOUT_ACTOR")
        old_name = _first(receipt, "old_name", "previous_name", "from")
        new_name = _first(receipt, "new_name", "to")
        if not (isinstance(old_name, str) and old_name.strip()):
            violations.append("RENAME_WITHOUT_OLD_NAME")
        elif not _explicit(old_name):
            violations.append("RENAME_OLD_NAME_NOT_EXPLICIT")
        if not (isinstance(new_name, str) and new_name.strip()):
            violations.append("RENAME_WITHOUT_NEW_NAME")
        elif not _explicit(new_name):
            violations.append("RENAME_NEW_NAME_NOT_EXPLICIT")
        if (
            isinstance(old_name, str) and isinstance(new_name, str)
            and old_name.strip() and old_name.strip() == new_name.strip()
        ):
            violations.append("RENAME_OLD_NAME_EQUALS_NEW_NAME")
        destination = receipt.get("destination")
        if not (isinstance(destination, str) and destination.strip()):
            violations.append("RENAME_WITHOUT_DESTINATION")
        elif not _explicit(destination):
            violations.append("RENAME_DESTINATION_NOT_EXPLICIT")
        checksum = _first(receipt, "checksum", "sha256")
        if not (isinstance(checksum, str) and CHECKSUM_RE.match(checksum.strip())):
            violations.append("RENAME_INVALID_CHECKSUM")
        stamp = _first(receipt, "renamed_at", "timestamp", "exported_at")
        code = _timestamp_ok(stamp)
        if code:
            violations.append(code)
        state = _first(receipt, "state", "status")
        if not (isinstance(state, str) and state.strip()):
            violations.append("RENAME_WITHOUT_STATE")
        elif state.strip().lower() not in DECLARED_STATES:
            violations.append("RENAME_STATE_NOT_DECLARED")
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
