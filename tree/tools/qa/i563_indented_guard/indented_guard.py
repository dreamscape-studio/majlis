#!/usr/bin/env python3
"""I-563: reject a review verdict without inspectable evidence or
without an explicit NOT TESTED section, closing the indented-code
 gap declared NOT TESTED in I-561.

A review report passes only when its *visible* text (outside code
fences, blockquotes, inline code, HTML comments and indented
code blocks) carries all of:

  1. a verdict: ACCEPT / RETURN / PASS / REJECT / FAIL, or the Arabic
     قبول / إرجاع / رفض / سليم, as a word (a negated verdict such as
     "no PASS" / "بلا PASS" / "NOT ACCEPT" does not count);
  2. inspectable evidence: at least one concrete, checkable anchor --
     ``seq <n>``, a byte size (``<n> bytes`` / ``<n> بايت``), a
     ``SHA-256`` digest fragment, a named file with an extension, a
     test tally ``<n>/<m>``, or an exit code (``exit <n>`` /
     ``خروج <n>``). Evidence that appears only inside the NOT TESTED
     section, a fence, a quote, inline code or a comment does not
     count, and neither does a bare claim such as "tested OK";
  3. an explicit NOT TESTED section: a marker line beginning (after
     an optional heading/bullet/bold) with ``NOT TESTED``
     (``NOT_TESTED`` / ``NOT-TESTED``, any case), with visible,
     non-punctuation-only content in its body. A mention inside a
     sentence is not a section.

Outcomes (one line per problem, exit 1 if any):
  OK indented_guard verdict_line=L evidence=<kind> not_tested_line=M (0)
  MISSING_VERDICT
  MISSING_EVIDENCE
  MISSING_NOT_TESTED_SECTION
  EMPTY_NOT_TESTED_SECTION line=M

Unreadable / non-UTF-8 input and usage errors exit 2, no traceback.
Read-only, stdlib only. It checks that evidence is *cited*, never
that the cited evidence is true -- that stays the reviewer's job.
"""
import re
import sys
from pathlib import Path

ZERO_WIDTH = "​‌‍⁠﻿"
FENCE = re.compile(r"^\s{0,3}(```+|~~~+)")
INLINE_CODE = re.compile(r"(`+)(?:.+?)\1")
HEADING = re.compile(r"^\s{0,3}#{1,6}\s+\S")
MARKER = re.compile(
    r"^\s{0,3}(?:#{1,6}\s+|[-*+]\s+)?(?:\*\*|__)?\s*"
    r"NOT[ _\-]TESTED\b\s*(?:\*\*|__)?\s*[:：]?\s*(.*)$",
    re.IGNORECASE,
)
VERDICT = re.compile(
    r"\b(ACCEPT|RETURN|PASS|REJECT|FAIL)(?:ED|ES|S)?\b"
    r"|(قبول|إرجاع|رفض|سليم|مقبول|مرفوض)",
    re.IGNORECASE,
)
NEGATED = re.compile(
    r"(?:\bNOT\b|\bNO\b|\bNEVER\b|بلا|ليس|لا|غير|دون)\s*$", re.IGNORECASE
)
EVIDENCE = [
    ("seq", re.compile(r"\bseq\s*[:#]?\s*\d+", re.IGNORECASE)),
    ("bytes", re.compile(r"\d[\d,]*\s*(?:bytes?|بايت)\b", re.IGNORECASE)),
    ("sha256", re.compile(r"SHA-?256\s*[:=]?\s*[0-9a-f]{6,}", re.IGNORECASE)),
    ("file", re.compile(r"[\w.\-]+\.(?:md|zip|py|dart|json|txt|ya?ml|toml|png|jpg)\b", re.IGNORECASE)),
    ("tally", re.compile(r"\b\d+\s*/\s*\d+\b")),
    ("exit", re.compile(r"(?:\bexit(?:\s+code)?\s*[:=]?\s*\d+|خروج\s*[:=]?\s*\d+)", re.IGNORECASE)),
]


def visible(text: str) -> str:
    return "".join(ch for ch in text if ch not in ZERO_WIDTH).strip(
        " \t\r\n-*•.:;،؛"
    )


def strip_html_comments(line: str, in_comment: bool) -> tuple[str, bool]:
    out, rest = [], line
    while rest:
        if in_comment:
            end = rest.find("-->")
            if end == -1:
                return "".join(out), True
            rest, in_comment = rest[end + 3:], False
        else:
            start = rest.find("<!--")
            if start == -1:
                out.append(rest)
                break
            out.append(rest[:start])
            rest, in_comment = rest[start + 4:], True
    return "".join(out), in_comment


LIST_ITEM = re.compile(r"^(\s*)(?:[-*+]|\d{1,9}[.)])\s+\S")


def _indent(line: str) -> int:
    """Leading indent width; a tab counts as four spaces."""
    width = 0
    for ch in line:
        if ch == " ":
            width += 1
        elif ch == "\t":
            width += 4 - (width % 4)
        else:
            break
    return width


def visible_lines(lines: list[str]) -> list[str]:
    """Each line reduced to visible text; hidden lines become ''.

    Indented code (I-563): a line indented four or more spaces is a
    hidden code block when it starts at the document start, after a
    blank line, a heading, a fence or a quote -- and blank lines
    inside such a block do not end it. It is *visible* when it merely
    continues the paragraph directly above it (no blank line between,
    so it cannot interrupt the paragraph) or continues a list item
    (indented list content, including a nested list marker). Eight or
    more spaces inside a list is code within the list item: hidden.
    """
    out, in_fence, in_comment = [], False, False
    in_indented = False
    last_kind = "start"  # start|para|list|heading|block
    blank_since = True
    for raw in lines:
        line = raw.lstrip("\ufeff")
        if not line.strip():
            out.append("")
            blank_since = True
            continue
        if not in_comment and FENCE.match(line):
            in_fence = not in_fence
            in_indented = False
            last_kind, blank_since = "block", False
            out.append("")
            continue
        if in_fence:
            out.append("")
            continue
        text, in_comment = strip_html_comments(line, in_comment)
        if text.lstrip().startswith(">"):
            in_indented = False
            last_kind, blank_since = "block", False
            out.append("")
            continue
        indent = _indent(text)
        if indent >= 4:
            nested_list = bool(LIST_ITEM.match(text)) and indent < 8
            if in_indented:
                out.append("")
            elif indent >= 8 and last_kind == "list" and not blank_since:
                in_indented = True
                out.append("")
            elif last_kind == "list" and (nested_list or indent < 8):
                out.append(INLINE_CODE.sub(" ", text))
                last_kind = "list"
            elif last_kind == "para" and not blank_since:
                out.append(INLINE_CODE.sub(" ", text))
            else:
                in_indented = True
                out.append("")
            blank_since = False
            continue
        in_indented = False
        out.append(INLINE_CODE.sub(" ", text))
        if LIST_ITEM.match(text):
            last_kind = "list"
        elif HEADING.match(text):
            last_kind = "heading"
        else:
            last_kind = "para"
        blank_since = False
    return out


def check(text: str) -> tuple[int, list[str]]:
    lines = visible_lines(text.splitlines())

    # NOT TESTED sections and the lines belonging to them.
    sections: list[tuple[int, list[str]]] = []
    in_section: list[str] | None = None
    section_lines: set[int] = set()
    for lineno, line in enumerate(lines, 1):
        marker = MARKER.match(line)
        if marker:
            in_section = [marker.group(1)]
            sections.append((lineno, in_section))
            section_lines.add(lineno)
            continue
        if in_section is not None and HEADING.match(line):
            in_section = None
            continue
        if in_section is not None:
            in_section.append(line)
            section_lines.add(lineno)

    verdict_line = None
    evidence_kind = None
    for lineno, line in enumerate(lines, 1):
        if verdict_line is None and lineno not in section_lines:
            for m in VERDICT.finditer(line):
                if NEGATED.search(line[:m.start()]):
                    continue
                verdict_line = lineno
                break
        if evidence_kind is None and lineno not in section_lines:
            for kind, pattern in EVIDENCE:
                if pattern.search(line):
                    evidence_kind = kind
                    break

    problems = []
    if verdict_line is None:
        problems.append("MISSING_VERDICT")
    if evidence_kind is None:
        problems.append("MISSING_EVIDENCE")
    if not sections:
        problems.append("MISSING_NOT_TESTED_SECTION")
    elif not any(visible(part) for _, body in sections for part in body):
        problems.append(f"EMPTY_NOT_TESTED_SECTION line={sections[0][0]}")
    if problems:
        return 1, problems
    return 0, [
        f"OK indented_guard verdict_line={verdict_line} "
        f"evidence={evidence_kind} not_tested_line={sections[0][0]}"
    ]


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print("usage: indented_guard.py <review-report>", file=sys.stderr)
        return 2
    try:
        text = Path(argv[1]).read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        print(f"UNREADABLE {argv[1]}: {exc.__class__.__name__}", file=sys.stderr)
        return 2
    code, out = check(text)
    for line in out:
        print(line)
    return code


if __name__ == "__main__":
    sys.exit(main(sys.argv))
