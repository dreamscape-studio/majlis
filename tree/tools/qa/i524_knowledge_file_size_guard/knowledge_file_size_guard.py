#!/usr/bin/env python3
"""I-524: fail closed when a Knowledge file mention lacks a byte size.

Scope (staging/muse16/i524-knowledge-file-size-guard/ only).

Rule, per visible block (a bullet or paragraph plus its wrapped lines,
until a blank line, a new bullet, or a heading):
- Every mentioned file name (a token ending in a known file extension,
  optionally with a path prefix, optionally in inline code) must be
  paired with a declared size in bytes that follows it in the same
  block: "<name> 1234 بايت" / "<name> 1,234 bytes" / Arabic-Indic
  digits and بايتًا are accepted. A size in KB/MB/B alone, a bare
  number, or the word بايت without a number does not count.
- Every declared byte size must pair with an earlier unpaired file
  name in the same block; a size with no file name fails, and a size
  before its file name does not pair retroactively.
- Pairing is sequential (first unpaired file takes the next size), so
  "a.md, b.md: 100 بايت, 200 بايت" passes and two files with one
  size fail for the unpaired file. Each repeated mention needs its
  own size.
- A non-integer byte size (12.5 / 12٫5 / ٫5 بايت) is INVALID_SIZE
  and pairs with nothing; its integer tail is never captured alone.
- Mentions hidden in a closed fenced block, a blockquote, or a closed
  HTML comment do not count; a fence closes only on the same marker
  type (``` vs ~~~), so a mismatched marker is an unclosed fence and
  hides nothing after it. Inline code DOES count (deliveries name
  files that way). Absolute paths and URLs ending in a file name
  count as mentions and pair with a following size.
- Text with no file mention and no byte size passes vacuously.
  File names with no known extension are out of scope.

Exit 0 clean, 1 violations (one named error per unpaired item),
2 unreadable file / bad UTF-8 / usage error, with no traceback.
"""
import re
import sys
from pathlib import Path

EXTS = (
    "md|markdown|py|json|sha256|zip|txt|png|jpg|jpeg|gif|webp|svg|"
    "pdf|html|htm|css|js|ts|dart|yaml|yml|toml|csv|sh|xml|log|"
    "mp3|mp4|tar|gz|tgz|lock|sql|db|bin"
)
# File token: optional URL/absolute/relative path prefix, basename,
# known extension. The lookbehind keeps us from matching the tail
# of a longer word, while a leading slash still starts a mention.
FILE_RE = re.compile(
    r"(?<![\w.-])((?:[a-z][a-z0-9+.-]*://[\w.-]+(?::[0-9]+)?/)?"
    r"/?(?:[\w.-]+/)*[\w][\w.-]*\.(?:" + EXTS + r"))(?![\w])",
    re.IGNORECASE,
)
# Byte size: number (western/Arabic-Indic/extended digits, optional
# thousands separators , or ٬, optional decimal part (. , or the
# Arabic decimal separator ٫, also leading) to be rejected)
# then the byte unit. KB/MB/B alone deliberately do not match.
SIZE_RE = re.compile(
    r"(?<![\w.,٫-])((?:[0-9٠-٩۰-۹][0-9٠-٩۰-۹,٬]*"
    r"(?:[.,٫][0-9٠-٩۰-۹]+)?)|(?:[.,٫][0-9٠-٩۰-۹]+))"
    r"\s*(?:بايتًا|بايتاً|بايتات|بايت|bytes?)(?![\w])",
    re.IGNORECASE,
)
DIGITS = str.maketrans("٠١٢٣٤٥٦٧٨٩۰۱۲۳۴۵۶۷۸۹", "01234567890123456789")
FENCE_RE = re.compile(r"^\s*(```|~~~)")
BULLET_RE = re.compile(r"^\s*(?:[-*+]|\d+[.)])\s")
HEADING_RE = re.compile(r"^\s*#")


def visible_lines(text):
    """Yield (lineno, line) with closed fences/quotes/comments removed.

    An unclosed fence or HTML comment hides nothing: if no closing
    marker exists later, its lines stay visible (fail closed).
    """
    lines = text.splitlines()
    # Precompute fence pairing: a fence line opens only if a later
    # fence line with the same marker type closes it.
    fence_at = [(i, FENCE_RE.match(ln).group(1)[0])
                for i, ln in enumerate(lines) if FENCE_RE.match(ln)]
    hidden = set()
    i = 0
    while i < len(fence_at):
        start, marker = fence_at[i]
        close = next((j for j in range(i + 1, len(fence_at))
                      if fence_at[j][1] == marker), None)
        if close is None:
            # Unclosed (incl. mismatched marker): hides nothing after.
            break
        hidden.update(range(start, fence_at[close][0] + 1))
        i = close + 1
    # HTML comments: hide only closed spans.
    joined = "\n".join(lines)
    spans = []
    pos = 0
    while True:
        start = joined.find("<!--", pos)
        if start < 0:
            break
        end = joined.find("-->", start + 4)
        if end < 0:
            break
        spans.append((start, end + 3))
        pos = end + 3
    if spans:
        out, offset = [], 0
        for ln in lines:
            chars = list(ln)
            for s, e in spans:
                for j in range(max(s, offset), min(e, offset + len(ln))):
                    chars[j - offset] = " "
            out.append("".join(chars))
            offset += len(ln) + 1
        lines = out
    for idx, ln in enumerate(lines):
        if idx in hidden or ln.lstrip().startswith(">"):
            yield idx + 1, None
        else:
            yield idx + 1, ln


def blocks(text):
    """Split visible lines into blocks: bullet/paragraph + wraps."""
    current = []
    for lineno, ln in visible_lines(text):
        if ln is None or not ln.strip():
            if current:
                yield current
                current = []
            continue
        if re.match(r"^\s*(?:-{3,}|\*{3,}|_{3,})\s*$", ln):
            if current:
                yield current
                current = []
            continue
        if current and (BULLET_RE.match(ln) or HEADING_RE.match(ln)
                        or ln.lstrip().startswith("|")):
            yield current
            current = []
        current.append((lineno, ln))
    if current:
        yield current


def check(text):
    errors = []
    for block in blocks(text):
        pending = []  # (lineno, name) awaiting a size, FIFO
        for lineno, ln in block:
            events = []
            for m in FILE_RE.finditer(ln):
                events.append((m.start(), "file", m.group(1)))
            for m in SIZE_RE.finditer(ln):
                events.append((m.start(), "size", m.group(1)))
            for _, kind, value in sorted(events):
                if kind == "file":
                    pending.append((lineno, value))
                    continue
                norm = value.translate(DIGITS)
                groups = re.split(r"[,٬]", norm)
                # Thousands separators must group by three; a decimal
                # point or a short group (12,5) is not an integer size.
                grouped = (len(groups) == 1 or
                           (1 <= len(groups[0]) <= 3 and
                            all(len(g) == 3 and g.isdigit()
                                for g in groups[1:])))
                raw = "".join(groups)
                if "." in raw or "٫" in raw or not raw.isdigit() or not grouped:
                    errors.append(
                        f"KNOWLEDGE_FILE_SIZE_INVALID_SIZE line={lineno}")
                elif pending:
                    pending.pop(0)
                else:
                    errors.append(
                        "KNOWLEDGE_FILE_SIZE_SIZE_WITHOUT_FILE "
                        f"line={lineno} bytes={int(raw)}")
        for lineno, name in pending:
            errors.append(
                "KNOWLEDGE_FILE_SIZE_FILE_WITHOUT_SIZE "
                f"line={lineno} file={name}")
    return errors


def main(argv):
    if len(argv) < 2:
        print("usage: knowledge_file_size_guard.py <file> [file...]",
              file=sys.stderr)
        return 2
    status = 0
    for arg in argv[1:]:
        try:
            text = Path(arg).read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError) as exc:
            print(f"KNOWLEDGE_FILE_SIZE_UNREADABLE file={arg} {exc}",
                  file=sys.stderr)
            status = 2
            continue
        for err in check(text):
            print(f"{arg}: {err}")
            if status == 0:
                status = 1
    if status == 0:
        print("OK knowledge_file_size")
    return status


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
