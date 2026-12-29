#!/usr/bin/env python3
"""I-437: fail-closed guard for Majlis chat-archive receipts.

A receipt is accepted only when it names an explicit actor, an explicit
(non-wildcard) scope, a valid timestamp carrying a timezone, and a declared
archive state. Literal secrets anywhere in the receipt are rejected and
never printed. Output is JSON with violation codes only.

Exit codes: 0 = clean, 1 = violations found, 2 = input unreadable.
"""

import json
import re
import sys
from datetime import datetime
from pathlib import Path

DECLARED_ARCHIVE_STATES = {"archived", "unarchived", "pending", "failed"}
WILDCARD_SCOPES = {"*", "all", "everything", "any", "global"}
SECRET_FIELD_NAMES = {
    "secret", "token", "password", "passwd", "api_key", "apikey",
    "private_key", "access_token", "refresh_token", "client_secret",
    "authorization", "credential", "credentials",
}
PLACEHOLDERS = {"", "redacted", "[redacted]", "<redacted>", "placeholder",
                "example", "changeme", "xxx", "***", "null", "none"}
SECRET_PATTERNS = [
    re.compile(r"Bearer\s+[A-Za-z0-9._\-]{8,}"),
    re.compile(r"\bsk-[A-Za-z0-9]{8,}"),
    re.compile(r"\bghp_[A-Za-z0-9]{8,}"),
]


def _norm_key(key):
    return re.sub(r"[^a-z0-9]+", "_", str(key).strip().lower()).strip("_")


def _is_placeholder(value):
    return isinstance(value, str) and value.strip().lower() in PLACEHOLDERS


def _scan_secrets(node, codes):
    if isinstance(node, dict):
        for key, value in node.items():
            if _norm_key(key) in SECRET_FIELD_NAMES:
                if isinstance(value, str) and not _is_placeholder(value):
                    codes.add("SECRET_LITERAL")
                elif isinstance(value, (dict, list)) and value:
                    codes.add("SECRET_LITERAL")
            _scan_secrets(value, codes)
    elif isinstance(node, list):
        for item in node:
            _scan_secrets(item, codes)
    elif isinstance(node, str):
        if not _is_placeholder(node):
            for pattern in SECRET_PATTERNS:
                if pattern.search(node):
                    codes.add("SECRET_LITERAL")
                    break


def check_receipt(receipt):
    """Return a sorted list of violation codes for one receipt dict."""
    codes = set()
    if not isinstance(receipt, dict) or not receipt:
        return ["MISSING_RECEIPT"]

    actor = receipt.get("actor")
    if not isinstance(actor, str) or not actor.strip():
        codes.add("ARCHIVE_WITHOUT_ACTOR")

    scope = receipt.get("scope")
    if not isinstance(scope, str) or not scope.strip():
        codes.add("ARCHIVE_WITHOUT_SCOPE")
    elif scope.strip().lower() in WILDCARD_SCOPES or "*" in scope:
        codes.add("ARCHIVE_SCOPE_NOT_EXPLICIT")

    stamp = receipt.get("archived_at", receipt.get("timestamp"))
    if not isinstance(stamp, str) or not stamp.strip():
        codes.add("MISSING_TIMESTAMP")
    else:
        text = stamp.strip()
        parsed = None
        try:
            parsed = datetime.fromisoformat(text.replace("Z", "+00:00")
                                            .replace("z", "+00:00"))
        except ValueError:
            parsed = None
        if parsed is None or parsed.tzinfo is None \
                or parsed.utcoffset() is None:
            codes.add("INVALID_TIMESTAMP")

    state = receipt.get("archive_state", receipt.get("state"))
    if not isinstance(state, str) or not state.strip():
        codes.add("ARCHIVE_WITHOUT_STATE")
    elif state.strip().lower() not in DECLARED_ARCHIVE_STATES:
        codes.add("ARCHIVE_STATE_NOT_DECLARED")

    _scan_secrets(receipt, codes)
    return sorted(codes)


def main(argv):
    if len(argv) != 2:
        print(json.dumps({"ok": False, "codes": ["INPUT_UNREADABLE"]}))
        return 2
    try:
        raw = Path(argv[1]).read_text(encoding="utf-8")
        receipt = json.loads(raw)
    except (OSError, UnicodeDecodeError, json.JSONDecodeError):
        print(json.dumps({"ok": False, "codes": ["INPUT_UNREADABLE"]}))
        return 2
    codes = check_receipt(receipt)
    print(json.dumps({"ok": not codes, "codes": codes}))
    return 0 if not codes else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
