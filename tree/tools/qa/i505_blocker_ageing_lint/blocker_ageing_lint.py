#!/usr/bin/env python3
"""I-505: blocker-ageing lint for Majlis delivery reports.

Read-only, stdlib only.  Scans one or more UTF-8 report files and
fails closed when a named blocker cannot be aged or owned:

- every visible ``BLOCKED`` claim must name a substantive reason
  (``BLOCKER_AGEING_BLOCKED_WITHOUT_REASON``) and a first-seen date
  (``BLOCKER_AGEING_BLOCKED_WITHOUT_FIRST_SEEN_DATE``); a labelled
  date that is not a real calendar date, or lies in the future, is
  ``BLOCKER_AGEING_BLOCKED_INVALID_FIRST_SEEN_DATE``;
- every visible ``NOT DONE YET`` claim must name an owner
  (``BLOCKER_AGEING_NOT_DONE_WITHOUT_OWNER``) and a next step
  (``BLOCKER_AGEING_NOT_DONE_WITHOUT_NEXT_STEP``).

Accepted first-seen forms: a labelled date (``since`` / ``first
seen`` / ``منذ`` / ``أول ظهور`` ...) or a date immediately after the
marker, parenthesised or not.  Dates may be ISO-like
(``2026-12-28``, ``2026/12/28``), day-first (``28/12/2026``), or
spelled with an English or Arabic month name, in Western or Arabic
digits.  A bare date later in the sentence (a deadline, say) does
not count as first-seen.

Accepted owner forms: an explicit label (``owner:`` / ``المالك:`` /
``المسؤول:`` / ``assigned to`` ...) with a substantive value, an
``@mention``, or ``عند`` / ``بيد`` / ``لدى`` / ``بانتظار`` /
``waiting on`` followed by a named party (``Muse 19``, ``Leader``,
``DreamScape``, ``صاحب الحساب``).  ``عند الدمج`` is a circumstance,
not an owner.  Accepted next-step forms: an explicit label
(``next step:`` / ``الخطوة التالية:`` / ``التالي:`` / ``المطلوب:``)
with a substantive value, or ``ثم`` / ``بعد ذلك`` / ``then``
followed by substantive text.  Placeholder values (``TBD``,
``TODO``, ``unknown``, ``غير معروف``) satisfy nothing.

Only visible body text counts: fenced code, inline code, HTML
comments and blockquote lines are stripped first, so a marker or a
satisfying field hidden there neither creates nor discharges a
claim.  A claim's fields must sit in its own segment -- up to the
next marker, a blank line, a heading, a new list item (unless the
marker line itself is empty after the marker, in which case its
sub-items belong to it), or a ``NOT TESTED`` / ``NOT KNOWN``
boundary.  ``BLOCKED: none`` / ``لا BLOCKED`` and a bare heading
are not claims.  A report with no blocker claims passes: this lint
ages named blockers, it does not require one.

Output is a JSON list of codes only (no claimed values).
Exit 0 clean, 1 violations, 2 ``INPUT_UNREADABLE`` (missing file,
corrupt UTF-8, no input path) with no traceback.
"""
import datetime
import json
import re
import sys
import unicodedata

_MARKER_RE = re.compile(
    r"\b(?P<blocked>BLOCKED)\b|\b(?P<notdone>NOT[\s_-]+DONE[\s_-]+YET)\b",
    re.IGNORECASE)
_BOUNDARY_RE = re.compile(r"\bNOT[\s_-]+(?:TESTED|KNOWN)\b", re.IGNORECASE)
_PLACEHOLDERS = {"tbd", "todo", "xxx", "unknown", "unspecified",
                 "placeholder", "none", "n/a", "لاحقا", "لاحقًا",
                 "مجهول", "غير", "معروف", "يحدد", "قيد", "التحديد"}
_NONE_WORDS = {"none", "nothing", "no", "0", "لا", "شيء", "يوجد",
               "غير", "موجود", "nothing."}

_DIGITS = {}
for _i in range(10):
    _DIGITS[chr(0x660 + _i)] = str(_i)
    _DIGITS[chr(0x6F0 + _i)] = str(_i)

_MONTHS = {}
for _num, _names in enumerate([
        ("january", "jan", "يناير"), ("february", "feb", "فبراير"),
        ("march", "mar", "مارس"), ("april", "apr", "أبريل", "ابريل"),
        ("may", "مايو"), ("june", "jun", "يونيو"),
        ("july", "jul", "يوليو"), ("august", "aug", "أغسطس", "اغسطس"),
        ("september", "sep", "sept", "سبتمبر"),
        ("october", "oct", "أكتوبر", "اكتوبر"),
        ("november", "nov", "نوفمبر"), ("december", "dec", "ديسمبر")],
        start=1):
    for _name in _names:
        _MONTHS[_name] = _num
_MONTH_ALT = "|".join(sorted(_MONTHS, key=len, reverse=True))

# One date, in any accepted spelling.  Groups are interpreted by
# _parse_date; a match that is not a real date is still a match, so
# an invalid labelled date fails as invalid instead of missing.
_DATE_RE = re.compile(
    r"(?P<iso>(?P<iy>\d{4})[-/.](?P<im>\d{1,2})[-/.](?P<id>\d{1,2}))"
    r"|(?P<dmy>(?P<dd>\d{1,2})[-/.](?P<dm>\d{1,2})[-/.](?P<dy>\d{4}))"
    r"|(?P<dmon>(?P<md>\d{1,2})\s+(?P<mm>" + _MONTH_ALT +
    r")\.?\s+(?P<my>\d{4}))"
    r"|(?P<mond>(?P<nm>" + _MONTH_ALT +
    r")\.?\s+(?P<nd>\d{1,2})(?:st|nd|rd|th)?,?\s+(?P<ny>\d{4}))",
    re.IGNORECASE)
_DATE_LABEL_RE = re.compile(
    r"(?:first[\s_-]+(?:seen|appeared|observed)|first-seen|since|"
    r"أول\s+ظهور|ظهر\s+أول\s+مرة|منذ|من\s+تاريخ|بدأ\s+في|"
    r"ابتداءً?\s+من)\b[^0-9؛;.\n]{0,24}$",
    re.IGNORECASE)

_OWNER_LABEL_RE = re.compile(
    r"(?:(?:owner|assignee|المالك|المسؤول|مسؤول\s+التنفيذ|"
    r"المسند\s+إليه|المنفذ)\s*[:=]|assigned\s+to)\s*"
    r"(?P<value>[^؛;.\n]{1,60})",
    re.IGNORECASE)
_OWNER_PARTY_RE = re.compile(
    r"(?:@\s*(?:Muse\s*\d+|Leader|DreamScape|[\w\-]+)|"
    r"(?:عند|بيد|لدى|بانتظار|waiting\s+on|with)\s+"
    r"(?:Muse\s*\d+|Leader|DreamScape|صاحب\s+الحساب))",
    re.IGNORECASE)
_NEXT_LABEL_RE = re.compile(
    r"(?:next\s+step|next|الخطوة\s+التالية|الخطوة\s+الجاية|التالي|"
    r"المطلوب|يلي\s+ذلك)\s*[:=]\s*(?P<value>[^؛;.\n]{1,80})",
    re.IGNORECASE)
_NEXT_SEQ_RE = re.compile(
    r"(?:ثم|بعد\s+ذلك|بعدها|then)\s+(?P<value>[^؛;.\n]{2,80})",
    re.IGNORECASE)
_WORD_RE = re.compile(r"[^\W\d_][\w\-]*", re.UNICODE)


def _substantive(text):
    """True when text holds a word that is not a placeholder."""
    for word in _WORD_RE.findall(text or ""):
        if len(word) >= 2 and word.casefold() not in _PLACEHOLDERS:
            return True
    return False


def _visible(text):
    text = unicodedata.normalize("NFC", text)
    text = "".join(_DIGITS.get(c, c) for c in text)
    text = re.sub(r"<!--.*?-->", " ", text, flags=re.DOTALL)
    text = re.sub(r"^(?:```|~~~).*?^(?:```|~~~)[^\n]*$", " ",
                  text, flags=re.DOTALL | re.MULTILINE)
    text = re.sub(r"`[^`\n]*`", " ", text)
    text = re.sub(r"^\s*>[^\n]*$", " ", text, flags=re.MULTILINE)
    return text


def _parse_date(match):
    g = match.groupdict()
    try:
        if g["iso"]:
            year, month, day = int(g["iy"]), int(g["im"]), int(g["id"])
        elif g["dmy"]:
            year, month, day = int(g["dy"]), int(g["dm"]), int(g["dd"])
        elif g["dmon"]:
            year = int(g["my"])
            month = _MONTHS[g["mm"].casefold()]
            day = int(g["md"])
        else:
            year = int(g["ny"])
            month = _MONTHS[g["nm"].casefold()]
            day = int(g["nd"])
        return datetime.date(year, month, day)
    except (ValueError, KeyError):
        return None


def _first_seen(segment):
    """('ok'|'invalid'|'missing', date-or-None) for a BLOCKED segment."""
    for match in _DATE_RE.finditer(segment):
        before = segment[max(0, match.start() - 48):match.start()]
        adjacent = re.fullmatch(
            r"\s*[:\-–—]?\s*[\(\[]?\s*",
            segment[:match.start()], re.IGNORECASE)
        if adjacent or _DATE_LABEL_RE.search(before):
            parsed = _parse_date(match)
            if parsed is None or parsed > datetime.date.today():
                return "invalid", None
            return "ok", parsed
    return "missing", None


def _reason(segment):
    text = _DATE_RE.sub(" ", segment)
    text = re.sub(
        r"(?:first[\s_-]+(?:seen|appeared|observed)|first-seen|since|"
        r"أول\s+ظهور|ظهر\s+أول\s+مرة|منذ|من\s+تاريخ|بدأ\s+في|"
        r"ابتداءً?\s+من|owner|المالك|المسؤول|next\s+step|"
        r"الخطوة\s+التالية)",
        " ", text, flags=re.IGNORECASE)
    return _substantive(text)


def _segment(text, match, next_start):
    """The claim's own text: after the marker, bounded as documented."""
    rest = text[match.end():next_start]
    boundary = _BOUNDARY_RE.search(rest)
    if boundary:
        rest = rest[:boundary.start()]
    lines = rest.split("\n")
    own_line = lines[0]
    kept = [own_line]
    # Sub-items belong to the claim only when the marker line itself
    # carries nothing after the marker but punctuation.
    header_only = not _substantive(own_line)
    for line in lines[1:]:
        if not line.strip() or re.match(r"\s*#{1,6}\s", line):
            break
        if re.match(r"\s*(?:[-*+]|\d+[.)])\s", line) and not header_only:
            break
        kept.append(line)
    return "\n".join(kept)


def check_report(text):
    """Return the sorted violation codes for the combined report text."""
    text = _visible(text)
    codes = set()
    markers = list(_MARKER_RE.finditer(text))
    for index, match in enumerate(markers):
        next_start = (markers[index + 1].start()
                      if index + 1 < len(markers) else len(text))
        segment = _segment(text, match, next_start)
        line_start = text.rfind("\n", 0, match.start()) + 1
        before_on_line = text[line_start:match.start()]
        # A bare heading names a section, not a blocker.
        if re.match(r"\s*#{1,6}\s*$", before_on_line) and \
                not _substantive(segment.split("\n")[0]):
            continue
        # Negated or explicitly empty claims name no blocker.
        if re.search(r"(?:\bno\b|\bnot\b|لا|ليس|بدون|بلا)\s*$",
                     before_on_line.strip(), re.IGNORECASE):
            continue
        head = segment.split("\n")[0].strip(" \t:-–—()[]")
        if re.match(r"(?:none|nothing|لا\s+شيء|لا\s+يوجد|"
                    r"غير\s+موجود)\b", head, re.IGNORECASE):
            continue
        head_words = {w.casefold() for w in _WORD_RE.findall(head)}
        if head_words and head_words <= _NONE_WORDS:
            continue
        if match.group("blocked"):
            if not _reason(segment):
                codes.add("BLOCKER_AGEING_BLOCKED_WITHOUT_REASON")
            state, _ = _first_seen(segment)
            if state == "missing":
                codes.add(
                    "BLOCKER_AGEING_BLOCKED_WITHOUT_FIRST_SEEN_DATE")
            elif state == "invalid":
                codes.add(
                    "BLOCKER_AGEING_BLOCKED_INVALID_FIRST_SEEN_DATE")
        else:
            owner = _OWNER_PARTY_RE.search(segment)
            if not owner:
                labelled = _OWNER_LABEL_RE.search(segment)
                owner = labelled and _substantive(labelled.group("value"))
            if not owner:
                codes.add("BLOCKER_AGEING_NOT_DONE_WITHOUT_OWNER")
            nxt = _NEXT_LABEL_RE.search(segment) or \
                _NEXT_SEQ_RE.search(segment)
            if not (nxt and _substantive(nxt.group("value"))):
                codes.add("BLOCKER_AGEING_NOT_DONE_WITHOUT_NEXT_STEP")
    return sorted(codes)


def main(argv):
    paths = argv[1:]
    if not paths:
        print(json.dumps(["INPUT_UNREADABLE"]))
        return 2
    texts = []
    for path in paths:
        try:
            with open(path, "rb") as fh:
                texts.append(fh.read().decode("utf-8"))
        except (OSError, UnicodeDecodeError):
            print(json.dumps(["INPUT_UNREADABLE"]))
            return 2
    codes = check_report("\n".join(texts))
    print(json.dumps(codes))
    return 1 if codes else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
