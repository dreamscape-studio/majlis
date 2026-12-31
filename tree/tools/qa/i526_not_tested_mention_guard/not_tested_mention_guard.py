#!/usr/bin/env python3
"""I-526 NOT TESTED mention guard for delivery reports.

A delivery report must carry a visible, explicit ``NOT TESTED``
section (Arabic equivalents accepted) with at least one named item.
This guard checks presence only: classification of items
(BLOCKED / NOT DONE YET, owner, next, dates) is I-514/I-525 scope,
not this one.

Fail-closed findings (exit 1, JSON, line numbers, never echoing the
report text):

* ``NOT_TESTED_MENTION_MISSING_SECTION`` -- no visible section
  header at all.  A header hidden in fenced code (closed or not),
  indented code, a quote line, inline code, or an HTML comment does
  not count, and neither does a prose sentence that merely mentions
  the words mid-line or without the header shape.
* ``NOT_TESTED_MENTION_EMPTY_SECTION`` -- a visible header whose
  section holds no named item: nothing after it, only blank lines,
  only placeholders (``لا يوجد``, ``none``, ``TBD``, ``...``), or
  items that appear only under a later heading.  Every visible
  section is judged on its own, so an empty section beside a full
  one still fails.

A header is a line that starts (after an optional bullet, markdown
heading marks, or bold) with ``NOT TESTED`` / ``غير مختبر`` /
``لم يختبر``, optionally followed by a short qualifier and a colon
(``NOT TESTED يبقى:``, ``NOT TESTED عندي:``), a colon directly, a
dash, or end of line.  Inline content after the colon counts as
items.  The section runs until the next markdown heading, the next
NOT TESTED header, a horizontal rule, or end of file.

Unreadable input, a directory, invalid UTF-8, or a wrong argument
count exits 2 with ``INPUT_UNREADABLE`` and no traceback.
Read-only, standard library only.
"""

import json
import re
import sys

CODE_MISSING_SECTION = "NOT_TESTED_MENTION_MISSING_SECTION"
CODE_EMPTY_SECTION = "NOT_TESTED_MENTION_EMPTY_SECTION"
CODE_INPUT_UNREADABLE = "INPUT_UNREADABLE"

_PLACEHOLDERS = {
    "", ".", "..", "...", "…", "-", "—", "–", "tbd", "todo", "n/a",
    "na", "unknown", "none", "null", "nil", "غير معروف", "لا يوجد",
    "لا شيء", "قيد التحديد", "لاحقًا", "لاحقا", "يحدد لاحقًا",
    "pending", "to be determined", "to be determined later",
    "سيتم التحديد لاحقًا", "سيتم التحديد لاحقا",
    "يحدد فيما بعد", "يُحدد فيما بعد",
}

# A free-phrase placeholder as the sole item names nothing (I-526 R1):
# "سيتم التحديد لاحقًا" / "يحدد فيما بعد" / "to be determined later" /
# "pending" must fail closed, while a placeholder beside a named item
# still passes because the named segment counts on its own.
_PLACEHOLDER_PHRASE_RE = re.compile(
    r"^(?:"
    r"(?:سيتم|سوف يتم|يحدد|يُحدد|سيحدد|سيُحدد|تحدد|يُحدَّد)"
    r"(?:\s+\S+){0,3}?\s*(?:لاحقًا|لاحقا|فيما بعد|بعد ذلك|بعدين)?"
    r"|to\s+be\s+(?:determined|decided|named|filled|added)"
    r"(?:\s+later)?"
    r"|pending(?:\s+(?:determination|decision|review))?"
    r"|tbd|todo"
    r")\s*[.。…]*$",
    re.IGNORECASE)

_FENCE_RE = re.compile(r"^\s{0,3}(`{3,}|~{3,})")
_QUOTE_RE = re.compile(r"^\s{0,3}>")
_HEADING_RE = re.compile(r"^\s{0,3}#{1,6}\s+\S")
_RULE_RE = re.compile(r"^\s{0,3}(?:-{3,}|\*{3,}|_{3,})\s*$")
_INDENTED_CODE_RE = re.compile(r"^(?: {4}|\t)(?![-*•]\s|\d+[.)]\s)")
_INLINE_CODE_RE = re.compile(r"(`+)(?:(?!\1).)*\1")
_HTML_COMMENT_RE = re.compile(r"<!--.*?-->", re.DOTALL)
_BULLET_PREFIX_RE = re.compile(
    r"^\s{0,3}(?:[-*•]\s+|\d{1,3}[.)]\s+)")

_HEADER_RE = re.compile(
    r"^\s{0,3}(?:[-*•]\s+)?(?:#{1,6}\s+)?(?:\*\*|__)?\s*"
    r"(?:NOT[\s_-]+TESTED|غير\s+مُ?ختبَ?ر|لم\s+يُ?ختبَ?ر)"
    r"(?:\*\*|__)?"
    r"(?:"
    r"\s*(?::|：)\s*(?:\*\*|__)?\s*(?::|：)?\s*(?P<inline>.*)$"
    r"|\s+(?:[^\s:：؛;.!؟?]{1,20}\s+){0,3}[^\s:：؛;.!؟?]{1,20}\s*"
    r"(?::|：)\s*(?:\*\*|__)?\s*(?P<qualified>.*)$"
    r"|\s*(?:-|—|–)\s+(?P<dashed>.*)$"
    r"|\s*$"
    r")",
    re.IGNORECASE,
)


def _visible_lines(text):
    """Yield (lineno, line) with hidden text removed.

    Fenced code (an unclosed fence hides to end of file), indented
    code, quote lines, HTML comments, and inline code spans never
    satisfy the section and never supply an item.
    """
    text = _HTML_COMMENT_RE.sub(
        lambda m: "\n" * m.group(0).count("\n"), text)
    # An unclosed HTML comment hides the rest of the file.
    if "<!--" in text:
        text = text[:text.index("<!--")]
    fence = None
    for lineno, raw in enumerate(text.splitlines(), 1):
        fence_match = _FENCE_RE.match(raw)
        if fence is not None:
            if fence_match and fence_match.group(1)[0] == fence:
                fence = None
            continue
        if fence_match:
            fence = fence_match.group(1)[0]
            continue
        if _QUOTE_RE.match(raw):
            continue
        if _INDENTED_CODE_RE.match(raw):
            continue
        line = _INLINE_CODE_RE.sub("", raw)
        yield lineno, line


def _is_named(content):
    """True when content names at least one real item.

    Placeholder segments separated by ``؛`` or ``;`` do not count;
    a segment counts only if it carries a letter or digit and is
    not itself a placeholder.
    """
    for segment in re.split(r"[؛;]", content):
        cleaned = _BULLET_PREFIX_RE.sub("", segment)
        cleaned = cleaned.strip(" \t*_.…-—–:：")
        if cleaned.lower() in _PLACEHOLDERS:
            continue
        if _PLACEHOLDER_PHRASE_RE.match(cleaned):
            continue
        if re.search(r"[^\W_]", cleaned, re.UNICODE):
            return True
    return False


def check(text):
    """Return a list of findings for one delivery report text."""
    sections = []  # [header_lineno, has_named_item]
    current = None
    for lineno, line in _visible_lines(text):
        header = _HEADER_RE.match(line)
        if header:
            inline = (header.group("inline")
                      or header.group("qualified")
                      or header.group("dashed") or "")
            current = [lineno, _is_named(inline)]
            sections.append(current)
            continue
        if current is None:
            continue
        if _HEADING_RE.match(line) or _RULE_RE.match(line):
            current = None
            continue
        if line.strip() and _is_named(line):
            current[1] = True
    if not sections:
        return [{"code": CODE_MISSING_SECTION, "line": None}]
    return [{"code": CODE_EMPTY_SECTION, "line": lineno}
            for lineno, named in sections if not named]


def main(argv):
    if len(argv) != 2:
        print(json.dumps({"code": CODE_INPUT_UNREADABLE,
                          "error": "usage: "
                                   "not_tested_mention_guard.py FILE"}))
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
