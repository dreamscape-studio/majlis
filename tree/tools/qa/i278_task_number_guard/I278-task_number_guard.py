#!/usr/bin/env python3
"""I-278: performance/limits near 100000 and undocumented-format
hardening of the I-277 task-number guard (same path, same contract).

Reads a delivery list or a file manifest (JSON or plain text) and
fails closed on duplicate/gap/non-canonical I-task numbers exactly
as I-277 did (including R1 unattributed-vs-attributed claims, R2
malformed-JSON-shape input errors, R3 only I-00 exactly reserved),
plus the I-278 limits, each an explicit fail-closed bound:

  * at most MAX_ENTRIES (100000) entries and MAX_DECLARED_GAPS
    (100000) declared gaps; more is an input error (exit 2);
  * at most MAX_INPUT_BYTES (16 MiB) of input, read as bytes and
    decoded UTF-8 (a BOM is stripped); undecodable input, NUL or
    other control characters are input errors (exit 2);
  * each entry at most MAX_ENTRY_CHARS (4096) characters, and an
    I-number at most MAX_DIGITS (9) digits -- a longer digit run is
    R-NONCANONICAL, never an int() crash (I-277 tracebacked on a
    5000-digit number and printed no JSON);
  * range span hi-lo at most MAX_SPAN (100000); range bounds and
    declared gaps must be positive task numbers (I-277 emitted
    R-GAP for I--2 under --start -2);
  * duplicate detection is linear: claim counts/owner sets, not a
    rescanned list (I-277 took 1.66s for 20000 bare duplicates of
    one number, quadratic);
  * gap violations are listed up to MAX_GAP_LISTED (100), then one
    R-GAP-SUMMARY with the total count (I-277 printed 9.3 MB of
    R-GAP violations for span 100000 with two present numbers);
  * violation "entry" text is truncated to 200 characters.

Undocumented input formats fail closed instead of being silently
reinterpreted (all silently accepted by I-277 unless noted):
CSV/semicolon/tab-separated lines, URLs, inline "#" comments,
YAML-style "- item" / "key:" lines (R-UNSUPPORTED-FORMAT);
duplicate JSON object keys, unknown JSON fields, several of
deliveries/entries/files at once, several id keys in one delivery
object, unknown range keys (input error, exit 2); NDJSON and
deeply nested JSON (input error, exit 2, no traceback).
Only ASCII digits form an I-number. Accepted aliases, now
documented: I262 / i-262 / I-262, owner spellings Muse 19 /
MUSE19 / Muse_19 / muse-19, sha256 manifest lines, "#" comment
lines, CRLF, paths such as staging/I262-MUSE13-a.py.

Exit codes: 0 = pass, 1 = violations found, 2 = input error.
Output is a single JSON object on stdout in every case.
"""
import argparse
import json
import re
import sys

MAX_SPAN = 100000
MAX_ENTRIES = 100000
MAX_DECLARED_GAPS = 100000
MAX_INPUT_BYTES = 16 * 1024 * 1024
MAX_ENTRY_CHARS = 4096
MAX_DIGITS = 9
MAX_TASK_NUMBER = 999999999
MAX_GAP_LISTED = 100
ENTRY_ECHO_CHARS = 200

ID_RE = re.compile(r"(?<![A-Za-z0-9])I-?([0-9]+)(?![0-9])", re.IGNORECASE)
OWNER_RE = re.compile(r"MUSE[\s_-]?([0-9]+)", re.IGNORECASE)
GAP_RE = re.compile(r"declared[_ -]?gap[s]?\s*[:=]?\s*(.*)$", re.IGNORECASE)
BARE_RE = re.compile(r"^\s*I-?[0-9]+\s*$", re.IGNORECASE)
YAML_RE = re.compile(r"^(-\s|[A-Za-z_][A-Za-z0-9_]*\s*:)")
CONTROL_RE = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]")


def canonical(raw_digits):
    """Return (number, is_canonical). I-00 is reserved; I-0/I-0262 are not canonical."""
    if len(raw_digits) > MAX_DIGITS:
        return None, False
    n = int(raw_digits)
    if raw_digits == "00":
        return 0, True
    return n, raw_digits == str(n) and n > 0


def extract(entry):
    """All raw digit strings of I-ids in one entry (no int() on long runs)."""
    return [m.group(1) for m in ID_RE.finditer(entry)]


def owner_of(entry):
    m = OWNER_RE.search(entry)
    if not m or len(m.group(1)) > 6:
        return None
    return "Muse " + str(int(m.group(1)))


def unsupported_format(text):
    """A reason string if a text entry uses an undocumented format."""
    if "," in text or ";" in text or "\t" in text:
        return "comma/semicolon/tab-separated input is not a documented format"
    if "://" in text:
        return "URLs are not a documented format"
    if "#" in text:
        return "inline # comments are not a documented format"
    if YAML_RE.match(text):
        return "YAML-style lines are not a documented format"
    m = OWNER_RE.search(text)
    if m and len(m.group(1)) > 6:
        return "owner number has too many digits"
    return None


def parse_text(text):
    """Return (entries, declared_gaps). Entries are (kind, text)."""
    entries, gaps = [], []
    for line in text.splitlines():
        s = line.strip()
        if not s or s.startswith("#"):
            continue
        gm = GAP_RE.search(s)
        if gm and ("gap" in s.lower()):
            gaps += [_gap_number_from_raw(raw) for raw in extract(gm.group(1))]
            continue
        # sha256 manifest line: "<64 hex>  <filename>" (space or tab).
        s = re.sub(r"^[0-9a-fA-F]{64}[ \t]+\*?", "", s)
        entries.append(("bare" if BARE_RE.match(s) else "file", s))
    return entries, gaps


def _is_int(value):
    return isinstance(value, int) and not isinstance(value, bool)


def _gap_number_from_raw(raw):
    num, ok = canonical(raw)
    if not ok or num == 0:
        raise ValueError(f"declared gap I-{raw[:20]} is not canonical numbering")
    return num


def _gap_number(g):
    """One declared gap: a positive int, or a string naming one I-number."""
    if _is_int(g):
        if g <= 0 or g > MAX_TASK_NUMBER:
            raise ValueError(f"declared_gaps entry {g!r} is not a positive task number")
        return g
    if isinstance(g, str):
        found = extract(g)
        if len(found) != 1:
            raise ValueError(f"declared_gaps entry {g!r} must name exactly one I-number")
        return _gap_number_from_raw(found[0])
    raise ValueError(f"declared_gaps entry {g!r} must be an int or an I-number string")


def _no_duplicate_keys(pairs):
    obj = {}
    for key, value in pairs:
        if key in obj:
            raise ValueError(f"duplicate JSON key {key!r}")
        obj[key] = value
    return obj


def parse_json(text):
    """Return (entries, declared_gaps, start, end) or raise ValueError.

    Every field's type is checked before use, unknown fields and
    duplicate keys are rejected, so malformed or undocumented JSON
    is an input error (exit 2, one JSON object), never a traceback
    and never silently reinterpreted.
    """
    data = json.loads(text, object_pairs_hook=_no_duplicate_keys)
    gaps, start, end = [], None, None
    if isinstance(data, dict):
        unknown = set(data) - {"deliveries", "entries", "files",
                               "declared_gaps", "range"}
        if unknown:
            raise ValueError(f"unknown JSON fields: {sorted(unknown)}")
        raw_gaps = data.get("declared_gaps", [])
        if not isinstance(raw_gaps, list):
            raise ValueError("declared_gaps must be a list")
        gaps = [_gap_number(g) for g in raw_gaps]
        rng = data.get("range")
        if rng is not None:
            if not isinstance(rng, dict):
                raise ValueError("range must be an object with start/end")
            unknown = set(rng) - {"start", "end"}
            if unknown:
                raise ValueError(f"unknown range fields: {sorted(unknown)}")
            start, end = rng.get("start"), rng.get("end")
            for label, value in (("range.start", start), ("range.end", end)):
                if value is not None and (not _is_int(value)
                                          or not 1 <= value <= MAX_TASK_NUMBER):
                    raise ValueError(f"{label} must be a positive task number")
        present_keys = [k for k in ("deliveries", "entries", "files") if k in data]
        if not present_keys:
            raise ValueError("JSON object needs deliveries/entries/files")
        if len(present_keys) > 1:
            raise ValueError("JSON object must use only one of deliveries/entries/files")
        items = data[present_keys[0]]
        if not isinstance(items, list):
            raise ValueError("deliveries/entries/files must be a list")
    elif isinstance(data, list):
        items = data
    else:
        raise ValueError("JSON input must be a list or an object")
    entries = []
    for it in items:
        if isinstance(it, str):
            entries.append(("bare" if BARE_RE.match(it.strip()) else "file", it))
        elif isinstance(it, dict):
            unknown = set(it) - {"task", "task_id", "id", "owner"}
            if unknown:
                raise ValueError(f"unknown delivery fields: {sorted(unknown)}")
            id_keys = [k for k in ("task", "task_id", "id") if k in it]
            if not id_keys:
                raise ValueError("delivery object without task/task_id/id")
            if len(id_keys) > 1:
                raise ValueError("delivery object must use only one of task/task_id/id")
            task = it[id_keys[0]]
            if not isinstance(task, (str, int)) or isinstance(task, bool):
                raise ValueError("task/task_id/id must be a string or an integer")
            if _is_int(task) and not 1 <= task <= MAX_TASK_NUMBER:
                raise ValueError("task/task_id/id integer must be a positive task number")
            owner = it.get("owner") or ""
            if not isinstance(owner, str):
                raise ValueError("owner must be a string")
            if _is_int(task):
                task = f"I-{task}"
            entries.append(("delivery", f"{task} {owner}".strip()))
        else:
            raise ValueError("entries must be strings or objects")
    return entries, gaps, start, end


def _echo(text):
    return text if len(text) <= ENTRY_ECHO_CHARS else text[:ENTRY_ECHO_CHARS] + "…"


def check(entries, declared_gaps, start=None, end=None):
    violations, reserved = [], []
    entry_claims = {}    # number -> count of bare/delivery entries
    entry_owners = {}    # number -> owners named by those entries
    file_claims = {}     # number -> set of owners (None = unattributed)
    present = set()
    for kind, text in entries:
        if len(text) > MAX_ENTRY_CHARS:
            violations.append({"rule": "R-ENTRY-TOO-LONG", "entry": _echo(text),
                               "detail": f"entry exceeds {MAX_ENTRY_CHARS} characters"})
            continue
        if kind in ("bare", "file"):
            reason = unsupported_format(text)
            if reason:
                violations.append({"rule": "R-UNSUPPORTED-FORMAT",
                                   "entry": _echo(text), "detail": reason})
                continue
        raws = extract(text)
        if not raws:
            violations.append({"rule": "R-NO-ID", "entry": _echo(text),
                               "detail": "entry carries no I-number"})
            continue
        # One entry must name exactly one task number; a second distinct
        # number in the same entry is ambiguous and fails closed.
        nums = {canonical(raw)[0] for raw in raws}
        if len(nums) > 1:
            violations.append({"rule": "R-MULTI-ID", "entry": _echo(text),
                               "detail": "entry names several tasks: "
                                         f"{sorted(n for n in nums if n is not None)}"})
            continue
        raw = raws[0]
        if raw == "00":  # only I-00 exactly is the reserved merge gate
            reserved.append(_echo(text))
            continue
        num, ok = canonical(raw)
        if not ok:
            violations.append({"rule": "R-NONCANONICAL", "entry": _echo(text),
                               "detail": f"I-{raw[:20]} is not canonical numbering"})
            continue
        present.add(num)
        if kind in ("bare", "delivery"):
            # Each bare/delivery entry is its own claim: listing the
            # same number twice is a duplicate even for one owner.
            entry_claims[num] = entry_claims.get(num, 0) + 1
            if owner_of(text):
                entry_owners.setdefault(num, set()).add(owner_of(text))
        else:  # manifest file: group by owner (None = unattributed group)
            file_claims.setdefault(num, set()).add(owner_of(text))
    for num in sorted(set(entry_claims) | set(file_claims)):
        # The unattributed file group (owner None) is its own claim
        # and never merges with an attributed one (I-277 R1).
        owners = file_claims.get(num, set())
        claims = entry_claims.get(num, 0) + len(owners)
        if claims > 1:
            who = sorted({o for o in owners if o} | entry_owners.get(num, set()))
            if None in owners:
                who.append("unattributed")
            violations.append({
                "rule": "R-DUPLICATE", "task": f"I-{num}",
                "detail": f"I-{num} claimed {claims} times"
                          + (f" by {who}" if who else "")})
    if not present and not violations:
        violations.append({"rule": "R-EMPTY", "detail": "no I-task numbers found"})
    lo = start if start is not None else (min(present) if present else None)
    hi = end if end is not None else (max(present) if present else None)
    declared = set(declared_gaps)
    if lo is not None and hi is not None:
        if lo < 1 or hi < lo or hi - lo > MAX_SPAN:
            violations.append({"rule": "R-RANGE", "detail": f"bad range {lo}..{hi}"})
        else:
            missing = [n for n in range(lo, hi + 1)
                       if n not in present and n not in declared]
            for n in missing[:MAX_GAP_LISTED]:
                violations.append({"rule": "R-GAP", "task": f"I-{n}",
                                   "detail": f"I-{n} missing and not declared as a gap"})
            if len(missing) > MAX_GAP_LISTED:
                violations.append({
                    "rule": "R-GAP-SUMMARY",
                    "detail": f"{len(missing)} undeclared gaps in {lo}..{hi}; "
                              f"first {MAX_GAP_LISTED} listed as R-GAP"})
    for n in sorted(declared & present):
        violations.append({"rule": "R-GAP-PRESENT", "task": f"I-{n}",
                           "detail": f"I-{n} declared as a gap but present"})
    return {"ok": not violations, "present": [f"I-{n}" for n in sorted(present)],
            "declared_gaps": [f"I-{n}" for n in sorted(declared)],
            "reserved_ignored": reserved, "violations": violations}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("path", nargs="?", default="-", help="input file, or - for stdin")
    ap.add_argument("--declared-gap", action="append", default=[],
                    help="declare a gap, e.g. --declared-gap I-263 (repeatable)")
    ap.add_argument("--start", type=int, help="range start (default: smallest present)")
    ap.add_argument("--end", type=int, help="range end (default: largest present)")
    args = ap.parse_args(argv)
    try:
        for label, value in (("--start", args.start), ("--end", args.end)):
            if value is not None and not 1 <= value <= MAX_TASK_NUMBER:
                raise ValueError(f"{label} must be a positive task number")
        if args.path == "-":
            raw = sys.stdin.buffer.read(MAX_INPUT_BYTES + 1)
        else:
            with open(args.path, "rb") as fh:
                raw = fh.read(MAX_INPUT_BYTES + 1)
        if len(raw) > MAX_INPUT_BYTES:
            raise ValueError(f"input exceeds {MAX_INPUT_BYTES} bytes")
        try:
            text = raw.decode("utf-8-sig")
        except UnicodeDecodeError as exc:
            raise ValueError(f"input is not valid UTF-8: {exc}") from exc
        if CONTROL_RE.search(text):
            raise ValueError("input contains NUL or control characters")
        if not text.strip():
            raise ValueError("empty input")
        gaps, start, end = [], args.start, args.end
        if text.lstrip()[:1] in "[{":
            entries, gaps, jstart, jend = parse_json(text)
            start = args.start if args.start is not None else jstart
            end = args.end if args.end is not None else jend
        else:
            entries, gaps = parse_text(text)
        for g in args.declared_gap:
            gaps.append(_gap_number(g))
        if len(entries) > MAX_ENTRIES:
            raise ValueError(f"more than {MAX_ENTRIES} entries")
        if len(gaps) > MAX_DECLARED_GAPS:
            raise ValueError(f"more than {MAX_DECLARED_GAPS} declared gaps")
    except (OSError, ValueError, RecursionError) as exc:
        print(json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False))
        return 2
    result = check(entries, gaps, start, end)
    print(json.dumps(result, ensure_ascii=False))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
