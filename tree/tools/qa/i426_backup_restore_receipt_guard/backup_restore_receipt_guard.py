#!/usr/bin/env python3
"""I-426 backup/restore receipt guard (stdlib, read-only).

A backup receipt is accepted only when it carries a well-formed backup
fingerprint (SHA-256), a parseable timezone-aware timestamp, and a restore
verification that passed at or after the backup time against the same
fingerprint. Any of those missing fails closed, and no literal secret may
appear anywhere in the receipt. Exit 0 clean, 1 violations, 2
unreadable/invalid input (dominates a batch). Output is JSON codes only;
no input text is ever echoed.
"""
import argparse
import json
import re
import sys
from datetime import datetime, timezone

SECRET_KEYS = {"secret", "token", "password", "api_key", "apikey",
               "private_key", "authorization", "access_token",
               "refresh_token", "client_secret"}
PLACEHOLDERS = {"", "redacted", "placeholder", "none", "null", "-",
                "todo", "tbd", "example", "changeme"}
SECRET_PATTERNS = [
    re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"),
    re.compile(r"\bBearer\s+[A-Za-z0-9._\-]{8,}"),
    re.compile(r"\bsk-[A-Za-z0-9_\-]{8,}"),
    re.compile(r"\bgh[pousr]_[A-Za-z0-9]{8,}"),
    re.compile(r"\bAKIA[0-9A-Z]{12,}"),
    re.compile(r"(?i)\b(?:secret|token|password|api[_-]?key|private[_-]?key)"
               r"\s*[:=]\s*[\"']?([^\s\"',}]{4,})"),
]
FINGERPRINT_RE = re.compile(r"^(?:sha256:)?([0-9a-fA-F]{64})$")
PASS_STATUSES = {"passed", "pass", "verified", "ok", "success", "succeeded"}
FAIL_STATUSES = {"failed", "fail", "error", "rejected", "mismatch",
                 "not_verified", "unverified", "pending", "skipped"}


def is_placeholder(value):
    v = value.strip().lower()
    return (v in PLACEHOLDERS or v.startswith("<") and v.endswith(">")
            or v.startswith("${") or v.startswith("env:")
            or v.startswith("vault:") or set(v) <= {"*", "x", "."})


def scan_secrets(node, out):
    if isinstance(node, dict):
        for key, value in node.items():
            if (isinstance(key, str) and key.strip().lower() in SECRET_KEYS
                    and isinstance(value, str) and not is_placeholder(value)):
                out.add("SECRET_LITERAL")
            scan_secrets(value, out)
    elif isinstance(node, list):
        for item in node:
            scan_secrets(item, out)
    elif isinstance(node, str):
        for pat in SECRET_PATTERNS:
            m = pat.search(node)
            if m:
                captured = m.group(1) if m.groups() else None
                if captured is None or not is_placeholder(captured):
                    out.add("SECRET_LITERAL")
                    break


def parse_timestamp(value):
    """Return an aware datetime, or None when unparseable/naive."""
    if not isinstance(value, str) or not value.strip():
        return None
    text = value.strip()
    if text.endswith(("Z", "z")):
        text = text[:-1] + "+00:00"
    try:
        parsed = datetime.fromisoformat(text)
    except ValueError:
        return None
    if parsed.tzinfo is None:
        return None
    return parsed


def fingerprint_of(value):
    """Return the normalised hex fingerprint, or None when malformed."""
    if not isinstance(value, str):
        return None
    m = FINGERPRINT_RE.match(value.strip())
    return m.group(1).lower() if m else None


def first_present(obj, names):
    for name in names:
        if name in obj and obj[name] is not None:
            return obj[name]
    return None


def check_receipt(receipt, out, now):
    if not isinstance(receipt, dict):
        out.add("INVALID_RECEIPT")
        return
    rid = first_present(receipt, ("backup_id", "id", "receipt_id"))
    if not isinstance(rid, str) or not rid.strip():
        out.add("MISSING_BACKUP_ID")

    raw_fp = first_present(receipt, ("backup_fingerprint", "fingerprint",
                                     "backup_sha256", "sha256"))
    fingerprint = None
    if raw_fp is None or (isinstance(raw_fp, str)
                          and is_placeholder(raw_fp)):
        out.add("MISSING_BACKUP_FINGERPRINT")
    else:
        fingerprint = fingerprint_of(raw_fp)
        if fingerprint is None:
            out.add("INVALID_BACKUP_FINGERPRINT")

    raw_ts = first_present(receipt, ("timestamp", "created_at",
                                     "backed_up_at", "backup_timestamp"))
    backup_at = None
    if raw_ts is None or (isinstance(raw_ts, str)
                          and is_placeholder(raw_ts)):
        out.add("MISSING_TIMESTAMP")
    else:
        backup_at = parse_timestamp(raw_ts)
        if backup_at is None:
            out.add("INVALID_TIMESTAMP")
        elif backup_at > now:
            out.add("TIMESTAMP_IN_FUTURE")

    restore = first_present(receipt, ("restore_verification",
                                      "restore_check", "restore"))
    if restore is None:
        out.add("MISSING_RESTORE_VERIFICATION")
        return
    if not isinstance(restore, dict):
        out.add("INVALID_RESTORE_VERIFICATION")
        return
    status = restore.get("status")
    if not isinstance(status, str) or not status.strip():
        out.add("MISSING_RESTORE_VERIFICATION")
    elif status.strip().lower() in FAIL_STATUSES:
        out.add("RESTORE_NOT_VERIFIED")
    elif status.strip().lower() not in PASS_STATUSES:
        out.add("RESTORE_NOT_VERIFIED")

    raw_verified = first_present(restore, ("verified_at", "checked_at",
                                           "timestamp", "restored_at"))
    if raw_verified is None:
        out.add("MISSING_RESTORE_VERIFICATION")
    else:
        verified_at = parse_timestamp(raw_verified)
        if verified_at is None:
            out.add("INVALID_RESTORE_TIMESTAMP")
        else:
            if verified_at > now:
                out.add("TIMESTAMP_IN_FUTURE")
            if backup_at is not None and verified_at < backup_at:
                out.add("RESTORE_VERIFIED_BEFORE_BACKUP")

    raw_restore_fp = first_present(restore, ("backup_fingerprint",
                                             "fingerprint", "sha256",
                                             "restored_fingerprint"))
    if raw_restore_fp is not None:
        restore_fp = fingerprint_of(raw_restore_fp)
        if restore_fp is None:
            out.add("INVALID_BACKUP_FINGERPRINT")
        elif fingerprint is not None and restore_fp != fingerprint:
            out.add("RESTORE_FINGERPRINT_MISMATCH")


def check_document(doc, now=None):
    now = now or datetime.now(timezone.utc)
    out = set()
    scan_secrets(doc, out)
    if not isinstance(doc, dict):
        return {"INVALID_RECEIPT"}
    if "receipts" in doc:
        receipts = doc["receipts"]
        if not isinstance(receipts, list) or not receipts:
            out.add("MISSING_RECEIPT")
            return out
    elif "receipt" in doc:
        receipts = [doc["receipt"]]
    elif any(k in doc for k in ("backup_id", "id", "fingerprint",
                                "backup_fingerprint", "timestamp",
                                "created_at", "restore_verification")):
        receipts = [doc]
    else:
        out.add("MISSING_RECEIPT")
        return out
    ids = []
    for receipt in receipts:
        if isinstance(receipt, dict):
            rid = first_present(receipt, ("backup_id", "id", "receipt_id"))
            if isinstance(rid, str) and rid.strip():
                ids.append(rid.strip().lower())
        check_receipt(receipt, out, now)
    if len(ids) != len(set(ids)):
        out.add("DUPLICATE_BACKUP_ID")
    return out


def load(path):
    with open(path, "rb") as fh:
        raw = fh.read()
    if not raw.strip():
        raise ValueError("empty")
    text = raw.decode("utf-8")  # strict: non-UTF-8 fails closed

    def no_dupes(pairs):
        obj = {}
        for k, v in pairs:
            if k in obj:
                raise ValueError("duplicate key")
            obj[k] = v
        return obj

    return json.loads(text, object_pairs_hook=no_dupes)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--format", choices=["json"], default="json")
    parser.add_argument("files", nargs="+")
    args = parser.parse_args(argv)
    results = []
    worst = 0
    for path in args.files:
        try:
            doc = load(path)
        except Exception:
            results.append({"file_index": len(results), "ok": False,
                            "violations": ["UNREADABLE_INPUT"]})
            worst = 2
            continue
        codes = sorted(check_document(doc))
        results.append({"file_index": len(results), "ok": not codes,
                        "violations": codes})
        if codes and worst == 0:
            worst = 1
    print(json.dumps({"ok": worst == 0, "results": results},
                     ensure_ascii=False, sort_keys=True))
    return worst


if __name__ == "__main__":
    sys.exit(main())
