#!/usr/bin/env python3
"""I-523 R1: fail closed on an incomplete NOT TESTED section.

Every visible NOT TESTED section must split every item into:
  - BLOCKED: <named reason>; owner: <non-placeholder>; next: <non-placeholder>
  - NOT DONE YET: <item>; owner: <non-placeholder>; next: <non-placeholder>
Arabic labels محظور / غير منجز بعد are accepted for the two classes.
Both classes must be present in each section. Sections inside HTML
comments, backtick/tilde fences, or indented code do not count, and a
second incomplete section is not excused by a complete first one.
Duplicate owner/next fields in one item fail closed, as do free-form
deferral/unknown placeholders. Exit 0 clean, 1 deficiencies, 2 unreadable.
"""
import re
import sys
import unicodedata
from pathlib import Path

PLACEHOLDERS = {
    "", "-", "?", "tbd", "todo", "placeholder", "unknown", "n/a", "none",
    "nobody", "no one", "no-one", "noone", "someone", "anyone", "whoever",
    "later", "later on", "soon", "eventually", "sometime", "pending",
    "undetermined", "not yet determined", "not determined",
    "to be determined", "to be decided", "to be named", "to be assigned",
    "will decide later", "decide later", "determined later",
    "pending determination", "pending determination later",
    "pending decision", "pending decision later",
    "awaiting determination", "awaiting decision",
    "بلا مالك", "بلا خطوة", "غير معروف", "لاحقا", "فيما بعد", "قريبا",
    "بعدين", "في وقت لاحق", "غير محدد", "لم يحدد بعد", "لا مالك له",
    "لا مالك", "بدون مالك", "ليس له مالك", "ما له مالك", "غير معين",
    "أي شخص", "شخص ما", "أي حد", "حد ما", "شخص آخر",
    "سيتم تحديده فيما بعد", "سيتم تحديده لاحقا", "سيتم تحديدها لاحقا",
    "يحدد فيما بعد", "يحدد لاحقا", "تحدد فيما بعد", "تحدد لاحقا",
}
DEFERRAL_RE = re.compile(
    r"^(?:pending|awaiting)\s+(?:determination|decision)(?:\s+later)?$"
    r"|^(?:to be|will be)\s+(?:determined|decided|named|assigned)(?:\s+later)?$"
    r"|^(?:will\s+)?(?:decide|determine)\s+later$"
    r"|^(?:سيتم|سوف يتم|يتم)?\s*(?:تحديده|تحديدها|تحديد|يحدد|تحدد|سيحدد|ستحدد)"
    r"(?:\s+(?:فيما بعد|لاحقا|بعدين))?$")
BLOCKED = ("BLOCKED", "محظور")
NOT_DONE = ("NOT DONE YET", "NOT DONE", "غير منجز بعد", "غير منجز")


def normalize(value):
    value = unicodedata.normalize("NFKC", value)
    value = re.sub(r"[ً-ٰٟـ]", "", value)  # Arabic diacritics/tatweel
    value = value.replace("ًا", "ا")
    return re.sub(r"\s+", " ", value).strip().strip(".。").lower()


def visible_lines(text):
    text = re.sub(r"<!--.*?-->", "", text, flags=re.S)
    lines, fence = [], None
    prev_list = False
    for i, line in enumerate(text.splitlines(), 1):
        m = re.match(r"^ {0,3}(`{3,}|~{3,})(.*)$", line)
        if fence is not None:
            if m and m.group(1)[0] == fence[0] and len(m.group(1)) >= fence[1] \
                    and not m.group(2).strip():
                fence = None
            prev_list = False
            continue
        if m and not (m.group(1)[0] == "`" and "`" in m.group(2)):
            fence = (m.group(1)[0], len(m.group(1)))
            prev_list = False
            continue
        if re.match(r"^(?: {4}|\t)\S", line) and not prev_list:
            continue  # indented code block: hidden, does not count
        lines.append((i, line))
        s = line.strip()
        prev_list = bool(re.match(r"^[-*]\s", s)) or (prev_list and bool(s))
    return lines


def fields(body, names):
    return [m.group(1).strip() for m in re.finditer(
        r"(?:^|[;؛])\s*(?:" + "|".join(names) + r")\s*[:：]\s*([^;؛]+)",
        body, re.I)]


def bad(value):
    if value is None:
        return True
    norm = normalize(value)
    return norm in PLACEHOLDERS or bool(DEFERRAL_RE.match(norm))


def check(text):
    lines = visible_lines(text)
    starts = [idx for idx, (no, line) in enumerate(lines)
              if re.match(r"^\s*#{0,6}\s*NOT\s+TESTED\s*[:：]?\s*$", line, re.I)]
    if not starts:
        return ["MISSING_SECTION: no visible NOT TESTED section"]
    errors = []
    for pos, start in enumerate(starts):
        header_no = lines[start][0]
        end = starts[pos + 1] if pos + 1 < len(starts) else len(lines)
        items = []
        for no, line in lines[start + 1:end]:
            s = line.strip()
            if re.match(r"^#{1,6}\s", s) or re.match(r"^[A-Z][A-Z ]{2,}:\s*$", s):
                break
            if s.startswith(("-", "*")):
                items.append((no, s[1:].strip()))
            elif s and items:
                items[-1] = (items[-1][0], items[-1][1] + " " + s)
        if not items:
            errors.append(
                f"EMPTY_SECTION line {header_no}: NOT TESTED section has no items")
            continue
        seen = set()
        for no, body in items:
            cls = rest = None
            for label in BLOCKED:
                if re.match(re.escape(label) + r"\s*[:：]", body, re.I):
                    cls, rest = "BLOCKED", re.sub(r"^[^:：]+[:：]", "", body, count=1).strip()
            for label in NOT_DONE:
                if re.match(re.escape(label) + r"\s*[:：]", body, re.I):
                    cls, rest = "NOT_DONE", re.sub(r"^[^:：]+[:：]", "", body, count=1).strip()
            if cls is None:
                errors.append(
                    f"UNCLASSIFIED line {no}: item is neither BLOCKED nor NOT DONE YET")
                continue
            seen.add(cls)
            head = re.split(r"[;؛]", rest)[0].strip()
            reasons = fields(rest, ["reason", "because", "السبب", "بسبب"])
            reason = reasons[0] if reasons else head
            if cls == "BLOCKED" and (bad(reason) or any(bad(r) for r in reasons)):
                errors.append(f"MISSING_REASON line {no}: BLOCKED item has no named reason")
            if cls == "NOT_DONE" and bad(head):
                errors.append(f"MISSING_ITEM line {no}: NOT DONE YET item is empty")
            for names, code, dup in (
                    (["owner", "المالك", "المسؤول"], "MISSING_OWNER", "DUPLICATE_OWNER"),
                    (["next", "next step", "الخطوة التالية", "التالي"],
                     "MISSING_NEXT", "DUPLICATE_NEXT")):
                values = fields(rest, names)
                if not values or any(bad(v) for v in values):
                    errors.append(f"{code} line {no}: no non-placeholder {names[0]}")
                if len(values) > 1:
                    errors.append(
                        f"{dup} line {no}: duplicate {names[0]} fields are ambiguous")
        if "BLOCKED" not in seen:
            errors.append(
                f"MISSING_BLOCKED_CLASS line {header_no}: no BLOCKED item in the split")
        if "NOT_DONE" not in seen:
            errors.append(
                f"MISSING_NOT_DONE_CLASS line {header_no}: no NOT DONE YET item in the split")
    return errors


def main(argv):
    if len(argv) != 2:
        print("usage: not_tested_completeness_guard.py <file>", file=sys.stderr)
        return 2
    try:
        text = Path(argv[1]).read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        print(f"UNREADABLE: {exc}", file=sys.stderr)
        return 2
    errors = check(text)
    for e in errors:
        print(e)
    if errors:
        return 1
    print("OK: NOT TESTED split complete")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
