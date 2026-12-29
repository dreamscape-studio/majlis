#!/usr/bin/env python3
"""I-506 reviewer-independence guard for delivery reports.

Stdlib only, read-only. Fails closed unless a report declares an
implementer and a reviewer and they are different people/agents:

- no (non-negated) implementer declaration: MISSING_IMPLEMENTER
- no (non-negated) reviewer declaration: MISSING_REVIEWER
- the same name declared for both roles: SAME_IMPLEMENTER_REVIEWER
- two different names declared for one role:
  CONFLICTING_IMPLEMENTER / CONFLICTING_REVIEWER

Declarations are Arabic or English (المنفذ / المراجع, implementer /
reviewer, implemented by / reviewed by, إعادة فحص / مراجعة + name).
A negated declaration (المنفذ ليس X, implementer is not X, no
reviewer, بلا مراجع) is not counted. The descriptor غير المنفذ /
non-implementer after a reviewer label describes the reviewer and
does not make that name an implementer. A bare family name (Muse)
matches a numbered one of the same family (Muse 15) for the
same-person check. Numbers are normalized before comparison:
Arabic-Indic and Eastern Arabic-Indic digits become ASCII digits
and leading zeros are stripped, so Muse 15, Muse 015, Muse ٠١٥
and Muse ۰۱۵ are the same person, while Muse 019 is Muse 19.
Placeholders (—, TBD, غير محدد) declare nobody.

Each input file is judged on its own; codes are unioned. Output is
JSON codes only; input is never echoed. Exit: 0 clean, 1 violations,
2 unreadable input (dominates, no traceback).
"""
import json
import re
import sys
from pathlib import Path

_DIGITS = {}
for _i in range(10):
    _DIGITS[chr(0x660 + _i)] = str(_i)   # Arabic-Indic
    _DIGITS[chr(0x6F0 + _i)] = str(_i)   # Eastern Arabic-Indic
_TRANSLATE = str.maketrans(_DIGITS)

_AGENT = (r"(?:Muse|Claude|ChatGPT|GPT|Gemini|Codex|Leader|DreamScape)"
          r"(?:\s*\d+)?")
_AGENT_RE = re.compile(_AGENT, re.I)

# Role labels. The Arabic article is optional; a following possessive
# or adjective ending is not part of the label.
_IMPLEMENTER_LABEL = re.compile(
    r"(?:ال)?منفّ?ذ(?:ة)?(?![\w])"
    r"|(?<![A-Za-z])implementer(?![A-Za-z])"
    r"|implemented\s+by(?![A-Za-z])"
    r"|نفّ?ذ(?:ها|ه|تها)(?![\w])",
    re.I)
_REVIEWER_LABEL = re.compile(
    r"(?:ال)?مراجع(?:ة)?(?![\w])"
    r"|(?<![A-Za-z])reviewer(?![A-Za-z])"
    r"|reviewed\s+by(?![A-Za-z])"
    r"|(?:إعادة|اعادة)\s+فحص(?![\w])"
    r"|مراجعة(?![\w])"
    r"|(?<![A-Za-z])recheck(?:ed)?\s+by(?![A-Za-z])",
    re.I)

# Descriptor after a role label that names the *other* role being
# excluded; it is not a declaration of that other role.
_DESCRIPTOR = re.compile(
    r"^\s*\(?\s*(?:غير\s+(?:ال)?(?:منفّ?ذ|مراجع)(?:ة)?"
    r"|non[-\s]?(?:implementer|reviewer))\s*\)?",
    re.I)

_NEG_BEFORE = re.compile(
    r"(?:ليس|ليست|ليسا|لا|لم|لن|بلا|دون|غير|not|no|never|non[-\s]?)\s*$",
    re.I)
_NEG_AFTER = re.compile(
    r"^\s*(?::|=)?\s*(?:ليس|ليست|ليسا|لا|≠|is\s+not|not|never)(?![\w])",
    re.I)
# Separator that licenses a generic (non-agent) name after a label.
_SEPARATOR = re.compile(
    r"^\s*(?::|=|هو|هي|is|by|بواسطة|من\s+قبل)\s+", re.I)
_PLACEHOLDER = re.compile(
    r"^(?:—|–|-|؟|\?|tbd|unknown|n/?a|غير\s+محدد|غير\s+معروف|"
    r"لا\s+أحد|none|null)(?![\w])",
    re.I)
_GENERIC_STOP = {
    "غير", "ليس", "ليست", "لا", "لم", "بلا", "نفسه", "ذاته", "نفسها",
    "المطلوب", "التالي", "التالية", "يفشل", "تفشل", "يجب", "the", "a",
    "an", "not", "no", "same", "fails", "must", "is",
}
_WORD = re.compile(r"[^\s،,؛;:.!?؟()\[\]{}<>\"'«»|/\\]+")
# How far after a label a declared name may sit.
_WINDOW = 60


def _normalize(name):
    name = name.translate(_TRANSLATE).strip().strip("@").lower()
    name = re.sub(r"\s+", " ", name)
    name = re.sub(r"([a-z])(\d)", r"\1 \2", name)
    # Leading zeros do not make a different person: 015, ٠١٥ and
    # ۰۱۵ (already translated above) all normalize to 15, and a
    # bare 000 to 0. A different number keeps its value (019 -> 19).
    name = re.sub(r"\b0+(\d+)\b", r"\1", name)
    return name


def _same(a, b):
    if a == b:
        return True
    # A bare family name matches a numbered member of that family.
    for bare, full in ((a, b), (b, a)):
        if re.fullmatch(r"[a-z]+", bare) and \
                re.fullmatch(re.escape(bare) + r" \d+", full):
            return True
    return False


def _declared_name(text, end):
    """Name declared right after a label ending at ``end``, or None."""
    window = text[end:end + _WINDOW]
    # Drop a parenthetical/other-role descriptor, then re-check.
    descriptor = _DESCRIPTOR.match(window)
    if descriptor:
        window = window[descriptor.end():]
    if _NEG_AFTER.match(window):
        return None
    stripped = window.lstrip()
    if _PLACEHOLDER.match(stripped.lstrip(":= ").lstrip()):
        return None
    # Agent name: directly, or after a short separator/@.
    agent = re.match(
        r"\s*(?::|=|هو|هي|is|by|بواسطة)?\s*@?\s*(" + _AGENT + r")(?![\w])",
        window, re.I)
    if agent:
        return _normalize(agent.group(1))
    # Generic name only behind an explicit separator, so a label used
    # as a sentence subject ("المنفذ يفشل") declares nobody.
    separator = _SEPARATOR.match(window)
    if not separator or "\n" in window[:separator.end()]:
        # A generic name sits on the label's own line; a colon at a
        # line end introducing a rule sentence declares nobody.
        return None
    rest = window[separator.end():].lstrip("@")
    if _PLACEHOLDER.match(rest):
        return None
    words = []
    for match in _WORD.finditer(rest):
        word = match.group(0)
        if word.lower() in _GENERIC_STOP or len(words) == 3:
            break
        if "`" in word or "_" in word:
            break  # a code token after the colon is not a name
        if words and not (word[0].isupper() or
                          re.search(r"[؀-ۿ]", word)):
            break
        words.append(word)
        if match.end() < len(rest) and rest[match.end()] in "،,؛;.":
            break
    if not words:
        return None
    return _normalize(" ".join(words))


def _declared(text, label_re):
    names = []
    for match in label_re.finditer(text):
        before = text[max(0, match.start() - 24):match.start()]
        if _NEG_BEFORE.search(before):
            continue
        name = _declared_name(text, match.end())
        if name and name not in names:
            names.append(name)
    return names


def check_text(text):
    text = text.translate(_TRANSLATE)
    implementers = _declared(text, _IMPLEMENTER_LABEL)
    reviewers = _declared(text, _REVIEWER_LABEL)
    codes = set()
    if not implementers:
        codes.add("MISSING_IMPLEMENTER")
    if not reviewers:
        codes.add("MISSING_REVIEWER")
    if len(implementers) > 1 and not all(
            _same(implementers[0], other) for other in implementers[1:]):
        codes.add("CONFLICTING_IMPLEMENTER")
    if len(reviewers) > 1 and not all(
            _same(reviewers[0], other) for other in reviewers[1:]):
        codes.add("CONFLICTING_REVIEWER")
    if any(_same(impl, rev)
           for impl in implementers for rev in reviewers):
        codes.add("SAME_IMPLEMENTER_REVIEWER")
    return sorted(codes)


def check_file(path):
    try:
        text = Path(path).read_bytes().decode("utf-8")
        if not text.strip():
            return 2, ["UNREADABLE_INPUT"]
    except (OSError, UnicodeDecodeError):
        return 2, ["UNREADABLE_INPUT"]
    codes = check_text(text)
    return (1 if codes else 0), codes


def main(argv):
    if len(argv) < 2:
        print(json.dumps({"codes": ["UNREADABLE_INPUT"], "ok": False},
                         sort_keys=True))
        return 2
    worst, all_codes = 0, set()
    for path in argv[1:]:
        code, codes = check_file(path)
        worst = max(worst, code)
        all_codes.update(codes)
    print(json.dumps({"codes": sorted(all_codes), "ok": worst == 0},
                     sort_keys=True))
    return worst


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
