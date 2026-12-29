#!/usr/bin/env python3
"""I-522: fail closed when a BLOCKED item lacks ageing fields.

Scope (staging/muse16/i522-blocker-ageing-guard/ only).

A blocked item starts on a line like ``- BLOCKED: ...`` or
``- محظور: ...`` (optional bullet / bold markers) and continues over
following wrapped lines until a blank line, a new bullet, or a
heading. Every blocked item must carry all three ageing fields:

  first-appearance date : منذ YYYY-MM-DD | since YYYY-MM-DD |
      first_seen[:=] YYYY-MM-DD | first seen YYYY-MM-DD |
      تاريخ أول ظهور[:=] YYYY-MM-DD | أول ظهور[:=] YYYY-MM-DD
      (a real calendar date; Arabic-Indic digits are normalised;
      a bare unlabelled date does NOT count)
  owner                 : owner: X | المالك: X | مالك: X |
      مالك الخطوة: X | يفكّه X | يفكه X   (non-placeholder value)
  next step             : next: X | next step: X |
      الخطوة التالية: X | التالي: X       (non-placeholder value)

``BLOCKED: لا عائق`` / ``BLOCKED: none`` declares no blocker and
passes only when that declaration is the whole item; a none prefix
followed by a real blocker (``none assigned yet, ...`` /
``لا عائق معلن لكن ...``) is checked like any blocked item (R1).
Negated placeholder values (``owner: بلا مالك`` /
``next: بلا خطوة تالية`` and kin) do not count, a field value is
cut at the next known field label even without a separator
(``owner: TBD next: review``), and a placeholder prefix makes the
whole value a placeholder (R1). A text with no blocked item passes vacuously; NOT DONE YET
items are not blocked items and are not checked here.

Blocked items hidden in a closed code fence, a blockquote, inline
code or a closed HTML comment do not count. An unclosed fence or
HTML comment hides nothing after it (fail closed).

Outcomes:
  OK blocker_ageing                                  (exit 0)
  BLOCKER_AGEING_MISSING_DATE  line=<n>               (exit 1)
  BLOCKER_AGEING_INVALID_DATE  token=<tok> line=<n>  (exit 1)
  BLOCKER_AGEING_MISSING_OWNER line=<n>               (exit 1)
  BLOCKER_AGEING_MISSING_NEXT  line=<n>               (exit 1)
Unreadable or non-UTF-8 input, or bad usage, exits 2, no traceback.
Read-only, stdlib only.
"""
import re
import sys
from datetime import date
from pathlib import Path

ZERO_WIDTH = "​‌‍﻿"
START = re.compile(
    r"^\s*(?:[-*+]\s*)?(?:\*\*)?(?i:BLOCKED|محظور)(?:\*\*)?\s*[:：]\s*(.*)$")
NEW_ITEM = re.compile(r"^\s*(?:[-*+]\s+|#{1,6}\s)")
NONE_DECL = re.compile(
    r"^\s*(?:لا\s+(?:عائق|محظور|شيء)"
    r"(?:\s+(?:مسمى|معلن|حاليًا|حاليا|بعد))*"
    r"(?:\s+(?:لهذه|في\s+هذه)\s+(?:الشريحة|المهمة|البند))?"
    r"|none|no\s+blockers?|nothing(?:\s+blocked)?)"
    r"\s*[.。]?\s*$", re.I)
DATE_LABEL = (
    r"(?:منذ|(?i:since|first[ _-]?seen)|تاريخ\s+أول\s+ظهور|أول\s+ظهور)")
DATE_RE = re.compile(
    DATE_LABEL + r"\s*[:=]?\s*([0-9٠-٩۰-۹]{4}-[0-9٠-٩۰-۹]{1,2}-[0-9٠-٩۰-۹]{1,2})")
OWNER_RE = re.compile(
    r"(?:(?:(?i:owner)|المالك|مالك\s+الخطوة|مالك)\s*[:=]|يفكّ?ه)\s*([^؛;\n]+)")
NEXT_RE = re.compile(
    r"(?:(?i:next(?:\s+step)?)|الخطوة\s+التالية|التالي)\s*[:=]\s*([^؛;\n]+)")
PLACEHOLDER = re.compile(
    r"^\s*(?:[-?؟]+|(?i:tbd|todo|n/?a|unknown|none(?:\s+assigned)?|"
    r"no\s+(?:owner|next(?:\s+step)?)|unassigned|not\s+assigned)"
    r"|غير\s+معروف|لا\s+يوجد(?:\s+(?:مالك|خطوة(?:\s+تالية)?))?"
    r"|لا\s+توجد\s+خطوة(?:\s+تالية)?"
    r"|(?:بلا|دون|لا)\s+(?:مالك|صاحب|خطوة(?:\s+تالية)?)"
    r"|لم\s+يُ?(?:حدد|سند)|غير\s+مُ?حدد|غير\s+مُ?سند)"
    r"(?:\s|$|[.。؛;,،:：\-—])")
FIELD_START = re.compile(
    r"(?:(?i:owner|next(?:\s+step)?|since|first[ _-]?seen)"
    r"|المالك|مالك\s+الخطوة|مالك|الخطوة\s+التالية|التالي"
    r"|منذ|تاريخ\s+أول\s+ظهور|أول\s+ظهور)\s*[:=]|يفكّ?ه\s+")


def normalize_digits(s):
    out = []
    for ch in s:
        o = ord(ch)
        if 0x660 <= o <= 0x669:
            out.append(str(o - 0x660))
        elif 0x6F0 <= o <= 0x6F9:
            out.append(str(o - 0x6F0))
        else:
            out.append(ch)
    return "".join(out)


def visible_lines(text):
    raw_lines = text.splitlines()
    fence_idx = [i for i, l in enumerate(raw_lines)
                 if l.lstrip().startswith(("```", "~~~"))]
    hidden = set()
    for a, b in zip(fence_idx[0::2], fence_idx[1::2]):
        hidden.update(range(a, b + 1))
    if len(fence_idx) % 2 == 1:
        hidden.add(fence_idx[-1])
    lines = []
    for i, raw in enumerate(raw_lines):
        line = raw
        for zw in ZERO_WIDTH:
            line = line.replace(zw, "")
        if i in hidden or line.lstrip().startswith(">"):
            lines.append("")
            continue
        line = re.sub(r"<!--.*?-->", "", line)
        line = re.sub(r"`[^`]*`", "", line)
        lines.append(line)
    joined = "\n".join(lines)
    joined = re.sub(r"<!--.*?-->", lambda m: "\n" * m.group(0).count("\n"),
                    joined, flags=re.S)
    return joined.split("\n")


def blocked_items(text):
    """Yield (start_lineno, item_text) for each visible BLOCKED item."""
    lines = visible_lines(text)
    i = 0
    while i < len(lines):
        m = START.match(lines[i])
        if not m:
            i += 1
            continue
        start = i + 1
        parts = [m.group(1)]
        i += 1
        while i < len(lines) and lines[i].strip() \
                and not NEW_ITEM.match(lines[i]) \
                and not START.match(lines[i]):
            parts.append(lines[i].strip())
            i += 1
        yield start, " ".join(parts)


def field_present(pattern, item):
    for m in pattern.finditer(item):
        value = m.group(1)
        cut = FIELD_START.search(value)
        if cut:
            value = value[:cut.start()]
        value = value.strip().strip("*").strip()
        if value and not PLACEHOLDER.match(value):
            return True
    return False


def check(text):
    problems = []
    for lineno, item in blocked_items(text):
        if NONE_DECL.match(item):
            continue
        dm = DATE_RE.search(item)
        if not dm:
            problems.append(f"BLOCKER_AGEING_MISSING_DATE line={lineno}")
        else:
            tok = normalize_digits(dm.group(1))
            try:
                y, mo, d = (int(p) for p in tok.split("-"))
                date(y, mo, d)
            except ValueError:
                problems.append(
                    f"BLOCKER_AGEING_INVALID_DATE token={tok} line={lineno}")
        if not field_present(OWNER_RE, item):
            problems.append(f"BLOCKER_AGEING_MISSING_OWNER line={lineno}")
        if not field_present(NEXT_RE, item):
            problems.append(f"BLOCKER_AGEING_MISSING_NEXT line={lineno}")
    return problems


def main(argv):
    if len(argv) != 2:
        print("usage: blocker_ageing_guard.py <report.md>", file=sys.stderr)
        return 2
    try:
        text = Path(argv[1]).read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        print(f"ERROR unreadable input: {exc.__class__.__name__}",
              file=sys.stderr)
        return 2
    problems = check(text)
    if not problems:
        print("OK blocker_ageing")
        return 0
    for problem in problems:
        print(problem)
    return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
