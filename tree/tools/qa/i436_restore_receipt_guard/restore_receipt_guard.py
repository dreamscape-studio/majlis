#!/usr/bin/env python3
"""I-436 restore receipt guard (Majlis). Fail-closed, stdlib only.

Rejects a restore receipt without an actor, without an explicit scope,
without a timezone-aware timestamp, or with an undeclared source.
Literal secrets (named fields at any depth, Bearer/sk-/ghp_ patterns)
are rejected and never printed.
Exit codes: 0 clean, 1 violations, 2 missing/unreadable/malformed input.
"""
import json, re, sys
from datetime import datetime
from pathlib import Path

DECLARED_SOURCES = {"backup", "snapshot", "archive", "replica", "export"}
WILDCARD_SCOPES = {"*", "all", "everything", "global", "any"}
SECRET_FIELDS = {"secret", "token", "password", "api_key", "private_key"}
PLACEHOLDERS = {"", "<redacted>", "redacted", "<placeholder>", "placeholder", "***"}
SECRET_PATTERNS = [re.compile(r"Bearer\s+[A-Za-z0-9._\-]{8,}"),
                   re.compile(r"\bsk-[A-Za-z0-9]{8,}"),
                   re.compile(r"\bghp_[A-Za-z0-9]{8,}")]

def _secret_scan(node, codes):
    if isinstance(node, dict):
        for k, v in node.items():
            if str(k).lower() in SECRET_FIELDS and isinstance(v, str) \
               and v.strip().lower() not in PLACEHOLDERS:
                codes.add("PLAINTEXT_SECRET_IN_RECORD")
            _secret_scan(v, codes)
    elif isinstance(node, list):
        for v in node:
            _secret_scan(v, codes)
    elif isinstance(node, str):
        if any(p.search(node) for p in SECRET_PATTERNS):
            codes.add("PLAINTEXT_SECRET_IN_RECORD")

def validate(receipt):
    codes = []
    if not isinstance(receipt, dict):
        return ["RECEIPT_NOT_OBJECT"]
    actor = receipt.get("actor")
    if not isinstance(actor, str) or not actor.strip():
        codes.append("RESTORE_WITHOUT_ACTOR")
    scope = receipt.get("scope")
    if not isinstance(scope, str) or not scope.strip():
        codes.append("RESTORE_WITHOUT_SCOPE")
    elif scope.strip().lower() in WILDCARD_SCOPES:
        codes.append("RESTORE_SCOPE_NOT_EXPLICIT")
    ts = receipt.get("timestamp", receipt.get("restored_at"))
    if not isinstance(ts, str) or not ts.strip():
        codes.append("MISSING_TIMESTAMP")
    else:
        try:
            parsed = datetime.fromisoformat(ts.strip().replace("Z", "+00:00"))
        except ValueError:
            codes.append("INVALID_TIMESTAMP")
        else:
            if parsed.tzinfo is None:
                codes.append("TIMESTAMP_WITHOUT_TIMEZONE")
    source = receipt.get("source")
    if not isinstance(source, str) or not source.strip():
        codes.append("RESTORE_WITHOUT_SOURCE")
    elif source.strip().lower() not in DECLARED_SOURCES:
        codes.append("RESTORE_SOURCE_NOT_DECLARED")
    secret = set()
    _secret_scan(receipt, secret)
    codes.extend(sorted(secret))
    return codes

def main(argv):
    if len(argv) != 2:
        print("USAGE: restore_receipt_guard.py <receipt.json>", file=sys.stderr)
        return 2
    path = Path(argv[1])
    if not path.is_file():
        print("MISSING_FILE", file=sys.stderr)
        return 2
    try:
        receipt = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError):
        print("MALFORMED_JSON", file=sys.stderr)
        return 2
    codes = validate(receipt)
    for code in codes:
        print(code)
    if codes:
        return 1
    print("OK")
    return 0

if __name__ == "__main__":
    sys.exit(main(sys.argv))
