"""I-210 message-order guard (Muse 9). Fail-closed, stdlib only, no network.

Validates an ordered list of messages per conversation:
- seq must be a positive int (bool rejected), strictly increasing per conversation
- duplicate seq or duplicate id (when present) is a violation
- gaps in seq are violations unless allow_gaps=True
- optional numeric ts must be finite and non-decreasing per conversation
Unknown/malformed input raises ValueError (fail closed), never a silent pass.
"""
from __future__ import annotations
import argparse, json, math, sys
from dataclasses import dataclass, field

@dataclass
class Report:
    ok: bool
    violations: list = field(default_factory=list)
    checked: int = 0
    conversations: int = 0

def _is_int(v): return isinstance(v, int) and not isinstance(v, bool)

def check(messages, allow_gaps=False):
    if not isinstance(messages, list) or not messages:
        raise ValueError("messages must be a non-empty list")
    last_seq, last_ts, seen_ids = {}, {}, set()
    violations = []
    for i, m in enumerate(messages):
        if not isinstance(m, dict):
            raise ValueError(f"message {i} is not an object")
        conv = m.get("conversation_id", m.get("group_id", "default"))
        if not isinstance(conv, str) or not conv:
            raise ValueError(f"message {i} has invalid conversation_id")
        seq = m.get("seq")
        if not _is_int(seq) or seq <= 0:
            raise ValueError(f"message {i} has invalid seq: {seq!r}")
        mid = m.get("id")
        if mid is not None:
            if not isinstance(mid, (str, int)) or isinstance(mid, bool) or str(mid) == "":
                raise ValueError(f"message {i} has invalid id")
            key = (conv, str(mid))
            if key in seen_ids:
                violations.append(f"{conv}: duplicate id {mid!r} at index {i}")
            seen_ids.add(key)
        ts = m.get("ts")
        if ts is not None:
            if not isinstance(ts, (int, float)) or isinstance(ts, bool):
                raise ValueError(f"message {i} has invalid ts")
            if isinstance(ts, float) and not math.isfinite(ts):
                raise ValueError(f"message {i} has non-finite ts")
            if conv in last_ts and ts < last_ts[conv]:
                violations.append(f"{conv}: ts goes backwards at seq {seq}")
            last_ts[conv] = ts
        if conv in last_seq:
            prev = last_seq[conv]
            if seq == prev:
                violations.append(f"{conv}: duplicate seq {seq} at index {i}")
            elif seq < prev:
                violations.append(f"{conv}: out of order seq {seq} after {prev} at index {i}")
            elif seq > prev + 1 and not allow_gaps:
                violations.append(f"{conv}: gap seq {prev} -> {seq} (missing {prev+1}..{seq-1})")
        last_seq[conv] = seq
    return Report(ok=not violations, violations=violations,
                  checked=len(messages), conversations=len(last_seq))

def main(argv=None):
    p = argparse.ArgumentParser(description="Validate message ordering (fail-closed).")
    p.add_argument("file", help="JSON file: list, or {\"messages\": [...]}")
    p.add_argument("--allow-gaps", action="store_true")
    a = p.parse_args(argv)
    try:
        with open(a.file, encoding="utf-8") as f:
            data = json.load(f)
        msgs = data.get("messages") if isinstance(data, dict) else data
        r = check(msgs, allow_gaps=a.allow_gaps)
    except (OSError, ValueError, json.JSONDecodeError) as e:
        print(f"ERROR: {e}", file=sys.stderr); return 2
    if r.ok:
        print(f"OK: {r.checked} messages, {r.conversations} conversation(s), order valid")
        return 0
    for v in r.violations: print(f"FAIL: {v}")
    return 1

if __name__ == "__main__":
    raise SystemExit(main())
