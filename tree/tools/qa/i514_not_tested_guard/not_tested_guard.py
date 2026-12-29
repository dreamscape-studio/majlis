#!/usr/bin/env python3
"""I-514 NOT TESTED completeness guard.

A delivery message must carry a visible ``NOT TESTED`` section whose
every entry is classified ``BLOCKED`` or ``NOT DONE YET`` (Arabic
equivalents accepted).  Following the studio template in use:

* a ``BLOCKED`` entry must carry a real calendar date
  (``YYYY-MM-DD``, ASCII or Eastern Arabic digits), saying since when
  it is blocked;
* a ``NOT DONE YET`` entry must carry a non-placeholder ``owner:``
  (or ``المالك:``) and a non-placeholder ``next:`` (or
  ``الخطوة التالية:``).

A missing section, an empty or placeholder-only section, an
unclassified entry, or a missing date/owner/next is a finding
(exit 1) reported as JSON naming the entry line, never echoing the
message text.  Hidden text -- fenced code (closed or not), quote
lines, inline code, HTML comments -- never satisfies the section.
Wrapped continuation lines belong to the entry above them.
Unreadable input exits 2 with ``INPUT_UNREADABLE`` and no traceback.
Read-only, standard library only.
"""

import datetime
import json
import re
import sys

CODE_MISSING_SECTION = "NOT_TESTED_GUARD_MISSING_SECTION"
CODE_EMPTY_SECTION = "NOT_TESTED_GUARD_EMPTY_SECTION"
CODE_UNCLASSIFIED = "NOT_TESTED_GUARD_UNCLASSIFIED_ENTRY"
CODE_BLOCKED_WITHOUT_DATE = "NOT_TESTED_GUARD_BLOCKED_WITHOUT_DATE"
CODE_INVALID_DATE = "NOT_TESTED_GUARD_INVALID_DATE"
CODE_MISSING_OWNER = "NOT_TESTED_GUARD_MISSING_OWNER"
CODE_MISSING_NEXT = "NOT_TESTED_GUARD_MISSING_NEXT"
CODE_INPUT_UNREADABLE = "INPUT_UNREADABLE"

_PLACEHOLDERS = {
    "", ".", "..", "...", "…", "-", "—", "tbd", "todo", "n/a", "na",
    "unknown", "none", "null", "غير معروف", "لا يوجد", "قيد التحديد",
    "لاحقًا", "لاحقا",
}

_FENCE_RE = re.compile(r"^\s{0,3}(`{3,}|~{3,})")
_QUOTE_RE = re.compile(r"^\s{0,3}>")
_HEADER_RE = re.compile(
    r"^\s{0,3}(?:[-*•]\s*)?(?:#{1,6}\s*)?(?:\*\*|__)?\s*"
    r"(?:NOT\s+TESTED|غير\s+مُ?ختبَر|لم\s+يُ?ختبَر)"
    r"\s*(?::|：)?\s*(?:\*\*|__)?\s*(?::|：)?\s*(.*)$",
    re.IGNORECASE,
)
_BLOCKED_RE = re.compile(
    r"^\s{0,3}(?:[-*•]\s*)?(?:\*\*|__)?\s*"
    r"(?:BLOCKED|محظور|متعذر|عالق)"
    r"\s*(?::|：)?\s*(?:\*\*|__)?\s*(?::|：|-|—)?\s*(.*)$",
    re.IGNORECASE,
)
_NOT_DONE_RE = re.compile(
    r"^\s{0,3}(?:[-*•]\s*)?(?:\*\*|__)?\s*"
    r"(?:NOT\s+DONE\s+YET|لم\s+يُ?نجَ?ز\s+بعد|لم\s+يتم\s+بعد)"
    r"\s*(?::|：)?\s*(?:\*\*|__)?\s*(?::|：|-|—)?\s*(.*)$",
    re.IGNORECASE,
)
_BULLET_RE = re.compile(r"^\s{0,3}[-*•]\s+(.*)$")
_OWNER_RE = re.compile(
    r"(?:owner|المالك|المسؤول)\s*(?::|：)\s*([^؛;]+)",
    re.IGNORECASE,
)
_NEXT_RE = re.compile(
    r"(?:next|الخطوة\s+التالية|التالي)\s*(?::|：)\s*([^؛;]+)",
    re.IGNORECASE,
)
_DATE_RE = re.compile(r"(\d{4})[-/](\d{1,2})[-/](\d{1,2})")

_DIGITS = str.maketrans("٠١٢٣٤٥٦٧٨٩۰۱۲۳۴۵۶۷۸۹", "01234567890123456789")


def _strip_html_comments(text):
    out = []
    i = 0
    while True:
        start = text.find("<!--", i)
        if start == -1:
            out.append(text[i:])
            break
        out.append(text[i:start])
        end = text.find("-->", start + 4)
        if end == -1:  # unclosed comment hides to end of file
            break
        i = end + 3
    return "".join(out)


def _strip_inline_code(line):
    out = []
    i = 0
    while i < len(line):
        if line[i] == "`":
            j = i
            while j < len(line) and line[j] == "`":
                j += 1
            ticks = line[i:j]
            end = line.find(ticks, j)
            if end == -1:
                break
            i = end + len(ticks)
        else:
            out.append(line[i])
            i += 1
    return "".join(out)


def visible_lines(text):
    """Visible (lineno, line) pairs: no fences, quotes, inline code,
    or HTML comments.  An unclosed fence hides the rest of the file."""
    text = _strip_html_comments(text)
    kept = []
    fence = None
    for lineno, raw in enumerate(text.splitlines(), 1):
        match = _FENCE_RE.match(raw)
        if fence is not None:
            if match and match.group(1)[0] == fence[0] \
                    and len(match.group(1)) >= len(fence):
                fence = None
            continue
        if match:
            fence = match.group(1)
            continue
        if _QUOTE_RE.match(raw):
            continue
        kept.append((lineno, _strip_inline_code(raw)))
    return kept


def _is_placeholder(value):
    cleaned = value.strip().strip(" .。؛;،,").lower()
    return cleaned in _PLACEHOLDERS or len(cleaned) < 2


def _field_value(pattern, entry_text):
    match = pattern.search(entry_text)
    if not match:
        return None
    return match.group(1).strip()


def _check_blocked(entry_text, lineno, findings):
    normalized = entry_text.translate(_DIGITS)
    dates = _DATE_RE.findall(normalized)
    if not dates:
        findings.append({"code": CODE_BLOCKED_WITHOUT_DATE,
                         "line": lineno})
        return
    for year, month, day in dates:
        try:
            datetime.date(int(year), int(month), int(day))
        except ValueError:
            findings.append({"code": CODE_INVALID_DATE, "line": lineno})
            return


def _check_not_done(entry_text, lineno, findings):
    owner = _field_value(_OWNER_RE, entry_text)
    if owner is None or _is_placeholder(owner):
        findings.append({"code": CODE_MISSING_OWNER, "line": lineno})
    nxt = _field_value(_NEXT_RE, entry_text)
    if nxt is None or _is_placeholder(nxt):
        findings.append({"code": CODE_MISSING_NEXT, "line": lineno})


def check(text):
    """Return a list of findings; empty means the section is complete."""
    lines = visible_lines(text)
    header_index = None
    header_rest = ""
    for index, (lineno, line) in enumerate(lines):
        match = _HEADER_RE.match(line)
        if match:
            header_index = index
            header_rest = match.group(1).strip()
            header_lineno = lineno
            break
    if header_index is None:
        return [{"code": CODE_MISSING_SECTION}]

    # Collect entries: a labelled or bullet line starts an entry,
    # an immediately following non-blank line wraps into it.
    entries = []  # (kind, lineno, text) kind: blocked/not_done/other
    if header_rest:
        entries.append(["inline", header_lineno, header_rest])
    previous_was_entry_line = bool(header_rest)
    for lineno, line in lines[header_index + 1:]:
        stripped = line.strip()
        if not stripped:
            previous_was_entry_line = False
            continue
        blocked = _BLOCKED_RE.match(line)
        not_done = _NOT_DONE_RE.match(line)
        bullet = _BULLET_RE.match(line)
        if blocked:
            entries.append(["blocked", lineno, blocked.group(1)])
            previous_was_entry_line = True
        elif not_done:
            entries.append(["not_done", lineno, not_done.group(1)])
            previous_was_entry_line = True
        elif bullet:
            entries.append(["other", lineno, bullet.group(1)])
            previous_was_entry_line = True
        elif previous_was_entry_line and entries:
            entries[-1][2] += " " + stripped
        else:
            # A new paragraph after the section: not an entry.
            previous_was_entry_line = False

    findings = []
    # A placeholder-only section is empty, but a placeholder entry
    # beside a real one is still an entry: it must be classified and
    # carry its fields like any other, never filtered away (R1).
    if not entries or all(_is_placeholder(e[2].strip(" ."))
                           for e in entries):
        return [{"code": CODE_EMPTY_SECTION, "line": header_lineno}]
    for kind, lineno, entry_text in entries:
        if kind == "blocked":
            _check_blocked(entry_text, lineno, findings)
        elif kind == "not_done":
            _check_not_done(entry_text, lineno, findings)
        elif kind == "inline":
            # "NOT TESTED: BLOCKED ...؛ NOT DONE YET ..." on one line:
            # split at each label and check every segment.
            segments = re.split(
                r"(?=(?:BLOCKED|NOT\s+DONE\s+YET|محظور|لم\s+يتم\s+بعد)"
                r"\s*(?::|：))",
                entry_text, flags=re.IGNORECASE)
            segments = [s.strip(" ؛;") for s in segments if s.strip()]
            checked = 0
            for segment in segments:
                blocked = _BLOCKED_RE.match(segment)
                not_done = _NOT_DONE_RE.match(segment)
                if blocked:
                    _check_blocked(blocked.group(1), lineno, findings)
                    checked += 1
                elif not_done:
                    _check_not_done(not_done.group(1), lineno, findings)
                    checked += 1
            if not checked:
                findings.append({"code": CODE_UNCLASSIFIED,
                                 "line": lineno})
        else:
            findings.append({"code": CODE_UNCLASSIFIED, "line": lineno})
    return findings


def main(argv):
    if len(argv) != 2:
        print(json.dumps({"code": CODE_INPUT_UNREADABLE,
                          "error": "usage: not_tested_guard.py FILE"}))
        return 2
    try:
        with open(argv[1], "r", encoding="utf-8") as handle:
            text = handle.read()
    except (OSError, UnicodeDecodeError) as exc:
        print(json.dumps({"code": CODE_INPUT_UNREADABLE,
                          "error": type(exc).__name__}))
        return 2
    findings = check(text)
    if findings:
        print(json.dumps({"ok": False, "findings": findings},
                         ensure_ascii=False))
        return 1
    print(json.dumps({"ok": True, "findings": []}))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
