#!/usr/bin/env python3
"""I-511 unread arithmetic guard (Muse 15).

Verifies the arithmetic of unread counts explicitly declared in a pulse:
    unread_before - read_count == unread_after
and that the last read seq does not exceed the last declared seq.

Declarations may be Arabic or English, with ASCII digits, Arabic-Indic
digits (٠-٩), Extended Arabic-Indic digits (۰-۹), or number words.
Anything hidden in a fenced code block, a blockquote line, or inline
code is not a declaration and is ignored. An unclosed fence hides the
rest of the file.

Exit codes: 0 clean, 1 violations, 2 unreadable input. Output is JSON
with violation codes and the declared numbers only; the input text is
never echoed back.
"""

import json
import re
import sys
from pathlib import Path

DIGIT_TRANSLATION = {}
for i in range(10):
    DIGIT_TRANSLATION[0x0660 + i] = str(i)  # Arabic-Indic
    DIGIT_TRANSLATION[0x06F0 + i] = str(i)  # Extended Arabic-Indic

NUMBER_WORDS = {
    # English
    "zero": 0, "one": 1, "two": 2, "three": 3, "four": 4, "five": 5,
    "six": 6, "seven": 7, "eight": 8, "nine": 9, "ten": 10,
    "eleven": 11, "twelve": 12, "thirteen": 13, "fourteen": 14,
    "fifteen": 15, "sixteen": 16, "seventeen": 17, "eighteen": 18,
    "nineteen": 19, "twenty": 20, "thirty": 30, "forty": 40,
    "fifty": 50, "sixty": 60, "seventy": 70, "eighty": 80, "ninety": 90,
    # Arabic
    "صفر": 0, "واحد": 1, "واحدة": 1, "اثنان": 2, "اثنين": 2,
    "ثلاثة": 3, "ثلاث": 3, "أربعة": 4, "أربع": 4, "خمسة": 5, "خمس": 5,
    "ستة": 6, "ست": 6, "سبعة": 7, "سبع": 7, "ثمانية": 8, "ثماني": 8,
    "تسعة": 9, "تسع": 9, "عشرة": 10, "عشر": 10, "أحد": 11,
    "عشرون": 20, "عشرين": 20, "ثلاثون": 30, "ثلاثين": 30,
    "أربعون": 40, "أربعين": 40, "خمسون": 50, "خمسين": 50,
    "ستون": 60, "ستين": 60, "سبعون": 70, "سبعين": 70,
    "ثمانون": 80, "ثمانين": 80, "تسعون": 90, "تسعين": 90,
}

_WORD = "|".join(sorted(NUMBER_WORDS, key=len, reverse=True))
# A number token: digits (any of the three digit sets) or a number word,
# optionally compounded ("twenty-five", "خمسة وعشرون").
NUM = (
    r"(?:[0-9٠-٩۰-۹]+(?:[,٬][0-9٠-٩۰-۹]+)*"
    r"|(?:" + _WORD + r")(?:\s*[- ]\s*(?:" + _WORD + r")|\s+و\s*(?:" + _WORD + r"))?)"
)
SEP = r"[\s:：=]*"


def parse_number(token):
    token = token.strip().translate(DIGIT_TRANSLATION).replace(",", "").replace("٬", "")
    if token.isdigit():
        return int(token)
    parts = re.split(r"\s*[- ]\s*|\s+و\s*", token)
    values = [NUMBER_WORDS[p] for p in parts if p]
    if not values:
        return None
    if len(values) == 1:
        return values[0]
    # Compound: tens + unit in either order ("twenty five", "خمسة وعشرون").
    return sum(values)


def strip_hidden(text):
    """Remove fenced code, blockquote lines and inline code."""
    kept = []
    fence = None
    for line in text.splitlines():
        stripped = line.lstrip()
        marker = None
        if stripped.startswith("```"):
            marker = "```"
        elif stripped.startswith("~~~"):
            marker = "~~~"
        if fence is not None:
            if marker == fence:
                fence = None
            continue
        if marker is not None:
            fence = marker
            continue
        if stripped.startswith(">"):
            continue
        kept.append(line)
    text = "\n".join(kept)
    # HTML comments (unclosed extends to end of file).
    text = re.sub(r"<!--.*?(?:-->|\Z)", " ", text, flags=re.S)
    # Escaped backticks do not open a code span.
    text = text.replace("\\`", "\x00")
    # Inline code spans (single or double backticks), same line only.
    text = re.sub(r"``(?:[^`\n]|`(?!`))*``", " ", text)
    text = re.sub(r"`[^`\n]*`", " ", text)
    text = text.replace("\x00", "`")
    # Label noise: tatweel, diacritics, NBSP and bidi marks.
    text = re.sub(r"[\u0640\u064b-\u0652\u200e\u200f\ufeff]", "", text)
    text = text.replace("\u00a0", " ")
    return text


# Each field: list of regexes with one capture group for the number.
PATTERNS = {
    "unread_before": [
        r"غير\s+المقروء" + SEP + r"(" + NUM + r")\s+(?:قبل\s+القراءة|عند\s+الفحص|وقت\s+الفحص|قبل)",
        r"غير\s+المقروء\s+(?:قبل\s+القراءة|عند\s+الفحص|وقت\s+الفحص|قبل)" + SEP + r"(" + NUM + r")",
        r"(?i)\bunread\b" + SEP + r"(" + NUM + r")\s+(?:before|at\s+(?:the\s+)?check)",
        r"(?i)\bunread\s+(?:before(?:\s+reading)?|at\s+(?:the\s+)?check)" + SEP + r"(" + NUM + r")",
        r"(?i)\b(" + NUM + r")\s+unread\s+before\b",
    ],
    "unread_after": [
        r"غير\s+المقروء" + SEP + r"(" + NUM + r")\s+بعد\s+القراءة",
        r"غير\s+المقروء\s+(?:بعد\s+القراءة|بعد)" + SEP + r"(" + NUM + r")",
        r"(?i)\bunread\b" + SEP + r"(" + NUM + r")\s+after\b",
        r"(?i)\bunread\s+after(?:\s+reading)?" + SEP + r"(" + NUM + r")",
        r"(?i)\b(" + NUM + r")\s+unread\s+after\b",
    ],
    "read_count": [
        r"(?<!غير\s)(?<!seq\s)(?:عدد\s+)?المقروء" + SEP + r"(" + NUM + r")(?!\s*(?:قبل|بعد))",
        r"قرأت\s+(" + NUM + r")\s+(?:رسالة|رسائل|رساله)",
        r"(?:قُرئ|قرئ|قُرئت|قرئت|تمت\s+قراءة)\s+(" + NUM + r")",
        r"قرأت\s+(" + NUM + r")(?!\s*(?:seq|حتى|إلى))",
        r"(?i)\bread\s+count" + SEP + r"(" + NUM + r")",
        r"(?i)(?<!will\s)(?<!to\s)\bread\s+(" + NUM + r")\s+(?:messages?|msgs?)\b",
        r"(?i)\b(" + NUM + r")\s+(?:messages?\s+)?read\b(?!\s+seq)",
    ],
    "last_read_seq": [
        r"آخر\s+seq\s+مقروء" + SEP + r"(" + NUM + r")",
        r"قرأت\s+(?:حتى|إلى)\s+seq" + SEP + r"(" + NUM + r")",
        r"(?i)\blast\s+read\s+seq" + SEP + r"(" + NUM + r")",
        r"(?i)\bread\s+(?:through|up\s+to|until)\s+seq" + SEP + r"(" + NUM + r")",
        r"(?i)\blastReadSeq" + SEP + r"(" + NUM + r")",
    ],
    "last_declared_seq": [
        r"آخر\s+seq\s+(?:معلن|مُعلن)" + SEP + r"(" + NUM + r")",
        r"آخر\s+seq(?!\s+مقروء)" + SEP + r"(" + NUM + r")",
        r"(?i)\blast\s+declared\s+seq" + SEP + r"(" + NUM + r")",
        r"(?i)\blastSeq" + SEP + r"(" + NUM + r")",
        r"(?i)\blast\s+seq" + SEP + r"(" + NUM + r")",
    ],
}


def extract(text):
    """Return {field: set(values)} from visible (non-hidden) text."""
    visible = re.sub(r"[ \t]+", " ", strip_hidden(text))
    found = {}
    for field, regexes in PATTERNS.items():
        values = set()
        for regex in regexes:
            for match in re.finditer(regex, visible):
                value = parse_number(match.group(1))
                if value is not None:
                    values.add(value)
        if values:
            found[field] = values
    # "غير المقروء N" with no before/after qualifier counts as a declared
    # unread count (so the declaration is not missing) but takes no part
    # in the equation unless qualified. Track it separately.
    plain = set()
    for match in re.finditer(r"غير\s+المقروء" + SEP + r"(" + NUM + r")", visible):
        value = parse_number(match.group(1))
        if value is not None:
            plain.add(value)
    for match in re.finditer(r"(?i)\bunread\b" + SEP + r"(" + NUM + r")", visible):
        value = parse_number(match.group(1))
        if value is not None:
            plain.add(value)
    if plain:
        found["unread_plain"] = plain
    return found


def check(text):
    found = extract(text)
    violations = []

    declared = {}
    for field, values in found.items():
        if field == "unread_plain":
            continue
        if len(values) > 1:
            violations.append({
                "code": "CONFLICTING_DECLARATION",
                "field": field,
                "values": sorted(values),
            })
        else:
            declared[field] = next(iter(values))

    visible = re.sub(r"[ \t]+", " ", strip_hidden(text))
    for match in re.finditer(
            r"(?:غير\s+المقروء|المقروء|(?i:unread|read))" + SEP +
            r"-\s*(" + NUM + r")", visible):
        violations.append({
            "code": "NEGATIVE_COUNT",
            "value": -(parse_number(match.group(1)) or 0),
        })

    if not any(k in found for k in
               ("unread_before", "unread_after", "unread_plain")):
        violations.append({"code": "MISSING_UNREAD_DECLARATION"})

    before = declared.get("unread_before")
    read = declared.get("read_count")
    after = declared.get("unread_after")

    if before is not None and read is not None and after is not None:
        if before - read != after:
            violations.append({
                "code": "UNREAD_ARITHMETIC_MISMATCH",
                "unread_before": before,
                "read_count": read,
                "unread_after": after,
                "expected_after": before - read,
            })
    elif before is not None and after is not None and after > before:
        violations.append({
            "code": "UNREAD_ARITHMETIC_MISMATCH",
            "unread_before": before,
            "unread_after": after,
            "expected_after_at_most": before,
        })
    elif before is not None and read is not None and read > before:
        violations.append({
            "code": "UNREAD_ARITHMETIC_MISMATCH",
            "unread_before": before,
            "read_count": read,
            "expected_after": before - read,
        })

    last_read = declared.get("last_read_seq")
    last_declared = declared.get("last_declared_seq")
    if (last_read is not None and last_declared is not None
            and last_read > last_declared):
        violations.append({
            "code": "LAST_READ_SEQ_EXCEEDS_DECLARED",
            "last_read_seq": last_read,
            "last_declared_seq": last_declared,
        })

    return declared, violations


def main(argv):
    if len(argv) < 2:
        print(json.dumps({"ok": False, "violations": [
            {"code": "UNREADABLE_INPUT", "reason": "no input file"}]}))
        return 2
    all_violations = []
    for name in argv[1:]:
        try:
            text = Path(name).read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            print(json.dumps({"ok": False, "violations": [
                {"code": "UNREADABLE_INPUT", "file": name}]}))
            return 2
        if not text.strip():
            print(json.dumps({"ok": False, "violations": [
                {"code": "UNREADABLE_INPUT", "file": name,
                 "reason": "empty"}]}))
            return 2
        _, violations = check(text)
        for violation in violations:
            violation = dict(violation)
            violation["file"] = name
            all_violations.append(violation)
    print(json.dumps(
        {"ok": not all_violations, "violations": all_violations},
        ensure_ascii=False))
    return 0 if not all_violations else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
