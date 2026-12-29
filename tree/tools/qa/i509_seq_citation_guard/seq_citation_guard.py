#!/usr/bin/env python3
"""I-509: a seq citation without a number, or with a malformed number,
fails closed; a citation with a valid number passes.

Scope (staging/muse16/i509-seq-citation-guard/ only): checks a delivery
report / message text for seq citations. A citation is a visible mention
of `seq`, `sequence`, or the Arabic التسلسل (optionally رقم التسلسل),
case-insensitive for the Latin forms.

Valid number shape, immediately after the keyword (optional `:`/`=`/`#`,
or a hyphen glued to the keyword as in seq-22981):
  - a positive integer, no leading zero, in ASCII, Arabic-Indic
    (U+0660..U+0669) or Extended Arabic-Indic (U+06F0..U+06F9) digits,
    optionally with correctly grouped thousands separators
    (`,` or U+066C): 22,981 / 22٬981 pass, 2,29,81 fails;
  - a range of two such numbers joined by `-`, `–` or `—`, low <= high.
A sentence-ending `.` or Arabic comma after the number is punctuation,
not part of the number. `seq 12.5`, `seq 12a`, `seq 0`, `seq 012`,
`seq -5` and a reversed range are malformed.

Fail-closed rules:
  - no visible, non-negated citation at all -> SEQ_CITATION_MISSING
  - a citation with no number after it      -> SEQ_CITATION_WITHOUT_NUMBER
  - a citation with a malformed number     -> SEQ_CITATION_INVALID
  - any bad citation fails the whole text; a valid one never masks it.
A negated mention in its own clause (`no seq`, `without seq`,
`بلا seq`, `دون seq`, `not seq 22981`) is not a citation and does not
satisfy the guard; negation in an earlier clause does not cancel a
later real citation. Citations hidden in a code fence, blockquote,
inline code or HTML comment are not visible and count neither way.

Outcomes:
  OK seq_citation                          (exit 0)
  SEQ_CITATION_MISSING                     (exit 1)
  SEQ_CITATION_WITHOUT_NUMBER line=<n>     (exit 1)
  SEQ_CITATION_INVALID line=<n>            (exit 1)
Unreadable or non-UTF-8 input, or bad usage, exits 2 with no traceback.
Read-only, stdlib only.
"""
import re
import sys
from pathlib import Path

ZERO_WIDTH = "​‌‍﻿"
KEYWORD = re.compile(r"(?i)(?<![A-Za-z0-9_])(?:seq|sequence)(?![A-Za-z_])|(?<![؀-ۿ])(?:رقم\s+)?التسلسل(?![؀-ۿ])")
NEGATION = re.compile(r"(?i)(?<![A-Za-z])(?:no|not|without|never)(?![A-Za-z])|بلا|دون|ليس|ليست|غير")
CLAUSE_SPLIT = re.compile(r"[,،;؛.\n]")
DIGITS = "0-9٠-٩۰-۹"
# candidate token right after keyword: separators then a run of
# digit-ish / sign / dot / comma characters we then validate strictly.
TAIL = re.compile(
    r"^[ \t]*(?:[:=#][ \t]*)?"
    r"(?P<tok>[+\-]?[" + DIGITS + r"]["
    + DIGITS + r",٬.]*[A-Za-z]?|"
    r"[+\-][" + DIGITS + r"]+)?"
)
RANGE = re.compile(r"^[ \t]*[-–—][ \t]*(?P<tok>[+\-]?[" + DIGITS + r"][" + DIGITS + r",٬.]*[A-Za-z]?)")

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

def valid_number(tok):
    """Return int value if tok is a well-shaped positive seq number."""
    if tok is None:
        return None
    t = normalize_digits(tok).replace("٬", ",")
    # trailing sentence punctuation is not part of the number
    if t.endswith(".") and t.count(".") == 1 and "," not in t:
        t = t[:-1]
    if not t or t[0] in "+-":
        return None
    if any(not (c.isdigit() or c == ",") for c in t):
        return None
    if "," in t:
        parts = t.split(",")
        if not (1 <= len(parts[0]) <= 3) or any(len(p) != 3 for p in parts[1:]):
            return None
        t = "".join(parts)
    if len(t) > 1 and t[0] == "0":
        return None
    value = int(t)
    return value if value > 0 else None

def visible_lines(text):
    """Blank code fences and blockquotes; strip inline code and HTML
    comments (carrying multi-line comment state)."""
    lines = []
    in_fence = False
    in_comment = False
    for raw in text.splitlines():
        line = raw
        for zw in ZERO_WIDTH:
            line = line.replace(zw, "")
        stripped = line.lstrip()
        if stripped.startswith("```") or stripped.startswith("~~~"):
            in_fence = not in_fence
            lines.append("")
            continue
        if in_fence or stripped.startswith(">"):
            lines.append("")
            continue
        # HTML comments, possibly spanning lines
        out = []
        i = 0
        while i < len(line):
            if in_comment:
                end = line.find("-->", i)
                if end == -1:
                    i = len(line)
                else:
                    in_comment = False
                    i = end + 3
            elif line.startswith("<!--", i):
                in_comment = True
                i += 4
            else:
                out.append(line[i])
                i += 1
        line = "".join(out)
        line = re.sub(r"`[^`]*`", "", line)  # inline code
        lines.append(line)
    return lines

def check(text):
    """Return list of (code, line_number) problems; empty means OK."""
    problems = []
    found = 0
    for lineno, line in enumerate(visible_lines(text), 1):
        for m in KEYWORD.finditer(line):
            # negation scoped to the clause before the keyword
            clause_start = 0
            for cm in CLAUSE_SPLIT.finditer(line, 0, m.start()):
                clause_start = cm.end()
            if NEGATION.search(line[clause_start:m.start()]):
                continue
            rest = line[m.end():]
            # seq-22981: hyphen glued to keyword is a separator, but a
            # spaced minus (seq -5) is a signed, malformed number.
            glued = rest.startswith("-") and len(rest) > 1 and (rest[1].isdigit())
            if glued:
                rest = rest[1:]
            tm = TAIL.match(rest)
            tok = tm.group("tok") if tm else None
            if tok is None:
                problems.append(("SEQ_CITATION_WITHOUT_NUMBER", lineno))
                found += 1
                continue
            value = valid_number(tok)
            if value is None:
                problems.append(("SEQ_CITATION_INVALID", lineno))
                found += 1
                continue
            # optional range tail
            after = rest[tm.end():]
            rm = RANGE.match(after)
            if not rm and re.match(r"^[-–—][A-Za-z0-9]", after):
                # hyphen glued to the number but no valid range tail
                problems.append(("SEQ_CITATION_INVALID", lineno))
                found += 1
                continue
            if rm:
                high = valid_number(rm.group("tok"))
                if high is None or high < value:
                    problems.append(("SEQ_CITATION_INVALID", lineno))
                    found += 1
                    continue
            found += 1
    if found == 0:
        return [("SEQ_CITATION_MISSING", 0)]
    return problems

def main(argv):
    if len(argv) != 2:
        print("usage: seq_citation_guard.py <report.md>", file=sys.stderr)
        return 2
    try:
        text = Path(argv[1]).read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        print(f"ERROR unreadable input: {exc.__class__.__name__}", file=sys.stderr)
        return 2
    problems = check(text)
    if not problems:
        print("OK seq_citation")
        return 0
    for code, lineno in problems:
        print(code if lineno == 0 else f"{code} line={lineno}")
    return 1

if __name__ == "__main__":
    sys.exit(main(sys.argv))
