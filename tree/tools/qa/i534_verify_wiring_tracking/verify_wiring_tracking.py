#!/usr/bin/env python3
"""Verify the I-534 wiring-tracking table: 21 rows I-228..I-248, allowed
status, seq evidence source, and next step with owner on every row.
Exit 0 = valid, 1 = violations, 2 = usage/io error."""
import re, sys
ALLOWED = {"مدمج", "مقبول على الدليل غير مدمج", "قيد المراجعة", "غير مبدوء", "محجوب"}
def check(text):
    errors, rows = [], {}
    for line in text.splitlines():
        m = re.match(r"\|\s*(I-\d+)\s*\|([^|]*)\|([^|]*)\|([^|]*)\|", line)
        if not m:
            continue
        num, status, source, nxt = (g.strip() for g in m.groups())
        if num in rows:
            errors.append(f"duplicate row {num}")
        rows[num] = (status, source, nxt)
        if status not in ALLOWED:
            errors.append(f"{num}: status not allowed: {status!r}")
        if not re.search(r"seq\s*\d+", source):
            errors.append(f"{num}: no seq evidence source")
        if len(nxt) < 5 or "—" not in nxt:
            errors.append(f"{num}: next step/owner missing")
    expected = {f"I-{n}" for n in range(228, 249)}
    for num in sorted(expected - rows.keys()):
        errors.append(f"missing row {num}")
    for num in sorted(rows.keys() - expected):
        errors.append(f"unexpected row {num}")
    return rows, errors
def main(argv):
    if len(argv) != 2:
        print("usage: verify_wiring_tracking.py <table.md>", file=sys.stderr); return 2
    try:
        text = open(argv[1], encoding="utf-8").read()
    except OSError as e:
        print(f"io error: {e}", file=sys.stderr); return 2
    rows, errors = check(text)
    for e in errors:
        print(f"ERROR {e}")
    print(f"rows={len(rows)} errors={len(errors)}")
    return 1 if errors else 0
if __name__ == "__main__":
    sys.exit(main(sys.argv))
