#!/usr/bin/env python3
"""Read-only guard for the data import receipt contract (I-428).

Input: one JSON object {"imports": [ ... ]} (also "receipts", a bare
list, or a single receipt object). Each receipt must carry:
  source:             where the data came from (non-empty)
  actor:              who performed the import (or imported_by)
  imported_at:        ISO-8601 timestamp WITH a timezone
  source_sha256:      valid SHA-256 fingerprint of the source package
                      (or source_fingerprint/fingerprint/sha256,
                      optional sha256: prefix)
  integrity_verified: post-import integrity verification; only true /
                      "verified" / {"verified": true} count -- pending
                      or false do not
  token / secret / api_key / password / private_key: optional; only
      declared placeholders (<redacted>, redacted, ${...}, "") allowed

Any missing piece fails closed. Findings are codes with the receipt
index only; secret values are never printed. Exit 0 clean, 1 findings,
2 usage/input error.
"""
import json
import re
import sys
from datetime import datetime

SECRET_FIELDS = {"token", "secret", "api_key", "password", "private_key",
                 "access_token", "passwd"}
PLACEHOLDERS = {"", "redacted", "<redacted>"}
SECRET_PATTERNS = [
    re.compile(r"Bearer\s+[A-Za-z0-9._\-]{8,}"),
    re.compile(r"\bsk-[A-Za-z0-9]{8,}"),
    re.compile(r"\bghp_[A-Za-z0-9]{8,}"),
    re.compile(r"(?i)(token|secret|password|passwd|api[_-]?key|"
               r"private[_-]?key)\s*[:=]\s*[\"']?[^\s\"',}\]]+"),
]
FINGERPRINT = re.compile(r"^(sha256:)?[0-9a-fA-F]{64}$")


def is_placeholder(value):
    return isinstance(value, str) and (
        value.strip().lower() in PLACEHOLDERS
        or (value.strip().startswith("${") and value.strip().endswith("}"))
        or (value.strip().startswith("<") and value.strip().endswith(">"))
    )


def scan_secrets(node, findings, index):
    if isinstance(node, dict):
        for key, value in node.items():
            if key.lower() in SECRET_FIELDS and isinstance(value, str) \
                    and not is_placeholder(value):
                findings.append((index, "SECRET_LITERAL_IN_IMPORT_RECEIPT"))
            else:
                scan_secrets(value, findings, index)
    elif isinstance(node, list):
        for item in node:
            scan_secrets(item, findings, index)
    elif isinstance(node, str):
        if any(p.search(node) for p in SECRET_PATTERNS) \
                and not is_placeholder(node):
            findings.append((index, "SECRET_LITERAL_IN_IMPORT_RECEIPT"))


def nonempty(value):
    if isinstance(value, str):
        return bool(value.strip())
    if isinstance(value, (list, tuple)):
        return any(nonempty(v) for v in value)
    return value is not None and value is not False


def ts_code(value):
    if not isinstance(value, str) or not value.strip():
        return "IMPORT_WITHOUT_TIMESTAMP"
    text = value.strip().replace("Z", "+00:00").replace("z", "+00:00")
    try:
        dt = datetime.fromisoformat(text)
    except ValueError:
        return "IMPORT_WITHOUT_TIMESTAMP"
    if dt.tzinfo is None or dt.utcoffset() is None:
        return "IMPORT_TIMESTAMP_WITHOUT_TIMEZONE"
    return None


def verified(value):
    if value is True:
        return True
    if isinstance(value, str):
        return value.strip().lower() in {"verified", "passed", "ok", "true"}
    if isinstance(value, dict):
        return value.get("verified") is True or verified(value.get("status"))
    return False


def receipts(data):
    if isinstance(data, dict):
        for key in ("imports", "receipts", "import_receipts"):
            if key in data:
                return data[key]
        return [data]
    return data


def check(data):
    findings = []
    items = receipts(data)
    if not isinstance(items, list) or not items:
        return [(0, "IMPORT_RECEIPT_EMPTY")]
    for index, receipt in enumerate(items):
        if not isinstance(receipt, dict):
            findings.append((index, "IMPORT_RECEIPT_INVALID"))
            continue
        scan_secrets(receipt, findings, index)
        if not nonempty(receipt.get("source", receipt.get("import_source"))):
            findings.append((index, "IMPORT_WITHOUT_SOURCE"))
        if not nonempty(receipt.get("actor", receipt.get("imported_by"))):
            findings.append((index, "IMPORT_WITHOUT_ACTOR"))
        code = ts_code(receipt.get("imported_at",
                                   receipt.get("timestamp",
                                               receipt.get("created_at"))))
        if code:
            findings.append((index, code))
        fp = receipt.get("source_sha256",
                         receipt.get("source_fingerprint",
                                     receipt.get("fingerprint",
                                                 receipt.get("sha256"))))
        if not isinstance(fp, str) or not FINGERPRINT.match(fp.strip()):
            findings.append((index, "IMPORT_WITHOUT_VALID_SOURCE_FINGERPRINT"))
        iv = receipt.get("integrity_verified",
                         receipt.get("integrity_verification",
                                     receipt.get("post_import_integrity")))
        if not verified(iv):
            findings.append((index, "IMPORT_WITHOUT_INTEGRITY_VERIFICATION"))
    seen, out = set(), []
    for item in findings:
        if item not in seen:
            seen.add(item)
            out.append(item)
    return out


def main(argv):
    if len(argv) != 2:
        print(json.dumps({"error": "usage: data_import_receipt_guard.py <file.json>"}))
        return 2
    try:
        with open(argv[1], encoding="utf-8") as fh:
            data = json.load(fh)
    except (OSError, ValueError):
        print(json.dumps({"violations": ["INPUT_UNREADABLE"]}))
        return 2
    if not isinstance(data, (dict, list)):
        print(json.dumps({"violations": ["INPUT_UNREADABLE"]}))
        return 2
    findings = check(data)
    print(json.dumps({
        "ok": not findings,
        "violations": [c for _, c in findings],
        "findings": [{"index": i, "code": c} for i, c in findings],
    }))
    return 0 if not findings else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
