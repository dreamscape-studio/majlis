#!/usr/bin/env python3
"""I-512 TL;DR length guard (staging/muse11/i512-tldr-length-guard/).

Rejects a visible message longer than 800 characters with no sound
TL;DR, and rejects any TL;DR longer than 200 characters. Exit 1
findings name the measured lengths. Hidden text (fenced code, quote
lines, inline code, HTML comments) counts neither toward the message
length nor as a TL;DR. Read-only, standard library only.
"""

import json
import re
import sys

MESSAGE_LIMIT = 800
TLDR_LIMIT = 200

CODE_TOO_LONG_WITHOUT_TLDR = "TLDR_LENGTH_GUARD_MESSAGE_TOO_LONG_WITHOUT_TLDR"
CODE_TLDR_TOO_LONG = "TLDR_LENGTH_GUARD_TLDR_TOO_LONG"
CODE_TLDR_EMPTY = "TLDR_LENGTH_GUARD_TLDR_EMPTY"
CODE_INPUT_UNREADABLE = "INPUT_UNREADABLE"

_PLACEHOLDERS = {
    "", ".", "..", "...", "…", "-", "—", "tbd", "todo", "n/a", "na",
    "unknown", "none", "null", "غير معروف", "لا يوجد", "قيد التحديد",
}

_FENCE_RE = re.compile(r"^\s{0,3}(`{3,}|~{3,})")
_QUOTE_RE = re.compile(r"^\s{0,3}>")
# A TL;DR label must start a line (optional bullet / bold) and carry a
# separator, so prose merely mentioning TL;DR is not a TL;DR.
# Indent is capped at 3 spaces: 4+ is an indented code block (R3).
_TLDR_RE = re.compile(
    r"^ {0,3}(?:[-*•] )?(?:\*\*|__)?"
    r"(?:TL\s*;\s*DR|TLDR|الملخص(?:\s+التنفيذي)?)"
    r"\s*(?:\*\*|__)?\s*[:：\-—]\s*(?:\*\*|__)?\s*(.*)$",
    re.IGNORECASE,
)
# A mention/heading starts the body even when glued: @Leader, #Heading (R2).
_BODY_START_RE = re.compile(r"^ {0,3}(?:[-*•]\s|#\S|@\S|#\s|@\s|\d+[.)]\s)")
_PLACEHOLDER_STRIP = " \t*_~()[]{}<>\"'«».,;:!?…-—•؟؛،"


def _is_placeholder(tldr):
    # Normalize surrounding punctuation/formatting (R1): **TBD**, (TBD),
    # TBD., TBD؟, غير معروف؛ and ~~TBD~~ are the same placeholder.
    norm = tldr.strip().lower().strip(_PLACEHOLDER_STRIP).strip()
    norm = norm.strip(_PLACEHOLDER_STRIP).strip()
    return norm in _PLACEHOLDERS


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
    # Remove `code` and ``code`` spans. An unclosed backtick run is
    # literal visible text in Markdown, so it hides nothing (R3).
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
                out.append(line[i:])
                break
            i = end + len(ticks)
        else:
            out.append(line[i])
            i += 1
    return "".join(out)


def visible_text(text):
    """Return the visible body: no fences, quotes, inline code, comments."""
    text = _strip_html_comments(text)
    kept = []
    fence = None  # (char, length) of the open fence
    for line in text.splitlines():
        m = _FENCE_RE.match(line)
        if fence is not None:
            if m and m.group(1)[0] == fence[0] and len(m.group(1)) >= fence[1]:
                fence = None
            continue
        if m:
            fence = (m.group(1)[0], len(m.group(1)))
            continue
        if _QUOTE_RE.match(line):
            continue
        kept.append(_strip_inline_code(line))
    # Keep leading indent of the first line so an indented TL;DR stays
    # indented (R3); length is measured on the stripped text below.
    return "\n".join(kept).strip("\n")


def find_tldrs(visible):
    """Return TL;DR contents; a TL;DR runs to the next blank line."""
    lines = visible.splitlines()
    tldrs = []
    i = 0
    while i < len(lines):
        m = _TLDR_RE.match(lines[i])
        if not m:
            i += 1
            continue
        parts = [m.group(1).strip()]
        i += 1
        # A wrapped TL;DR paragraph runs to a blank line; a list item,
        # heading or mention line starts the body instead.
        while (
            i < len(lines)
            and lines[i].strip()
            and not _TLDR_RE.match(lines[i])
            and not _BODY_START_RE.match(lines[i])
        ):
            parts.append(lines[i].strip())
            i += 1
        tldrs.append(" ".join(p for p in parts if p).strip())
    return tldrs


def check_text(text):
    """Return a list of finding dicts (empty when the message passes)."""
    visible = visible_text(text)
    message_length = len(visible.strip())
    findings = []
    sound = False
    for tldr in find_tldrs(visible):
        if _is_placeholder(tldr):
            findings.append({
                "code": CODE_TLDR_EMPTY,
                "message_length": message_length,
                "tldr_length": len(tldr),
                "tldr_limit": TLDR_LIMIT,
            })
        elif len(tldr) > TLDR_LIMIT:
            findings.append({
                "code": CODE_TLDR_TOO_LONG,
                "message_length": message_length,
                "tldr_length": len(tldr),
                "tldr_limit": TLDR_LIMIT,
            })
        else:
            sound = True
    if message_length > MESSAGE_LIMIT and not sound:
        findings.append({
            "code": CODE_TOO_LONG_WITHOUT_TLDR,
            "message_length": message_length,
            "message_limit": MESSAGE_LIMIT,
            "tldr_length": None,
            "tldr_limit": TLDR_LIMIT,
        })
    return findings


def main(argv):
    if len(argv) < 2:
        print(json.dumps([{"code": CODE_INPUT_UNREADABLE}]))
        return 2
    findings = []
    for path in argv[1:]:
        try:
            with open(path, encoding="utf-8") as fh:
                text = fh.read()
        except (OSError, UnicodeDecodeError):
            print(json.dumps([{"code": CODE_INPUT_UNREADABLE}]))
            return 2
        for finding in check_text(text):
            finding = {"file": path, **finding}
            findings.append(finding)
    print(json.dumps(findings, ensure_ascii=False))
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
