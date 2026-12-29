#!/usr/bin/env python3
"""I-487: a delivery report without an explicit NOT TESTED section
fails closed.

A valid section starts with a marker line whose visible text begins
(optionally after a Markdown heading, list bullet, or bold marks) with
``NOT TESTED`` (``NOT_TESTED`` / ``NOT-TESTED`` and any case also
count), optionally followed by a colon and same-line content. A mere
mention of the words inside a sentence, inside a code fence, in a
blockquote, or in inline code is not a section.

The section body is the same-line remainder plus the following lines
up to the next Markdown heading or end of file. It must carry visible
(non-whitespace, not only zero-width characters) content, and it must
name both studio sub-labels, each with visible text after it. R1
(Muse 20 review): the sub-labels and their content count only on
visible body lines -- a label found only inside a code fence, a
blockquote, inline code, or an HTML comment (single- or multi-line)
does not count, exactly as for the marker itself. A negated label
(``NOT BLOCKED:`` / ``NOT NOT DONE YET:``) does not count either, and
punctuation-only label content is empty:

  BLOCKED: <what cannot proceed, and who/what unblocks it>
  NOT DONE YET: <what was not done>

Outcomes:
  OK not_tested_section line=L                     (exit 0)
  MISSING_NOT_TESTED_SECTION                       (exit 1)
  EMPTY_NOT_TESTED_SECTION line=L                  (exit 1)
  MISSING_BLOCKED line=L                           (exit 1)
  MISSING_NOT_DONE_YET line=L                      (exit 1)
  EMPTY_BLOCKED / EMPTY_NOT_DONE_YET line=L        (exit 1)

Unreadable or non-UTF-8 report and usage errors exit 2 with no
traceback. Read-only, stdlib only.
"""
import re
import sys
from pathlib import Path

ZERO_WIDTH = "​‌‍⁠﻿"
MARKER = re.compile(
    r"^\s{0,3}(?:#{1,6}\s+|[-*+]\s+)?(?:\*\*|__)?\s*"
    r"NOT[ _\-]TESTED\b\s*(?:\*\*|__)?\s*[:：]?\s*(.*)$",
    re.IGNORECASE,
)
HEADING = re.compile(r"^\s{0,3}#{1,6}\s+\S")
FENCE = re.compile(r"^\s{0,3}(```+|~~~+)")
INLINE_CODE = re.compile(r"(`+)(?:.+?)\1")
NEGATED = re.compile(r"\bNOT[ _\-]\s*$", re.IGNORECASE)
BLOCKED = re.compile(r"\bBLOCKED\b\s*(?:\*\*|__)?\s*[:：\-—]?\s*(.*)$", re.IGNORECASE)
NOT_DONE = re.compile(
    r"\bNOT[ _\-]DONE[ _\-]YET\b\s*(?:\*\*|__)?\s*[:：\-—]?\s*(.*)$",
    re.IGNORECASE,
)


def visible(text: str) -> str:
    """Text with zero-width characters removed, stripped."""
    return "".join(ch for ch in text if ch not in ZERO_WIDTH).strip(
        " \t\r\n-*•.:;،؛")


def strip_html_comments(line: str, in_comment: bool) -> tuple[str, bool]:
    """Remove HTML comment spans from one line, carrying state over.

    Returns (visible remainder, still_inside_a_comment). An
    unterminated comment hides the rest of the line and following
    lines until ``-->``.
    """
    out = []
    rest = line
    while rest:
        if in_comment:
            end = rest.find("-->")
            if end == -1:
                return "".join(out), True
            rest = rest[end + 3:]
            in_comment = False
        else:
            start = rest.find("<!--")
            if start == -1:
                out.append(rest)
                break
            out.append(rest[:start])
            rest = rest[start + 4:]
            in_comment = True
    return "".join(out), in_comment


def visible_line(line: str, in_comment: bool) -> tuple[str, bool]:
    """One body/marker line reduced to its visible text.

    HTML comments and inline code spans are removed; a blockquote
    line is not visible body text at all.
    """
    text, in_comment = strip_html_comments(line, in_comment)
    if text.lstrip().startswith(">"):
        return "", in_comment
    return INLINE_CODE.sub(" ", text), in_comment


def find_label(line: str, pattern: re.Pattern):
    """First non-negated match of a sub-label pattern on a line."""
    for m in pattern.finditer(line):
        if NEGATED.search(line[:m.start()]):
            continue
        return m
    return None


def find_sections(lines: list[str]) -> list[tuple[int, list[str]]]:
    """Return (marker_line_number, visible_body_lines) per section.

    Lines inside code fences, blockquote lines, inline code and HTML
    comments never start a section and never contribute body text
    (R1). A section body ends at the next Markdown heading or at
    the next NOT TESTED marker.
    """
    sections: list[tuple[int, list[str]]] = []
    in_fence = False
    in_comment = False
    current: list[str] | None = None
    for lineno, raw in enumerate(lines, 1):
        line = raw.lstrip("\ufeff")
        if not in_comment and FENCE.match(line):
            in_fence = not in_fence
            if current is not None:
                current.append("")
            continue
        if in_fence:
            if current is not None:
                current.append("")
            continue
        text, in_comment = visible_line(line, in_comment)
        marker = MARKER.match(text)
        if marker:
            current = [marker.group(1)]
            sections.append((lineno, current))
            continue
        if current is not None and HEADING.match(text):
            current = None
            continue
        if current is not None:
            current.append(text)
    return sections


def label_state(body: list[str], pattern: re.Pattern) -> str:
    """'ok', 'empty', or 'missing' for a sub-label inside the body.

    Body lines are already reduced to visible text, so a label that
    only appeared in a fence, blockquote, inline code or HTML
    comment is absent here. A label counts only with visible text
    after it on its own line or on a following body line before the
    other sub-label begins.
    """
    for idx, line in enumerate(body):
        m = find_label(line, pattern)
        if not m:
            continue
        rest = m.group(1)
        for other in (BLOCKED, NOT_DONE):
            cut = find_label(rest, other)
            if cut:
                rest = rest[:cut.start()]
        if visible(rest):
            return "ok"
        for nxt in body[idx + 1:]:
            if find_label(nxt, BLOCKED) or find_label(nxt, NOT_DONE):
                break
            if visible(nxt):
                return "ok"
        return "empty"
    return "missing"


def check(text: str) -> tuple[int, list[str]]:
    sections = find_sections(text.splitlines())
    if not sections:
        return 1, ["MISSING_NOT_TESTED_SECTION"]
    first_line = sections[0][0]
    body: list[str] = []
    for _, part in sections:
        body.extend(part)
    if not any(visible(line) for line in body):
        return 1, [f"EMPTY_NOT_TESTED_SECTION line={first_line}"]
    problems = []
    for pattern, name in ((BLOCKED, "BLOCKED"), (NOT_DONE, "NOT_DONE_YET")):
        state = label_state(body, pattern)
        if state == "missing":
            problems.append(f"MISSING_{name} line={first_line}")
        elif state == "empty":
            problems.append(f"EMPTY_{name} line={first_line}")
    if problems:
        return 1, problems
    return 0, [f"OK not_tested_section line={first_line}"]


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print("usage: not_tested_guard.py <report>", file=sys.stderr)
        return 2
    try:
        text = Path(argv[1]).read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        print(f"UNREADABLE {argv[1]}: {exc.__class__.__name__}", file=sys.stderr)
        return 2
    code, lines = check(text)
    for line in lines:
        print(line)
    return code


if __name__ == "__main__":
    sys.exit(main(sys.argv))
