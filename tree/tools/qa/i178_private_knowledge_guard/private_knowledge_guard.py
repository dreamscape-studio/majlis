#!/usr/bin/env python3
"""I-178 private-knowledge proof guard (stdlib only, no network).

Fails closed when a delivery/status text lacks proof of the agent's
private knowledge file: its name, its size in bytes, and its stamp,
or when the private knowledge file equals the status file.

Exit codes: 0 = pass, 1 = proof failed (issue codes printed),
2 = invalid input (unreadable / non-UTF-8 / oversized / deeply nested /
bad arguments). Output contains only fixed safe tokens; untrusted
values from the checked text are never echoed.
"""
import argparse
import json
import re
import sys
from datetime import date, datetime, timezone

MAX_BYTES_DEFAULT = 2_000_000
MAX_DEPTH = 200
MAX_LINE = 100_000

# Arabic-Indic and Eastern Arabic digits -> ASCII, for size/stamp parsing.
_DIGITS = {ord(c): str(i) for i, c in enumerate("٠١٢٣٤٥٦٧٨٩")}
_DIGITS.update({ord(c): str(i) for i, c in enumerate("۰۱۲۳۴۵۶۷۸۹")})

_NAME_RE = re.compile(r"([A-Za-z0-9][A-Za-z0-9._\-]*\.[A-Za-z0-9]{1,10})")
_PRIVATE_LABEL = re.compile(
    r"(private[\s\-_]*(?:agent[\s\-_]*)?knowledge(?:[\s\-_]*file)?|"
    r"agent[\s\-_]*knowledge(?:[\s\-_]*file)?|"
    r"ملف\s+المعرفة\s+الخاصة|المعرفة\s+الخاصة|ملف\s+المعرفة)",
    re.IGNORECASE,
)
_STATUS_LABEL = re.compile(
    r"(status(?:[\s\-_]*file)?|ملف\s+الحالة|الحالة\s*:)", re.IGNORECASE
)
_SIZE_LABEL = re.compile(
    r"(private[\s\-_]*knowledge[\s\-_]*size|knowledge[\s\-_]*size|size|الحجم)",
    re.IGNORECASE,
)
_STAMP_LABEL = re.compile(
    r"(private[\s\-_]*knowledge[\s\-_]*(?:stamp|updated)|stamp|updated(?:[\s\-_]*at)?|"
    r"last[\s\-_]*updated|الختم|الطابع(?:\s+الزمني)?|تاريخ\s+التحديث|آخر\s+تحديث)",
    re.IGNORECASE,
)
_BYTES_RE = re.compile(
    r"(?<![0-9.])([0-9][0-9,_ ]*?)\s*(bytes?|B|بايت)\b", re.IGNORECASE
)
# A number right after a size label with no bytes unit (or a wrong unit).
_SIZE_VALUE_RE = re.compile(
    r"[:=]?\s*([0-9][0-9,_]*(?:\.[0-9]+)?)\s*([A-Za-z]{1,6}|بايت)?"
)
_STAMP_PATTERNS = [
    # ISO datetime with T or space, optional seconds/fraction/zone.
    re.compile(
        r"\b(\d{4})-(\d{2})-(\d{2})[T ](\d{2}):(\d{2})"
        r"(?::(\d{2})(?:\.\d+)?)?\s*(Z|[+-]\d{2}:?\d{2}|[A-Z]{2,5})?\b"
    ),
    # ISO date.
    re.compile(r"\b(\d{4})-(\d{2})-(\d{2})\b"),
    # Slash date YYYY/MM/DD with optional time.
    re.compile(r"\b(\d{4})/(\d{2})/(\d{2})(?:[T ](\d{2}):(\d{2})(?::(\d{2}))?)?\b"),
    # DD-MM-YYYY (unambiguous only when first part > 12 is NOT required;
    # documented as day-first).
    re.compile(r"\b(\d{2})-(\d{2})-(\d{4})\b"),
]


class InvalidInput(Exception):
    def __init__(self, code):
        self.code = code


def _norm_digits(text):
    return text.translate(_DIGITS)


def _basename(name):
    return name.replace("\\", "/").rstrip("/").rsplit("/", 1)[-1]


def _check_shape(text):
    if "\x00" in text:
        raise InvalidInput("NUL_BYTE")
    depth = 0
    pairs = {"{": "}", "[": "]", "(": ")"}
    closers = set(pairs.values())
    for line in text.splitlines():
        if len(line) > MAX_LINE:
            raise InvalidInput("LINE_TOO_LONG")
    for ch in text:
        if ch in pairs:
            depth += 1
            if depth > MAX_DEPTH:
                raise InvalidInput("DEEP_NESTING")
        elif ch in closers:
            depth = max(0, depth - 1)


def _labelled_names(lines, label_re):
    names = []
    for line in lines:
        if label_re.search(line):
            for m in _NAME_RE.finditer(line):
                names.append(_basename(m.group(1)))
    return names


def _parse_stamp_value(raw):
    """Return a normalized stamp string, or None if not a valid stamp."""
    raw = _norm_digits(raw.strip())
    # Epoch seconds (labelled context only; caller ensures that).
    if re.fullmatch(r"\d{10}", raw):
        try:
            dt = datetime.fromtimestamp(int(raw), tz=timezone.utc)
        except (OverflowError, OSError, ValueError):
            return None
        return dt.strftime("%Y-%m-%dT%H:%M:%SZ")
    for idx, pat in enumerate(_STAMP_PATTERNS):
        m = pat.search(raw)
        if not m:
            continue
        g = m.groups()
        try:
            if idx == 3:  # DD-MM-YYYY
                d = date(int(g[2]), int(g[1]), int(g[0]))
                return d.isoformat()
            if idx == 1:  # ISO date
                return date(int(g[0]), int(g[1]), int(g[2])).isoformat()
            if g[3] is None:  # slash date without a time
                return date(int(g[0]), int(g[1]), int(g[2])).isoformat()
            # datetime forms
            hh, mm = int(g[3]), int(g[4])
            ss = int(g[5]) if g[5] else 0
            dt = datetime(int(g[0]), int(g[1]), int(g[2]), hh, mm, ss)
            return dt.strftime("%Y-%m-%dT%H:%M:%S")
        except ValueError:
            return "INVALID"
    return None


def _find_stamps(lines, private_names):
    """Return (valid_stamps:set, saw_invalid:bool, saw_label:bool)."""
    stamps, invalid, labelled = set(), False, False
    lowered = {n.lower() for n in private_names}
    for line in lines:
        is_label = bool(_STAMP_LABEL.search(line))
        on_name_line = any(n in line.lower() for n in lowered)
        if not (is_label or on_name_line):
            continue
        if is_label:
            labelled = True
        norm = _norm_digits(line)
        found = None
        for pat in _STAMP_PATTERNS:
            m = pat.search(norm)
            if m:
                found = _parse_stamp_value(m.group(0))
                break
        if found is None and is_label:
            # Epoch or a labelled value that is not a stamp at all.
            tail = _STAMP_LABEL.sub("", norm, count=1)
            m = re.search(r"\b\d{10}\b", tail)
            if m:
                found = _parse_stamp_value(m.group(0))
            elif re.search(r"[:=]\s*\S", tail):
                invalid = True
        if found == "INVALID":
            invalid = True
        elif found:
            stamps.add(found)
    return stamps, invalid, labelled


def check_text(text, private_name=None, status_name=None):
    """Return a sorted list of issue codes; empty list means pass."""
    if not isinstance(text, str):
        raise InvalidInput("NOT_TEXT")
    _check_shape(text)
    lines = text.splitlines()
    issues = []

    # --- private knowledge file name ---
    names = _labelled_names(lines, _PRIVATE_LABEL)
    # A status-labelled line must not double as the private proof: drop
    # names that only appear on lines also labelled as status, unless the
    # line separately labels them private.
    if private_name:
        want = _basename(private_name)
        if any(n.lower() == want.lower() for n in names) or \
                want.lower() in text.lower():
            names = [want]
        else:
            names = []
    distinct_names = {n.lower() for n in names}
    if not distinct_names:
        issues.append("MISSING_PRIVATE_NAME")
    elif len(distinct_names) > 1:
        issues.append("CONFLICTING_PRIVATE_NAME")

    # --- status file name / equality ---
    status_names = _labelled_names(lines, _STATUS_LABEL)
    if status_name:
        status_names.append(_basename(status_name))
    # Names on a line labelled both private and status count for both,
    # which is exactly the equality trap this guard exists to catch.
    if distinct_names and status_names:
        if distinct_names & {s.lower() for s in status_names}:
            issues.append("PRIVATE_EQUALS_STATUS")

    # --- size in bytes ---
    sizes = set()
    size_without_unit = False
    size_invalid = False
    lowered = distinct_names
    for line in lines:
        norm = _norm_digits(line)
        is_size_label = bool(_SIZE_LABEL.search(line))
        on_name_line = any(n in line.lower() for n in lowered)
        if not (is_size_label or on_name_line):
            continue
        # Do not harvest e.g. a zip size from a line that is only about
        # another artefact: a size-labelled line mentioning zip/archive
        # and not the private file is not private proof.
        if is_size_label and not on_name_line and \
                re.search(r"\b(zip|archive|delivery|report)\b", line, re.I) and \
                not _PRIVATE_LABEL.search(line):
            continue
        byte_hits = list(_BYTES_RE.finditer(norm))
        if byte_hits:
            for m in byte_hits:
                digits = re.sub(r"[^0-9]", "", m.group(1))
                if not digits or int(digits) <= 0:
                    size_invalid = True
                else:
                    sizes.add(int(digits))
        elif is_size_label:
            tail = _SIZE_LABEL.sub("", norm, count=1)
            m = _SIZE_VALUE_RE.search(tail)
            if m and m.group(1):
                if "." in m.group(1) or (m.group(2) and
                                         m.group(2).lower() not in ("b", "byte", "bytes")):
                    size_without_unit = True
                else:
                    size_without_unit = True
    if not sizes:
        issues.append("SIZE_WITHOUT_BYTES_UNIT" if size_without_unit
                      else "MISSING_SIZE_BYTES")
    elif len(sizes) > 1:
        issues.append("CONFLICTING_SIZE_BYTES")
    if size_invalid and not sizes:
        issues.append("SIZE_INVALID")

    # --- stamp ---
    stamps, stamp_invalid, _labelled = _find_stamps(lines, names)
    # Date-only and datetime stamps for the same day are not a conflict.
    days = {s[:10] for s in stamps}
    if not stamps:
        issues.append("STAMP_INVALID" if stamp_invalid else "MISSING_STAMP")
    elif len(days) > 1:
        issues.append("CONFLICTING_STAMP")
    elif stamp_invalid:
        issues.append("STAMP_INVALID")

    return sorted(set(issues))


class _Parser(argparse.ArgumentParser):
    def error(self, message):  # never echo untrusted argument values
        print("INVALID_INPUT:BAD_ARGUMENTS")
        raise SystemExit(2)


def main(argv=None):
    parser = _Parser(prog="private_knowledge_guard.py")
    parser.add_argument("path", nargs="?", default="-",
                        help="text file to check, or - / omitted for stdin")
    parser.add_argument("--private-name", default=None,
                        help="expected private knowledge file name")
    parser.add_argument("--status-name", default=None,
                        help="status file name the private file must differ from")
    parser.add_argument("--max-bytes", type=int, default=MAX_BYTES_DEFAULT)
    parser.add_argument("--json", action="store_true")
    try:
        args = parser.parse_args(argv)
    except SystemExit as exc:
        return int(exc.code or 0)
    try:
        if args.max_bytes <= 0:
            raise InvalidInput("BAD_ARGUMENTS")
        if args.path == "-":
            raw = sys.stdin.buffer.read(args.max_bytes + 1)
        else:
            with open(args.path, "rb") as fh:
                raw = fh.read(args.max_bytes + 1)
        if len(raw) > args.max_bytes:
            raise InvalidInput("INPUT_TOO_LARGE")
        try:
            text = raw.decode("utf-8")
        except UnicodeDecodeError:
            raise InvalidInput("NOT_UTF8")
        issues = check_text(text, args.private_name, args.status_name)
    except InvalidInput as exc:
        if args.json:
            print(json.dumps({"result": "invalid", "issues": [exc.code]}))
        else:
            print("INVALID_INPUT:" + exc.code)
        return 2
    except (OSError, ValueError):
        if args.json:
            print(json.dumps({"result": "invalid", "issues": ["UNREADABLE"]}))
        else:
            print("INVALID_INPUT:UNREADABLE")
        return 2
    if issues:
        if args.json:
            print(json.dumps({"result": "fail", "issues": issues}))
        else:
            print("FAIL " + " ".join(issues))
        return 1
    if args.json:
        print(json.dumps({"result": "pass", "issues": []}))
    else:
        print("PASS")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except BrokenPipeError:
        sys.exit(2)
    except Exception:  # fail closed, no traceback, no untrusted echo
        print("INVALID_INPUT:INTERNAL")
        sys.exit(2)
