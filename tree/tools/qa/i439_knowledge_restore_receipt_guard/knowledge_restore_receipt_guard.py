#!/usr/bin/env python3
"""I-439 knowledge-restore receipt guard (stdlib, read-only).

A knowledge-file restore receipt is accepted only when it names an actor,
an explicit (non-wildcard, not even partially) scope, a declared status,
a valid ISO-8601 timestamp carrying a timezone, and matching SHA-256
source/target fingerprints. Anything missing fails closed. This guard
validates the receipt only; it never restores any file.
Output is JSON codes only; input text is never echoed, secrets never printed.
Exit: 0 clean, 1 violations, 2 unreadable/invalid input (dominates a batch).
"""
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

DECLARED_STATUSES = {"restored", "completed", "confirmed", "verified"}
PLACEHOLDERS = {"", "tbd", "todo", "none", "null", "n/a", "unknown",
                "placeholder", "example", "changeme", "<actor>", "<scope>",
                "<status>"}
WILDCARD_SCOPES = {"all", "any", "everything", "wildcard"}
SECRET_FIELDS = {"token", "secret", "password", "apikey", "privatekey",
                 "accesstoken", "refreshtoken", "auth", "authorization"}
SECRET_PLACEHOLDERS = {"", "redacted", "[redacted]", "<redacted>", "placeholder",
                       "example", "changeme", "none", "null", "***"}
SECRET_PATTERNS = [
    re.compile(r"Bearer\s+[A-Za-z0-9._\-]{8,}"),
    re.compile(r"\bsk-[A-Za-z0-9]{8,}"),
    re.compile(r"\bghp_[A-Za-z0-9]{8,}"),
    re.compile(r"(?i)\b(token|secret|password|api[_-]?key|private[_-]?key)\s*[:=]\s*\S+"),
]
SHA256_RE = re.compile(r"^[0-9a-fA-F]{64}$")


def _is_placeholder(value):
    return not isinstance(value, str) or value.strip().lower() in PLACEHOLDERS


def _norm_key(key):
    return re.sub(r"[^a-z0-9]", "", key.strip().lower()) if isinstance(key, str) else ""


def _parse_ts(value):
    if not isinstance(value, str) or not value.strip():
        return None
    text = value.strip()
    if text.endswith(("Z", "z")):
        text = text[:-1] + "+00:00"
    try:
        dt = datetime.fromisoformat(text)
    except ValueError:
        return None
    if dt.tzinfo is None or dt.utcoffset() is None:
        return None
    return dt


def _secret_codes(node):
    codes = set()
    if isinstance(node, dict):
        for key, value in node.items():
            if (_norm_key(key) in SECRET_FIELDS
                    and isinstance(value, str)
                    and value.strip().lower() not in SECRET_PLACEHOLDERS):
                codes.add("SECRET_LITERAL")
            codes |= _secret_codes(value)
    elif isinstance(node, list):
        for item in node:
            codes |= _secret_codes(item)
    elif isinstance(node, str):
        for pat in SECRET_PATTERNS:
            if pat.search(node):
                codes.add("SECRET_LITERAL")
                break
    return codes


def _receipts(doc):
    if isinstance(doc, dict) and isinstance(doc.get("receipts"), list):
        return doc["receipts"]
    if isinstance(doc, list):
        return doc
    if isinstance(doc, dict) and doc:
        return [doc]
    return []


def _fingerprint(receipt, *names):
    for name in names:
        value = receipt.get(name)
        if value is not None:
            return value
    return None


def check_document(doc, now=None):
    codes = set(_secret_codes(doc))
    receipts = _receipts(doc)
    if not receipts:
        codes.add("MISSING_RECEIPT")
        return sorted(codes)
    now = now or datetime.now(timezone.utc)
    seen_ids = set()
    for receipt in receipts:
        if not isinstance(receipt, dict) or not receipt:
            codes.add("MISSING_RECEIPT")
            continue
        rid = receipt.get("id") or receipt.get("receipt_id")
        if isinstance(rid, str) and rid.strip():
            if rid in seen_ids:
                codes.add("DUPLICATE_RECEIPT_ID")
            seen_ids.add(rid)
        if _is_placeholder(receipt.get("actor")):
            codes.add("KNOWLEDGE_RESTORE_WITHOUT_ACTOR")
        scope = receipt.get("scope")
        if _is_placeholder(scope):
            codes.add("KNOWLEDGE_RESTORE_WITHOUT_SCOPE")
        elif "*" in scope or scope.strip().lower() in WILDCARD_SCOPES:
            codes.add("KNOWLEDGE_RESTORE_SCOPE_NOT_EXPLICIT")
        status = receipt.get("status")
        if _is_placeholder(status):
            codes.add("KNOWLEDGE_RESTORE_WITHOUT_STATUS")
        elif status.strip().lower() not in DECLARED_STATUSES:
            codes.add("KNOWLEDGE_RESTORE_STATUS_NOT_DECLARED")
        raw_ts = receipt.get("timestamp") or receipt.get("restored_at")
        if raw_ts is None or (isinstance(raw_ts, str) and not raw_ts.strip()):
            codes.add("MISSING_TIMESTAMP")
        else:
            dt = _parse_ts(raw_ts)
            if dt is None:
                codes.add("INVALID_TIMESTAMP")
            elif dt > now:
                codes.add("TIMESTAMP_IN_FUTURE")
        source = _fingerprint(receipt, "source_sha256", "source_fingerprint")
        target = _fingerprint(receipt, "target_sha256", "target_fingerprint")
        if source is None or (isinstance(source, str) and not source.strip()):
            codes.add("KNOWLEDGE_RESTORE_WITHOUT_SOURCE_FINGERPRINT")
        elif not isinstance(source, str) or not SHA256_RE.match(source.strip()):
            codes.add("KNOWLEDGE_RESTORE_SOURCE_FINGERPRINT_INVALID")
        if target is None or (isinstance(target, str) and not target.strip()):
            codes.add("KNOWLEDGE_RESTORE_WITHOUT_TARGET_FINGERPRINT")
        elif not isinstance(target, str) or not SHA256_RE.match(target.strip()):
            codes.add("KNOWLEDGE_RESTORE_TARGET_FINGERPRINT_INVALID")
        if (isinstance(source, str) and isinstance(target, str)
                and SHA256_RE.match(source.strip())
                and SHA256_RE.match(target.strip())
                and source.strip().lower() != target.strip().lower()):
            codes.add("KNOWLEDGE_RESTORE_FINGERPRINT_MISMATCH")
    return sorted(codes)


def _no_dupes(pairs):
    obj = {}
    for key, value in pairs:
        if key in obj:
            raise ValueError("duplicate key")
        obj[key] = value
    return obj


def check_file(path):
    """Return (exit_code, codes). 2 = unreadable/invalid, fail closed."""
    try:
        raw = Path(path).read_bytes()
        text = raw.decode("utf-8")
        if not text.strip():
            return 2, ["UNREADABLE_INPUT"]
        doc = json.loads(text, object_pairs_hook=_no_dupes)
    except (OSError, UnicodeDecodeError, ValueError):
        return 2, ["UNREADABLE_INPUT"]
    codes = check_document(doc)
    return (1 if codes else 0), codes


def main(argv):
    if len(argv) < 2:
        print(json.dumps({"codes": ["UNREADABLE_INPUT"], "ok": False},
                         sort_keys=True))
        return 2
    worst = 0
    all_codes = set()
    for path in argv[1:]:
        code, codes = check_file(path)
        worst = max(worst, code)
        all_codes.update(codes)
    print(json.dumps({"codes": sorted(all_codes), "ok": worst == 0},
                     sort_keys=True))
    return worst


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
