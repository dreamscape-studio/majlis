#!/usr/bin/env python3
"""I-430 data deletion receipt guard (Majlis). Read-only; deletes nothing.

Rejects a deletion receipt that lacks an actor, an explicit scope, a valid
timezone-aware timestamp, or a declared completion status. Fail-closed.
Exit codes: 0 = all receipts valid, 1 = violations found, 2 = input missing/unreadable.
"""
import json, re, sys
from datetime import datetime

COMPLETED = {"completed", "complete", "done", "succeeded", "success", "finished"}
ACTOR_KEYS = ("actor", "performed_by", "deleted_by")
SCOPE_KEYS = ("scope", "deletion_scope")
TIME_KEYS = ("timestamp", "deleted_at", "completed_at")
STATUS_KEYS = ("completion_status", "status")
SECRET_KEYS = {"password", "secret", "token", "api_key", "apikey", "access_token", "private_key"}
SECRET_RE = re.compile(r"(Bearer\s+[A-Za-z0-9._-]{8,}|sk-[A-Za-z0-9]{8,}|ghp_[A-Za-z0-9]{8,})")
PLACEHOLDERS = {"", "redacted", "placeholder", "example", "changeme", "xxx", "***"}

def first(receipt, keys):
    for k in keys:
        if k in receipt:
            return receipt[k]
    return None

def nonempty_str(v):
    return isinstance(v, str) and bool(v.strip())

def parse_ts(v):
    if not nonempty_str(v):
        return None, "MISSING_TIMESTAMP"
    s = v.strip()
    try:
        dt = datetime.fromisoformat(s[:-1] + "+00:00" if s.endswith(("Z", "z")) else s)
    except ValueError:
        return None, "INVALID_TIMESTAMP"
    if dt.tzinfo is None or dt.utcoffset() is None:
        return None, "MISSING_TIMEZONE"
    return dt, None

def secret_scan(obj):
    hits = []
    if isinstance(obj, dict):
        for k, v in obj.items():
            if str(k).lower() in SECRET_KEYS and isinstance(v, str) and v.strip().lower() not in PLACEHOLDERS:
                hits.append("SECRET_LITERAL")
            hits += secret_scan(v)
    elif isinstance(obj, list):
        for v in obj:
            hits += secret_scan(v)
    elif isinstance(obj, str) and SECRET_RE.search(obj):
        hits.append("SECRET_LITERAL")
    return hits

def check_receipt(r):
    codes = []
    if not isinstance(r, dict):
        return ["INVALID_STRUCTURE"]
    if not nonempty_str(first(r, ACTOR_KEYS)):
        codes.append("MISSING_ACTOR")
    if not nonempty_str(first(r, SCOPE_KEYS)):
        codes.append("MISSING_SCOPE")
    _, err = parse_ts(first(r, TIME_KEYS))
    if err:
        codes.append(err)
    status = first(r, STATUS_KEYS)
    if not nonempty_str(status):
        codes.append("MISSING_COMPLETION_STATUS")
    elif status.strip().lower() not in COMPLETED:
        codes.append("INCOMPLETE_STATUS")
    codes += secret_scan(r)
    return codes

def receipts_of(data):
    if isinstance(data, dict) and isinstance(data.get("receipts"), list):
        return data["receipts"]
    if isinstance(data, list):
        return data
    if isinstance(data, dict):
        return [data]
    return None

def main(argv):
    if len(argv) != 2:
        print("usage: i430_data_deletion_receipt_guard.py <receipts.json>", file=sys.stderr)
        return 2
    try:
        with open(argv[1], encoding="utf-8") as f:
            data = json.load(f)
    except (OSError, ValueError) as e:
        print(f"ERROR cannot read input: {type(e).__name__}", file=sys.stderr)
        return 2
    receipts = receipts_of(data)
    if receipts is None:
        print("FAIL INVALID_STRUCTURE")
        return 1
    if not receipts:
        print("FAIL EMPTY_RECEIPTS")
        return 1
    all_codes = []
    for i, r in enumerate(receipts):
        for c in check_receipt(r):
            all_codes.append(c)
            print(f"FAIL receipt[{i}] {c}")
    if all_codes:
        return 1
    print(f"OK {len(receipts)} receipt(s)")
    return 0

if __name__ == "__main__":
    sys.exit(main(sys.argv))
