#!/usr/bin/env python3
"""I-444 knowledge-export receipt guard (read-only, stdlib only).

Validates export receipts: actor, explicit non-wildcard scope, explicit
non-pattern file name, valid SHA-256 checksum, declared destination,
timezone-aware timestamp, declared state, and no literal secrets
(values are never printed).
Exit codes: 0 clean, 1 violations, 2 unreadable/invalid input.
"""
import json
import re
import sys
from datetime import datetime

DECLARED_STATES = {"exported", "completed", "pending", "failed"}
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
        for key in ("receipts", "exports", "export_receipts"):
            if isinstance(data.get(key), list):
                return data[key]
        return [data]
    return None


def _explicit(value):
    return isinstance(value, str) and value.strip() and not (set(value) & PATTERN_CHARS)


def validate(data):
    receipts = _receipts(data)
    if receipts is None:
        return ["EXPORT_RECEIPT_NOT_OBJECT"]
    if not receipts:
        return ["EXPORT_RECEIPT_EMPTY"]
    violations = []
    for receipt in receipts:
        if not isinstance(receipt, dict):
            violations.append("EXPORT_RECEIPT_NOT_OBJECT")
            continue
        actor = receipt.get("actor")
        if not isinstance(actor, str) or not actor.strip():
            violations.append("EXPORT_WITHOUT_ACTOR")
        scope = receipt.get("scope")
        if not isinstance(scope, str) or not scope.strip():
            violations.append("EXPORT_WITHOUT_SCOPE")
        elif not _explicit(scope):
            violations.append("EXPORT_SCOPE_NOT_EXPLICIT")
        name = receipt.get("file_name", receipt.get("filename", receipt.get("name")))
        if not isinstance(name, str) or not name.strip():
            violations.append("EXPORT_WITHOUT_FILE_NAME")
        elif not _explicit(name):
            violations.append("EXPORT_FILE_NAME_NOT_EXPLICIT")
        checksum = receipt.get("checksum", receipt.get("sha256"))
        if checksum is None or (isinstance(checksum, str) and not checksum.strip()):
            violations.append("EXPORT_WITHOUT_CHECKSUM")
        elif not (isinstance(checksum, str) and CHECKSUM_RE.match(checksum.strip())):
            violations.append("EXPORT_INVALID_CHECKSUM")
        destination = receipt.get("destination")
        if not isinstance(destination, str) or not destination.strip():
            violations.append("EXPORT_WITHOUT_DESTINATION")
        elif not _explicit(destination):
            violations.append("EXPORT_DESTINATION_NOT_EXPLICIT")
        stamp = receipt.get("exported_at", receipt.get("timestamp"))
        if not isinstance(stamp, str) or not stamp.strip():
            violations.append("EXPORT_WITHOUT_TIMESTAMP")
        else:
            try:
                parsed = datetime.fromisoformat(stamp.strip().replace("Z", "+00:00"))
            except ValueError:
                violations.append("EXPORT_INVALID_TIMESTAMP")
            else:
                if parsed.tzinfo is None:
                    violations.append("EXPORT_TIMESTAMP_WITHOUT_TIMEZONE")
        state = receipt.get("state", receipt.get("completion_state"))
        if state is None or (isinstance(state, str) and not state.strip()):
            violations.append("EXPORT_WITHOUT_STATE")
        elif state not in DECLARED_STATES:
            violations.append("EXPORT_STATE_NOT_DECLARED")
        if _has_secret(receipt):
            violations.append("SECRET_LITERAL_IN_EXPORT_RECEIPT")
    seen = set()
    unique = []
    for code in violations:
        if code not in seen:
            seen.add(code)
            unique.append(code)
    return unique


def main(argv):
    if len(argv) != 2:
        print(json.dumps({"violations": ["INPUT_UNREADABLE"]}))
        return 2
    try:
        with open(argv[1], "r", encoding="utf-8") as handle:
            data = json.load(handle)
    except (OSError, UnicodeDecodeError, json.JSONDecodeError):
        print(json.dumps({"violations": ["INPUT_UNREADABLE"]}))
        return 2
    violations = validate(data)
    print(json.dumps({"violations": violations}))
    return 1 if violations else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
