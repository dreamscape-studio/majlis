#!/usr/bin/env python3
"""I-482: MERGE-QUEUE header freshness guard (fail closed).

Compares the seq in the MERGE-QUEUE header (first non-empty line) with the
newest seq mentioned in the updates below it. Fails when the header lags.
Exit 0 fresh, 1 stale/malformed, 2 usage or unreadable input.
"""
import re, sys
from pathlib import Path

SEQ = re.compile(r"\bseq\s*[:=#]?\s*(\d+)\b", re.I)

def check(text):
    lines = text.splitlines()
    header_idx = next((i for i, l in enumerate(lines) if l.strip()), None)
    if header_idx is None:
        return 1, "FAIL EMPTY_FILE: no header line"
    header = lines[header_idx]
    if "MERGE-QUEUE" not in header.upper():
        return 1, "FAIL HEADER_MISSING: first line is not a MERGE-QUEUE header"
    m = SEQ.search(header)
    if not m:
        return 1, "FAIL HEADER_SEQ_MISSING: header carries no seq"
    header_seq = int(m.group(1))
    updates = [int(x) for l in lines[header_idx+1:] for x in SEQ.findall(l)]
    if not updates:
        return 1, f"FAIL NO_UPDATE_SEQ: header seq {header_seq}, no update seq below"
    latest = max(updates)
    if header_seq < latest:
        return 1, f"FAIL STALE_HEADER: header seq {header_seq} lags latest update seq {latest}"
    return 0, f"OK FRESH_HEADER: header seq {header_seq} >= latest update seq {latest}"

def main(argv):
    if len(argv) > 2 or (len(argv) == 2 and argv[1] in ("-h", "--help")):
        print("usage: merge_queue_freshness_guard.py [MERGE-QUEUE.md]")
        return 0 if len(argv) == 2 else 2
    path = Path(argv[1]) if len(argv) == 2 else Path("MERGE-QUEUE.md")
    try:
        text = path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as e:
        print(f"ERROR UNREADABLE: {path}: {getattr(e, 'strerror', None) or e}")
        return 2
    code, msg = check(text)
    print(msg)
    return code

if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
