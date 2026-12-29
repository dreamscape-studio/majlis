#!/usr/bin/env python3
"""I-481: seq order guard for delivery reports (fail closed).

Scans one report for `seq N` mentions in document order and fails when a
value repeats (DUPLICATE_SEQ) or goes backwards (DECREASING_SEQ), or when
no seq mention exists at all (NO_SEQ). Exit 0 strictly increasing,
1 violation/malformed, 2 usage or unreadable input (including bad UTF-8).
"""
import re, sys
from pathlib import Path

SEQ = re.compile(r"\bseq\s*[:=#]?\s*(\d+)\b", re.I)

def check(text):
    values = [int(x) for x in SEQ.findall(text)]
    if not values:
        return 1, "FAIL NO_SEQ: report carries no seq mention"
    for prev, cur in zip(values, values[1:]):
        if cur == prev:
            return 1, f"FAIL DUPLICATE_SEQ: seq {cur} repeats after seq {prev}"
        if cur < prev:
            return 1, f"FAIL DECREASING_SEQ: seq {cur} follows seq {prev}"
    return 0, f"OK SEQ_ORDER: {len(values)} seq mentions strictly increasing, {values[0]}..{values[-1]}"

def main(argv):
    if len(argv) > 2 or (len(argv) == 2 and argv[1] in ("-h", "--help")):
        print("usage: seq_order_guard.py [REPORT.md]")
        return 0 if len(argv) == 2 else 2
    if len(argv) == 1:
        print("usage: seq_order_guard.py REPORT.md")
        return 2
    path = Path(argv[1])
    try:
        text = path.read_text(encoding="utf-8")
    except OSError as e:
        print(f"ERROR UNREADABLE: {path}: {e.strerror or e}")
        return 2
    except UnicodeDecodeError as e:
        print(f"ERROR UNREADABLE: {path}: invalid UTF-8 at byte {e.start}")
        return 2
    code, msg = check(text)
    print(msg)
    return code

if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
