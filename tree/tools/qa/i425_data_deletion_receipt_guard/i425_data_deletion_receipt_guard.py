#!/usr/bin/env python3
"""I-425: fail-closed guard for data-deletion receipts.

A receipt must name its scope, actor, deletion timestamp, and a structured
post-deletion verification. Secret literals anywhere in the file are rejected
and never printed. Exit 0 clean, 1 violations, 2 missing/unparseable input.
"""
import json, re, sys
from datetime import datetime, timezone
from pathlib import Path

SECRET_FIELDS = {"secret","token","password","api_key","private_key"}
PLACEHOLDERS = {"", "redacted", "<redacted>", "***", "null", "none"}
SECRET_PATTERNS = [re.compile(r"Bearer\s+[A-Za-z0-9._\-]{8,}"),
                   re.compile(r"\bsk-[A-Za-z0-9]{8,}"),
                   re.compile(r"\bghp_[A-Za-z0-9]{8,}")]
PASS_RESULTS = {"verified","passed","pass","confirmed","ok"}

def parse_ts(v):
    if not isinstance(v, str) or not v.strip():
        return None
    s = v.strip().replace("Z", "+00:00")
    try:
        dt = datetime.fromisoformat(s)
    except ValueError:
        return None
    return dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)

def secret_in(obj):
    if isinstance(obj, dict):
        for k, v in obj.items():
            if str(k).lower() in SECRET_FIELDS and isinstance(v, str):
                val = v.strip()
                if val.lower() not in PLACEHOLDERS and not (val.startswith("${") and val.endswith("}")):
                    return True
            if secret_in(v):
                return True
    elif isinstance(obj, list):
        return any(secret_in(x) for x in obj)
    elif isinstance(obj, str):
        return any(p.search(obj) for p in SECRET_PATTERNS)
    return False

def check_receipt(r, idx, out):
    tag = f"receipt[{idx}]"
    if not isinstance(r, dict):
        out.append(f"INVALID_STRUCTURE {tag}"); return
    if not (isinstance(r.get("scope"), str) and r["scope"].strip()):
        out.append(f"MISSING_SCOPE {tag}")
    if not (isinstance(r.get("actor"), str) and r["actor"].strip()):
        out.append(f"MISSING_ACTOR {tag}")
    ts_raw = r.get("timestamp") or r.get("deleted_at")
    ts = parse_ts(ts_raw)
    if not ts_raw:
        out.append(f"MISSING_TIMESTAMP {tag}")
    elif ts is None:
        out.append(f"INVALID_TIMESTAMP {tag}")
    pv = r.get("post_verification")
    if not isinstance(pv, dict) or not pv:
        out.append(f"MISSING_POST_VERIFICATION {tag}"); return
    if str(pv.get("result","")).strip().lower() not in PASS_RESULTS:
        out.append(f"POST_VERIFICATION_FAILED {tag}")
    vts = parse_ts(pv.get("verified_at") or pv.get("timestamp"))
    if vts is None:
        out.append(f"INVALID_POST_VERIFICATION_TIMESTAMP {tag}")
    elif ts is not None and vts < ts:
        out.append(f"VERIFICATION_BEFORE_DELETION {tag}")

def main(argv):
    if len(argv) != 2:
        print("usage: i425_data_deletion_receipt_guard.py <receipts.json>"); return 2
    p = Path(argv[1])
    if not p.is_file():
        print(f"INPUT_NOT_FOUND {p.name}"); return 2
    try:
        data = json.loads(p.read_text(encoding="utf-8"))
    except (ValueError, UnicodeDecodeError):
        print("INPUT_UNPARSEABLE"); return 2
    receipts = data.get("receipts") if isinstance(data, dict) and "receipts" in data else data
    if isinstance(receipts, dict):
        receipts = [receipts]
    violations = []
    if secret_in(data):
        violations.append("SECRET_LITERAL")
    if not isinstance(receipts, list) or not receipts:
        violations.append("EMPTY_RECEIPTS")
    else:
        for i, r in enumerate(receipts):
            check_receipt(r, i, violations)
    if violations:
        for v in violations: print(v)
        return 1
    print(f"OK {len(receipts)} receipt(s)"); return 0

if __name__ == "__main__":
    sys.exit(main(sys.argv))
