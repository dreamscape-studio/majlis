#!/usr/bin/env python3
"""Verify I-537 unknown-rows classification file. Exit 0 pass, 1 fail, 2 usage/io."""
import json, re, sys
EXPECTED = {"I-229": "NOT_DONE_YET", "I-232": "BLOCKED"}
def main(argv):
    if len(argv) != 2:
        print("usage: verify_unknown_rows.py <rows.json>", file=sys.stderr); return 2
    try:
        data = json.loads(open(argv[1], encoding="utf-8").read())
    except Exception as e:
        print(f"FAIL unreadable: {e}"); return 2
    errors = []
    rows = data.get("rows") if isinstance(data, dict) else None
    if not isinstance(rows, list):
        print("FAIL rows missing"); return 1
    ids = [r.get("id") for r in rows if isinstance(r, dict)]
    if ids != ["I-229", "I-232"]:
        errors.append(f"ids must be exactly [I-229, I-232] in order, got {ids}")
    for r in rows:
        if not isinstance(r, dict): errors.append("row not object"); continue
        rid = r.get("id")
        if EXPECTED.get(rid) != r.get("classification"):
            errors.append(f"{rid} classification must be {EXPECTED.get(rid)}, got {r.get('classification')}")
        for field in ("source", "reason", "owner", "next_step"):
            v = r.get(field)
            if not isinstance(v, str) or len(v.strip()) < 10:
                errors.append(f"{rid} {field} missing or too short")
        if isinstance(r.get("source"), str) and not re.search(r"seq \d+", r["source"]):
            errors.append(f"{rid} source lacks seq reference")
    nt = data.get("not_tested") or {}
    blocked_ids = [x.get("id") for x in nt.get("blocked", []) if isinstance(x, dict)]
    if blocked_ids != ["I-232"]:
        errors.append(f"not_tested.blocked must be [I-232], got {blocked_ids}")
    for x in nt.get("blocked", []) + nt.get("not_done_yet", []):
        for field in ("owner", "next_step"):
            if not str(x.get(field, "")).strip():
                errors.append(f"not_tested {x.get('id')} lacks {field}")
    if errors:
        for e in errors: print("FAIL", e)
        return 1
    print("PASS rows=2 blocked=1 not_done_yet=1")
    return 0
if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
