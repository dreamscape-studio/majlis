#!/usr/bin/env python3
"""Read-only lint: a review report must carry a labelled verdict
(مقبولة/مرفوضة, accepted/rejected), labelled non-empty evidence and
an explicit non-empty NOT TESTED. Prose mentions do not count; a
NOT TESTED heading followed by content does. Exit 0 valid, 1
missing/empty/malformed field (named), 2 absent, empty, binary or
non-UTF-8 input / no arguments. JSON per file; input never echoed."""
import json, re, sys
from pathlib import Path

VERDICTS = {"مقبولة", "مقبول", "مرفوضة", "مرفوض", "accepted", "rejected",
            "accept", "reject", "pass", "fail"}
LABELS = {
 "verdict": ["verdict", "الحكم", "حكم المراجعة", "النتيجة"],
 "evidence": ["evidence", "الدليل", "الأدلة"],
 "not_tested": ["not tested", "NOT TESTED", "غير مختبر", "لم يختبر", "لم يُختبر"],
}
PLACEHOLDERS = {"", "-", "--", "—", "...", "todo", "tbd", "n/a", "na", "none",
                "unknown", "غير معروف", "لا شيء"}
LINE = re.compile(r"^\s*(?:[-*+]\s*)?(?:#{1,6}\s*)?\**(?P<label>[^:\n]{1,40}?)\**\s*[:：]\s*(?P<value>.*)$")

def norm(s):
    return re.sub(r"\s+", " ", s.strip().strip("*_` ").lower())

def is_placeholder(v):
    return norm(v) in PLACEHOLDERS or len(norm(v)) < 3

def check(text):
    errors, found = [], {}
    lines = text.splitlines()
    for i, line in enumerate(lines):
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
    if "verdict" not in found:
        errors.append("MISSING_VERDICT")
    else:
        first = norm(found["verdict"]).split(" ")[0].strip(".,؛،") if norm(found["verdict"]) else ""
        if first not in VERDICTS:
            errors.append("MALFORMED_VERDICT")
    for field in ("evidence", "not_tested"):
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
        try:
            raw = Path(name).read_bytes()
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
