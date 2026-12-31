#!/usr/bin/env python3
"""Guard: NOT TESTED items must be complete in delivery texts.

- A NOT DONE YET item (English or Arabic) must carry an explicit
  owner and an explicit next step in the same item.
- A BLOCKED item (English or Arabic) must carry a named reason:
  real text after the label, not empty and not a placeholder.
- Correct Arabic/English forms pass. Mentions hidden in a code
  fence, an indented code block, a blockquote, or an inline code
  span are not claims and pass.
Exit 0 clean, 1 findings, 2 usage/absent/unreadable.
"""
import re
import sys
from pathlib import Path

# Labels. Arabic: محظور/معطّل/متوقف = BLOCKED;
# لم يُنجز بعد/غير منجز بعد/لم يتم بعد = NOT DONE YET.
BLOCKED_LABEL = r"(?:BLOCKED|محظور|معطّ?ل|متوقف)"
NOT_DONE_LABEL = (
    r"(?:NOT\s+DONE\s+YET|لم\s+يُ?نجز\s+بعد|غير\s+منجز\s+بعد|"
    r"لم\s+يتم\s+بعد|لم\s+يُ?نفذ\s+بعد)"
)
# An item starts at a bullet/numbered marker or at line start
# (after optional bold), with the label followed by a colon.
ITEM_START = re.compile(
    r"^\s{0,3}(?:[-*+]\s+|\d+[.)]\s+)?\*{0,2}\s*"
    r"(?P<label>" + BLOCKED_LABEL + r"|" + NOT_DONE_LABEL + r")"
    r"\s*\*{0,2}\s*[:：]\s*(?P<rest>.*)$",
    re.IGNORECASE,
)
OWNER = re.compile(
    r"(?:owner|المسؤول|المالك|المسئول)\s*\*{0,2}\s*[:：=]\s*"
    r"(?P<value>[^;؛\n]+)",
    re.IGNORECASE,
)
NEXT = re.compile(
    r"(?:next|التالي|الخطوة\s+التالية)\s*\*{0,2}\s*[:：=]\s*"
    r"(?P<value>[^;؛\n]+)",
    re.IGNORECASE,
)
# Values that name nobody / no step / no reason. Matched against
# the full value only, so a real value that merely contains one
# of these words (e.g. "decide later after review") still passes.
PLACEHOLDER = re.compile(
    r"^(?:tbd|todo|unknown|none|n/?a|pending|nobody|"
    r"to\s+be\s+determined|later|will\s+decide\s+later|-+|\?+|"
    r"غير\s+معروف|غير\s+محدد|لا\s+أحد|لا\s+شيء|قيد\s+التحديد|"
    r"لا\s+مالك\s+له|سيتم\s+تحديده\s+فيما\s+بعد|"
    r"يحدد\s+فيما\s+بعد|فيما\s+بعد)[.\s]*$",
    re.IGNORECASE,
)
FENCE = re.compile(r"^\s{0,3}(`{3,}|~{3,})")
BULLET = re.compile(r"^\s{0,3}(?:[-*+]\s+|\d+[.)]\s+)")
HEADING = re.compile(r"^\s{0,3}#{1,6}\s")


def _strip_inline_code(line):
    """Remove inline code spans (`...` and ``...``) from a line."""
    line = re.sub(r"``[^`]*``", " ", line)
    line = re.sub(r"`[^`]*`", " ", line)
    return line


def _visible_lines(text):
    """Yield (lineno, line) for lines that can carry a claim.

    Fenced code (a fence closes only on a fence at least as long,
    so a four-backtick fence may contain ```), indented code
    blocks, and blockquotes are mentions, not claims.
    """
    fence_len = 0
    fence_char = ""
    prev_blank = True
    for lineno, raw in enumerate(text.splitlines(), 1):
        m = FENCE.match(raw)
        if fence_len:
            if m and m.group(1)[0] == fence_char \
                    and len(m.group(1)) >= fence_len:
                fence_len = 0
            prev_blank = False
            continue
        if m:
            fence_char = m.group(1)[0]
            fence_len = len(m.group(1))
            prev_blank = False
            continue
        if raw.startswith("    ") or raw.startswith("\t"):
            # Indented code block (only after a blank line or
            # another indented line; a wrapped bullet continuation
            # is handled by the caller via item joining, and such
            # lines are indented by two spaces in our format).
            if prev_blank or raw.startswith("        "):
                prev_blank = False
                continue
        if raw.lstrip().startswith(">"):
            prev_blank = False
            continue
        prev_blank = not raw.strip()
        yield lineno, _strip_inline_code(raw)


def _items(text):
    """Yield (lineno, label_kind, joined_item_text).

    An item runs from its label line through following
    continuation lines until a blank line, a heading, or the
    next bullet. Owner/next must live inside that span.
    """
    lines = list(_visible_lines(text))
    i = 0
    while i < len(lines):
        lineno, line = lines[i]
        m = ITEM_START.match(line)
        if not m:
            i += 1
            continue
        label = m.group("label")
        kind = "blocked" if re.fullmatch(
            BLOCKED_LABEL, label, re.IGNORECASE) else "not-done"
        parts = [m.group("rest")]
        j = i + 1
        while j < len(lines):
            nlineno, nline = lines[j]
            if nlineno != lines[j - 1][0] + 1:
                break
            if not nline.strip() or HEADING.match(nline) \
                    or BULLET.match(nline) or ITEM_START.match(nline):
                break
            parts.append(nline.strip())
            j += 1
        yield lineno, kind, " ".join(parts)
        i = j if j > i + 1 else i + 1


def _named(pattern, item):
    m = pattern.search(item)
    if not m:
        return False
    value = m.group("value").strip().strip("*_ ")
    return bool(value) and not PLACEHOLDER.match(value)


def _reason(item):
    """The named reason of a BLOCKED item: text before owner/next."""
    head = re.split(
        r"(?:owner|next|المسؤول|المالك|التالي|الخطوة\s+التالية)"
        r"\s*\*{0,2}\s*[:：=]",
        item, flags=re.IGNORECASE)[0]
    head = head.strip(" ;؛*_")
    # Drop a trailing "since <date>" style tail; what remains
    # must still name something.
    head = re.sub(r"(?:since|منذ)\s+[\d\-/]+[.\s]*$", "", head,
                  flags=re.IGNORECASE).strip(" ;؛*_")
    return bool(head) and not PLACEHOLDER.match(head)


def check_text(text):
    """Return list of (line_number, kind) findings."""
    findings = []
    for lineno, kind, item in _items(text):
        if kind == "not-done":
            if not _named(OWNER, item):
                findings.append((lineno, "not-done-missing-owner"))
            if not _named(NEXT, item):
                findings.append((lineno, "not-done-missing-next"))
        else:
            if not _reason(item):
                findings.append((lineno, "blocked-no-reason"))
    return findings


def main(argv):
    if not argv:
        print("usage: not_tested_owner_guard.py FILE...",
              file=sys.stderr)
        return 2
    status = 0
    for name in argv:
        path = Path(name)
        if not path.is_file():
            print(f"{name}: absent", file=sys.stderr)
            return 2
        try:
            text = path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError) as exc:
            print(f"{name}: unreadable ({exc})", file=sys.stderr)
            return 2
        for lineno, kind in check_text(text):
            print(f"{name}:{lineno}: {kind}")
            status = 1
    return status


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
