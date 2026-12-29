#!/usr/bin/env python3
"""I-517 guard: every NOT TESTED item in a delivery message must be split.

Each item must be classified as either:
  - BLOCKED, with a named (non-placeholder) reason, or
  - NOT DONE YET, with a non-placeholder owner and next step.
An absent section, an empty section, or an unsplit (unclassified) item fails.

Only visible text counts: fenced code (including an unclosed fence),
inline code, blockquotes and HTML comments (including unclosed) are stripped
before checking, so a hidden section cannot satisfy the guard.

Exit codes: 0 = pass, 1 = violations found, 2 = usage / unreadable file.
"""
import json
import re
import sys
from pathlib import Path

PLACEHOLDERS = {
    "", "-", "--", "—", "...", "…", "tbd", "unknown", "n/a", "na", "none",
    "غير معروف", "يحدد لاحقًا", "يحدد لاحقا", "لاحقًا", "لاحقا", "?",
}

HEADER_RE = re.compile(r"^\s{0,3}(?:#{1,6}\s*)?(?:[-*+]\s*)?\*{0,2}NOT\s+TESTED(?:\s*:\*{0,2}|\*{0,2}\s*:)\s*(.*)$", re.IGNORECASE)
MARKER_RE = re.compile(r"\b(BLOCKED|NOT\s+DONE\s+YET)\b\s*[:\-—]?\s*", re.IGNORECASE)
BULLET_RE = re.compile(r"^\s*(?:[-*+]|\d+[.)])\s+(.*)$")
OWNER_RE = re.compile(r"(?:owner|المالك|مالك)\s*[:：]\s*([^;؛\n]+)", re.IGNORECASE)
NEXT_RE = re.compile(r"(?:next|الخطوة التالية|التالي)\s*[:：]\s*([^;؛\n]+)", re.IGNORECASE)
SIGNATURE_RE = re.compile(r"^\s*(?:—|--)\s*\S")


def strip_hidden(text: str) -> str:
    """Remove fenced code, HTML comments, blockquotes and inline code."""
    out, in_fence = [], False
    for line in text.splitlines():
        if re.match(r"^\s*(```|~~~)", line):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        if re.match(r"^\s*>", line):
            continue
        out.append(line)
    text = "\n".join(out)
    # HTML comments, including an unclosed one running to end of text.
    text = re.sub(r"<!--.*?(?:-->|$)", "", text, flags=re.DOTALL)
    # Inline code spans.
    text = re.sub(r"`[^`\n]*`", "", text)
    return text


def is_placeholder(value: str) -> bool:
    v = value.strip().strip(".*_ ").lower()
    return v in PLACEHOLDERS or bool(re.fullmatch(r"[.\-—…? ]+", v))


def check_item(item: str, violations: list, where: str) -> None:
    """Validate one classified item's payload (text after its marker)."""
    kind, payload = item
    payload = payload.strip(" ;؛")
    if kind == "BLOCKED":
        # Reason is the payload before any owner/next annotation.
        reason = re.split(r"(?:owner|المالك|مالك|next|الخطوة التالية)\s*[:：]", payload, flags=re.IGNORECASE)[0]
        reason = re.sub(r"منذ\s+\d{4}-\d{2}-\d{2}\s*$", "", reason.strip(" ;؛,،"))
        if is_placeholder(reason) or len(reason.split()) < 2:
            violations.append({"code": "BLOCKED_WITHOUT_NAMED_REASON", "where": where, "item": payload[:120]})
    else:  # NOT DONE YET
        owner = OWNER_RE.search(payload)
        nxt = NEXT_RE.search(payload)
        if not owner or is_placeholder(owner.group(1)):
            violations.append({"code": "NOT_DONE_YET_WITHOUT_OWNER", "where": where, "item": payload[:120]})
        if not nxt or is_placeholder(nxt.group(1)):
            violations.append({"code": "NOT_DONE_YET_WITHOUT_NEXT", "where": where, "item": payload[:120]})


def check_text(text: str, where: str = "<text>") -> list:
    violations = []
    lines = strip_hidden(text).splitlines()
    header_idx = None
    inline_rest = ""
    for i, line in enumerate(lines):
        m = HEADER_RE.match(line)
        if m:
            header_idx, inline_rest = i, m.group(1).strip()
            break
    if header_idx is None:
        return [{"code": "MISSING_NOT_TESTED", "where": where}]

    # Collect the section: inline rest of the header line, then following
    # lines until a blank line, a heading, or a signature line.
    section_lines = []
    if inline_rest:
        section_lines.append(inline_rest)
    for line in lines[header_idx + 1:]:
        if not line.strip() or re.match(r"^\s*#{1,6}\s", line) or SIGNATURE_RE.match(line):
            break
        section_lines.append(line.strip())
    if not section_lines:
        return [{"code": "EMPTY_NOT_TESTED", "where": where}]

    items = 0
    for raw in section_lines:
        bullet = BULLET_RE.match(raw)
        body = bullet.group(1).strip() if bullet else raw
        markers = list(MARKER_RE.finditer(body))
        if not markers:
            violations.append({"code": "UNSPLIT_ITEM", "where": where, "item": body[:120]})
            continue
        lead = body[:markers[0].start()].strip(" ;؛,،-")
        if lead:
            violations.append({"code": "UNSPLIT_ITEM", "where": where, "item": lead[:120]})
        for j, mk in enumerate(markers):
            end = markers[j + 1].start() if j + 1 < len(markers) else len(body)
            kind = re.sub(r"\s+", " ", mk.group(1).upper())
            check_item((kind, body[mk.end():end]), violations, where)
            items += 1
    if items == 0 and not violations:
        violations.append({"code": "EMPTY_NOT_TESTED", "where": where})
    return violations


def main(argv):
    if not argv:
        print(json.dumps({"ok": False, "error": "usage: not_tested_split_guard.py FILE..."}))
        return 2
    all_violations = []
    for name in argv:
        try:
            text = Path(name).read_text(encoding="utf-8")
        except OSError as exc:
            print(json.dumps({"ok": False, "error": f"cannot read {name}: {exc.strerror}"}))
            return 2
        all_violations.extend(check_text(text, name))
    print(json.dumps({"ok": not all_violations, "violations": all_violations}, ensure_ascii=False))
    return 0 if not all_violations else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
