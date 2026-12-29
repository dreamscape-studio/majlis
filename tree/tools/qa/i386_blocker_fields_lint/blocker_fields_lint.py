#!/usr/bin/env python3
"""Read-only lint: a blocker report must separate BLOCKED, a named
reason, an owner, a next step and an explicit NOT TESTED, each as a
labelled line (English or Arabic) with a non-empty, non-placeholder
value. A NOT TESTED heading followed by content also counts.
Exit 0 valid, 1 missing/empty/placeholder field (named), 2 absent,
empty, binary or non-UTF-8 input / no arguments. JSON per file;
input text is never echoed."""
import json, re, sys
from pathlib import Path

LABELS = {
 "reason": ["reason", "cause", "blocker reason", "السبب", "سبب العائق", "العائق"],
 "owner": ["owner", "unblock owner", "who can unblock", "المالك", "المسؤول", "من يفك العائق", "يفك العائق"],
 "next_step": ["next step", "next", "الخطوة التالية", "الخطوة القادمة"],
 "not_tested": ["not tested", "NOT TESTED", "غير مختبر", "لم يختبر", "لم يُختبر"],
}
PLACEHOLDERS = {"", "-", "--", "—", "...", "todo", "tbd", "n/a", "na", "none",
                "unknown", "غير معروف", "لا شيء", "يحدد لاحقا", "يحدد لاحقًا"}
LINE = re.compile(r"^\s*(?:[-*+]\s*)?(?:#{1,6}\s*)?\**(?P<label>[^:\n]{1,40}?)\**\s*[:：]\s*(?P<value>.*)$")
BLOCKED_LINE = re.compile(r"^\s*(?:[-*+]\s*)?(?:#{1,6}\s*)?\**(?:BLOCKED|status|الحالة)\b[^:\n]*[:：]\s*(?P<value>.*)$", re.I)
BLOCKED_WORD = re.compile(r"\bBLOCKED\b")

def norm(s):
    return re.sub(r"\s+", " ", s.strip().strip("*_` ").lower())

def is_placeholder(v):
    return norm(v) in PLACEHOLDERS or len(norm(v)) < 3

def check(text):
    errors, found = [], {}
    lines = text.splitlines()
    blocked = False
    for i, line in enumerate(lines):
        m = BLOCKED_LINE.match(line)
        if m and (BLOCKED_WORD.search(line) or norm(m.group("value")).startswith("blocked")):
            blocked = True
            # "BLOCKED: <reason>" also names the reason.
            v = m.group("value").strip()
            v = re.sub(r"^blocked\b[\s—-]*", "", v, flags=re.I).strip()
            if v and not is_placeholder(v):
                found.setdefault("reason", v)
            continue
        if re.match(r"^\s*(?:#{1,6}\s*)?\**NOT TESTED\**\s*$", line, re.I):
            for nxt in lines[i+1:]:
                if nxt.strip():
                    if not nxt.lstrip().startswith("#"):
                        found.setdefault("not_tested", nxt.strip())
                    break
            continue
        m = LINE.match(line)
        if not m:
            continue
        label = norm(m.group("label"))
        for field, names in LABELS.items():
            if label in [norm(n) for n in names]:
                found.setdefault(field, m.group("value").strip())
    if not blocked:
        errors.append("MISSING_BLOCKED")
    for field in ("reason", "owner", "next_step", "not_tested"):
        if field not in found:
            errors.append("MISSING_" + field.upper())
        elif is_placeholder(found[field]):
            errors.append("EMPTY_" + field.upper())
    return errors

def main(argv):
    if not argv:
        print(json.dumps({"status": "ERROR", "errors": ["NO_ARGUMENTS"]}))
        return 2
    worst = 0
    for name in argv:
        p = Path(name)
        try:
            raw = p.read_bytes()
        except OSError:
            print(json.dumps({"file": name, "status": "ERROR", "errors": ["ABSENT"]}))
            worst = 2; continue
        if not raw.strip() or b"\x00" in raw:
            print(json.dumps({"file": name, "status": "ERROR", "errors": ["EMPTY_OR_BINARY"]}))
            worst = 2; continue
        try:
            text = raw.decode("utf-8")
        except UnicodeDecodeError:
            print(json.dumps({"file": name, "status": "ERROR", "errors": ["NON_UTF8"]}))
            worst = 2; continue
        errors = check(text)
        print(json.dumps({"file": name, "status": "FAIL" if errors else "PASS",
                          "errors": errors}, ensure_ascii=False))
        if errors and worst == 0:
            worst = 1
    return worst

if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
