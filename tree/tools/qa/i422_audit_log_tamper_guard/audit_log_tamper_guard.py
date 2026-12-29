#!/usr/bin/env python3
"""Read-only guard for audit-log tamper evidence (I-422).

Input: JSON Lines, one audit entry per line, each an object with
integer ``seq`` (starting anywhere, then +1 each line), ``prev``
(the previous entry's ``hash``, or "GENESIS" on the first line),
``event`` (string), and ``hash`` = sha256 of the canonical JSON of
{seq, prev, event} (sorted keys, compact separators, UTF-8).

Any edit breaks the entry hash, any deletion breaks the seq run and
the prev link, and any reorder breaks seq order and the prev link:
all fail closed. A literal secret anywhere is rejected and never
echoed. Exit 0 clean, 1 violations, 2 missing/empty/non-UTF-8
input (2 beats 1 in a batch). JSON output, codes only.
"""
import hashlib
import json
import re
import sys
from pathlib import Path

SECRET_LITERAL = re.compile(
    r"((?:\w+[_-])?(?:secret|token|password|key))\s*[:=]\s*['\"]([^'\"]{4,})['\"]",
    re.I)
JSON_SECRET_LITERAL = re.compile(
    r'"(?:\w+[_-])?(?:secret|token|password|api_key|private_key|key)"'
    r'\s*:\s*"([^"]{4,})"', re.I)
PLACEHOLDER = re.compile(r"^\$\{|^<|placeholder|example|changeme|redacted|xxx", re.I)
GENESIS = "GENESIS"


def entry_hash(seq, prev, event):
    canonical = json.dumps({"seq": seq, "prev": prev, "event": event},
                           sort_keys=True, separators=(",", ":"),
                           ensure_ascii=False)
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def check_text(text):
    codes = []

    def add(code):
        if code not in codes:
            codes.append(code)

    for m in list(SECRET_LITERAL.finditer(text)) + list(
            JSON_SECRET_LITERAL.finditer(text)):
        if not PLACEHOLDER.search(m.group(m.lastindex).strip()):
            add("SECRET_LITERAL")
            break
    entries = []
    for line in text.splitlines():
        if not line.strip():
            continue
        try:
            entry = json.loads(line)
        except ValueError:
            add("AUDIT_ENTRY_MALFORMED")
            continue
        if (not isinstance(entry, dict)
                or not isinstance(entry.get("seq"), int)
                or isinstance(entry.get("seq"), bool)
                or not isinstance(entry.get("prev"), str)
                or not isinstance(entry.get("event"), str)
                or not isinstance(entry.get("hash"), str)):
            add("AUDIT_ENTRY_MALFORMED")
            continue
        entries.append(entry)
    if not entries:
        add("AUDIT_ENTRY_MALFORMED")
        return codes
    prev_hash = GENESIS
    prev_seq = None
    for entry in entries:
        if prev_seq is not None:
            if entry["seq"] <= prev_seq:
                add("AUDIT_ORDER_BROKEN")
            elif entry["seq"] > prev_seq + 1:
                add("AUDIT_ENTRY_MISSING")
        if entry["prev"] != prev_hash:
            add("AUDIT_CHAIN_BROKEN")
        if entry["hash"] != entry_hash(entry["seq"], entry["prev"],
                                        entry["event"]):
            add("AUDIT_HASH_MISMATCH")
        prev_hash = entry["hash"]
        prev_seq = entry["seq"]
    return codes


def main(argv):
    if not argv:
        print(json.dumps({"error": "usage: audit_log_tamper_guard.py <file>..."}))
        return 2
    results, worst = [], 0
    for name in argv:
        try:
            raw = Path(name).read_bytes()
            if not raw.strip():
                raise ValueError("empty")
            text = raw.decode("utf-8")
        except (OSError, ValueError, UnicodeDecodeError):
            results.append({"file": name, "codes": ["UNREADABLE_INPUT"]})
            worst = 2
            continue
        codes = check_text(text)
        results.append({"file": name, "codes": codes})
        if codes and worst == 0:
            worst = 1
    print(json.dumps({"checked": len(argv), "results": results},
                     ensure_ascii=False))
    return worst


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
