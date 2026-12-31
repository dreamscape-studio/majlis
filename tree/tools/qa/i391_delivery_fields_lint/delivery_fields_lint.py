#!/usr/bin/env python3
"""I-391: read-only lint of a delivery report's required fields.

Required, each as a labelled field with non-empty, non-placeholder
content (a bare mention in prose does not count):
  evidence        label `evidence:` / heading, or Arabic label
  not_tested      label `NOT TESTED:` / heading, or Arabic label
  reviewer        label `reviewer:` / Arabic label, naming someone and
                  marked non-implementer (`non-implementer` / Arabic);
                  also accepted: `<name> review as non-implementer`
                  phrasing in Arabic. If an `implementer:` field names
                  the same person, that is SELF_REVIEW.
Clean -> exit 0. Missing/empty field or self-review -> exit 1, naming
field and code (MISSING_FIELD / EMPTY_FIELD /
MISSING_NON_IMPLEMENTER_MARKER / SELF_REVIEW).
Missing/empty/binary/non-UTF-8 input -> exit 2 (fail closed); in a
batch, 2 dominates 1. JSON per file on stdout, input never echoed.
"""
import json
import re
import sys

PLACEHOLDERS = {"", "-", "—", "–", "...", "…", "todo", "tbd", "n/a",
                "none", "null", "؟", "?", "لاحقًا", "لاحقا"}
LABELS = {
    "evidence": r"(?:evidence|الأدلة|الدليل|أدلة)",
    "not_tested": r"(?:not[\s_-]*tested|غير\s*مختبر|لم\s*يُختبر|لم\s*يختبر)",
    "reviewer": r"(?:reviewer|المراجع|مراجع)",
    "implementer": r"(?:implementer|المنفذ|منفذ)",
}
NON_IMPL = re.compile(r"non[\s-]?implementer|غير\s*(?:ال)?منفذ", re.I)
# Arabic "<name> كغير منفذ" / "مراجعة <name> كغير منفذ" phrasing.
AR_REVIEW = re.compile(r"مراجعة\s+(\S+(?:\s+\d+)?)\s+كغير\s*منفذ")


def _field(text, key):
    """Return (found, content) for a labelled field or heading."""
    label = LABELS[key]
    # Labelled line: optional bullet/bold, label, optional parenthetical,
    # then ':' or '：'. Content is the rest of the line; if empty, the
    # following non-empty lines up to a blank line / heading / label.
    pat = re.compile(
        r"^[ \t]*(?:[-*+][ \t]*)?(?:\*\*)?[ \t]*" + label +
        r"(?:[ \t]*\([^)\n]*\))?[ \t]*(?:\*\*)?[ \t]*[:：][ \t]*(.*)$",
        re.I | re.M)
    m = pat.search(text)
    if m:
        content = m.group(1).strip().strip("*").strip()
        if content:
            return True, content
        return True, _following(text[m.end():])
    # Heading form: ## evidence  (content follows)
    pat = re.compile(r"^#{1,6}[ \t]*(?:\*\*)?[ \t]*" + label +
                     r"(?:[ \t]*\([^)\n]*\))?[ \t]*(?:\*\*)?[ \t]*[:：]?[ \t]*$",
                     re.I | re.M)
    m = pat.search(text)
    if m:
        return True, _following(text[m.end():])
    return False, ""


def _following(rest):
    lines = []
    for ln in rest.split("\n")[1:]:
        s = ln.strip()
        if not s:
            if lines:
                break
            continue
        if s.startswith("#"):
            break
        lines.append(s.lstrip("-*+ ").strip())
        break  # first content line decides emptiness
    return " ".join(lines).strip()


def _is_placeholder(content):
    c = content.strip().strip("*_` ").strip()
    return c.lower() in PLACEHOLDERS


def _name(content):
    """First name-like token(s): 'Muse 15', 'Leader', a bare word."""
    c = NON_IMPL.sub(" ", content)
    c = re.sub(r"\(.*?\)", " ", c)
    c = re.sub(r"[:：,;،].*$", "", c).strip(" -*_`")
    m = re.match(r"([A-Za-z][\w-]*(?:[ \t]+\d+)?|[\u0600-\u06FF][\w-]*(?:[ \t]+\d+)?)", c)
    return m.group(1).strip().lower() if m else ""


def violations_for(text):
    out = []
    fields = {}
    for key in ("evidence", "not_tested", "reviewer"):
        found, content = _field(text, key)
        fields[key] = (found, content)
        if not found:
            if key == "reviewer":
                m = AR_REVIEW.search(text)
                if m and not _is_placeholder(m.group(1)):
                    fields[key] = (True, m.group(1) + " كغير منفذ")
                    continue
            out.append({"field": key, "code": "MISSING_FIELD"})
        elif _is_placeholder(content):
            out.append({"field": key, "code": "EMPTY_FIELD"})
    found, content = fields["reviewer"]
    if found and not _is_placeholder(content):
        if not NON_IMPL.search(content):
            # Marker may sit in the label parenthetical on the same line.
            line = next((ln for ln in text.split("\n")
                         if re.search(LABELS["reviewer"], ln, re.I)), "")
            if not NON_IMPL.search(line):
                out.append({"field": "reviewer",
                            "code": "MISSING_NON_IMPLEMENTER_MARKER"})
        imp_found, imp = _field(text, "implementer")
        if imp_found and _name(imp) and _name(imp) == _name(content):
            out.append({"field": "reviewer", "code": "SELF_REVIEW"})
    return out


def check(path):
    try:
        data = open(path, "rb").read()
    except OSError:
        return {"file": path, "ok": False, "error": "UNREADABLE"}, 2
    if not data.strip():
        return {"file": path, "ok": False, "error": "EMPTY_FILE"}, 2
    if b"\x00" in data:
        return {"file": path, "ok": False, "error": "BINARY_FILE"}, 2
    try:
        text = data.decode("utf-8")
    except UnicodeDecodeError:
        return {"file": path, "ok": False, "error": "NON_UTF8"}, 2
    v = violations_for(text.replace("\r\n", "\n"))
    result = {"file": path, "ok": not v, "violations": v}
    return result, (1 if v else 0)


def main(argv):
    if not argv:
        print(json.dumps({"ok": False,
                          "error": "USAGE: delivery_fields_lint.py REPORT [REPORT...]"}))
        return 2
    worst = 0
    for path in argv:
        result, code = check(path)
        print(json.dumps(result, ensure_ascii=False))
        worst = max(worst, code)
    return worst


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
