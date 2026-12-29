#!/usr/bin/env python3
"""Fail-closed guard for DreamScape Studio task cards (I-179).

Checks that a task card (Markdown / plain text) carries the five mandatory
fields, with real, non-conflicting values:

  1. task_id      رقم المهمة          -- exactly ``I-<digits>``
  2. owner        المالك              -- the implementer
  3. reviewer     المراجع غير المنفذ  -- must differ from the owner
  4. write_scope  نطاق الكتابة
  5. verification التحقق

Accepted shapes (Arabic and English labels):

  - ``- المالك: Muse 16`` / ``Owner: Muse 16`` (list item or plain line,
    label optionally bold, ``:`` or ``：`` separator)
  - Markdown table row: ``| المالك | Muse 16 |``
  - A heading carrying the task id: ``# I-179 — عنوان المهمة``
    (heading only supplies the task id; a task-id *field* value must be
    exactly ``I-<digits>`` with nothing else)

Fail-closed rules: a missing field, an empty value, a placeholder value
(TODO / TBD / TBA / pending / — / - / ? / غير محدد / لم يُحدد /
bracketed placeholder / punctuation-only / a lone generic word such as
``owner`` or ``tools``, in any bracket/punctuation/zero-width disguise:
letters split by punctuation or spaces (``T.B.D.``, ``T-B-D``,
``T_B_D``, ``T/B/D``, ``T O D O``, ``p e n d i n g``), zero-width
characters used as separators (``غير``+ZWSP/ZWNJ/WJ/SHY+``محدد``,
``لم``+ZWSP+``يحدد``, ``قيد``+ZWSP+``التحديد``,
``to``+ZWSP+``be``+ZWSP+``assigned``), and fullwidth forms
(``ＴＯＤＯ``, ``ＴＢＤ``, ``ｔｏｄｏ``, ``ｐｅｎｄｉｎｇ``,
``(ＴＢＤ)``) -- placeholder comparison applies Unicode NFKC, treats
zero-width/format characters as separators, and also compares a
compact key with all spaces/punctuation removed),
conflicting values for the same field, a malformed task id (ASCII digits
only: ``I-<0-9...>``), two different task ids in one card, or
reviewer == owner (compared after stripping ANSI/control/format
characters, applying Unicode NFKC, folding non-ASCII decimal digits
to ASCII, and normalizing name/number separators, so ``Muse-16``,
``Muse_16``, ``Muse.16``, ``Muse16``, ``Muse １６``, ``Ｍｕｓｅ 16``,
``ＭＵＳＥ１６`` and ``Muse ١٦`` all equal ``Muse 16``, while
``Muse 1`` and ``Muse 160`` stay distinct) are all
issues.  Nothing is assumed, defaulted, or "first value wins".

Hidden text does not supply fields: lines inside fenced code blocks
(``` / ~~~, with the opening fence length tracked, so a four-backtick
fence may quote a three-backtick fence), inside HTML comments
(``<!-- ... -->``, possibly multi-line), and indented code lines
(4+ spaces or a tab) are all ignored, so quoted examples inside a card
are not mistaken for its fields.  A two-space nested list item is still
a field line.

Output never prints card values -- only file paths, field names and issue
codes -- so card text is not leaked into logs.  Paths are printed with
control characters (ESC, CR, LF, ...) escaped, so a crafted file name
cannot inject ANSI sequences or forged output lines.

Exit codes:
  0  every checked card is clean
  1  at least one card has issues
  2  usage / input error (no paths, missing path, empty file,
     non-UTF-8 file, non-regular file such as a FIFO,
     directory with no .md/.txt files, zero files)

Usage:
  python3 task_card_guard.py CARD.md [CARD2.txt ...]
  python3 task_card_guard.py DIRECTORY      # recursive, .md/.txt only

Standard library only.  No network, no writes.
"""

from __future__ import annotations

import argparse
import os
import re
import stat
import sys
import unicodedata
from dataclasses import dataclass

__version__ = "1.2.0"

FIELDS = ("task_id", "owner", "reviewer", "write_scope", "verification")

# Label aliases per field.  Matching is case-insensitive for Latin text and
# ignores surrounding markdown emphasis.  Longer labels are tried first so
# e.g. "المراجع غير المنفذ" is never misread via the owner alias "المنفذ".
LABELS: dict[str, tuple[str, ...]] = {
    "task_id": (
        "رقم المهمة",
        "معرّف المهمة",
        "معرف المهمة",
        "المهمة",
        "task id",
        "task number",
        "task no",
        "task",
    ),
    "owner": (
        "المالك",
        "المنفّذ",
        "المنفذ",
        "owner",
        "implementer",
        "assignee",
    ),
    "reviewer": (
        "المراجع غير المنفّذ",
        "المراجع غير المنفذ",
        "مراجع غير منفّذ",
        "مراجع غير منفذ",
        "المراجع",
        "non-implementer reviewer",
        "independent reviewer",
        "reviewer",
    ),
    "write_scope": (
        "نطاق الكتابة",
        "ملفات الكتابة",
        "النطاق",
        "write scope",
        "writing scope",
        "scope",
    ),
    "verification": (
        "طريقة التحقق",
        "خطوات التحقق",
        "التحقق",
        "verification",
        "verify",
    ),
}

# Flat (label, field) list, longest label first.
_LABEL_INDEX: list[tuple[str, str]] = sorted(
    ((label, field) for field, labels in LABELS.items() for label in labels),
    key=lambda item: len(item[0]),
    reverse=True,
)

# Placeholder phrases, compared after _placeholder_key() normalization:
# invisible/format characters and Arabic diacritics removed, case folded,
# every punctuation/bracket run turned into a space.  So "(TBD)", "TODO!",
# "N.A.", "T<ZWSP>ODO" and "لم يُحدد" all reduce to a phrase below, and a
# punctuation-only value ("---", "?!", "… …") reduces to "".
# A lone generic word ("owner", "tools", "المالك", ...) is a placeholder:
# it names the field instead of filling it.  A parenthesized value with
# real descriptive content ("(Muse 16, lead)",
# "(tools/qa/i179_task_card_guard/ فقط)") reduces to that content and is
# accepted; only template brackets ([...], {...}, <...>) are placeholders
# whatever they contain, as before.
_PLACEHOLDER_PHRASES = (
    "",
    "x",
    "xx",
    "xxx",
    "todo",
    "to do",
    "tbd",
    "tba",
    "n/a",
    "na",
    "none",
    "null",
    "unknown",
    "pending",
    "to be assigned",
    "to be determined",
    "to be decided",
    "not assigned",
    "unassigned",
    "not yet assigned",
    "not yet determined",
    "placeholder",
    # Lone generic words: the field's name, not a value.
    "owner",
    "reviewer",
    "implementer",
    "assignee",
    "name",
    "task",
    "scope",
    "tools",
    "verification",
    "المالك",
    "المراجع",
    "المنفذ",
    "الاسم",
    "المهمة",
    "النطاق",
    "الأدوات",
    "التحقق",
    # Arabic "not specified / to be specified" family (diacritics are
    # stripped before comparison, so يُحدد and يحدد coincide).
    "غير محدد",
    "غير محددة",
    "غير محدد بعد",
    "غير معروف",
    "غير معين",
    "غير مخصص",
    "لم يحدد",
    "لم يعين",
    "لم يخصص",
    "قيد التحديد",
    "قيد التعيين",
    "قيد التخصيص",
    "سيحدد لاحقا",
    "سيعين لاحقا",
    "يحدد لاحقا",
    "يعين لاحقا",
    "بانتظار التحديد",
    "بانتظار التعيين",
    "لا يوجد",
    "لاحقا",
)

# Prefix rules: a value *starting* with one of these is a placeholder
# even with a note after it ("TODO assign later", "غير محدد بعد، ...").
_PLACEHOLDER_PREFIXES = (
    "todo",
    "to do",
    "tbd",
    "tba",
    "to be assigned",
    "to be determined",
    "to be decided",
    "not assigned",
    "unassigned",
    "unknown",
    "pending",
    "not yet assigned",
    "not yet determined",
    "غير محدد",
    "غير معروف",
    "غير معين",
    "غير مخصص",
    "لم يحدد",
    "لم يعين",
    "لم يخصص",
    "قيد التحديد",
    "قيد التعيين",
    "قيد التخصيص",
    "سيحدد",
    "سيعين",
    "يحدد لاحقا",
    "يعين لاحقا",
    "بانتظار التحديد",
    "بانتظار التعيين",
)

# Zero-width / format / bidi-control characters: invisible in rendering,
# so they must not disguise a placeholder or a name.
_INVISIBLE_RE = re.compile(
    "[\u00ad\u061c\u180e\u200b-\u200f\u202a-\u202e\u2060-\u2064"
    "\u2066-\u2069\ufeff]"
)
# Arabic vowel marks / shadda / tatweel, stripped for placeholder matching.
_ARABIC_MARKS_RE = re.compile("[\u0640\u064b-\u0652\u0670]")
_CONTROL_RE = re.compile("[\x00-\x1f\x7f-\x9f]")
_ANSI_ESCAPE_RE = re.compile(
    r"\x1b(?:\[[0-?]*[ -/]*[@-~]|\][^\x07\x1b]*(?:\x07|\x1b\\)|[@-Z\\-_])"
)

# ASCII digits only: I-١٧٩ (Arabic-Indic) and I-１７９ (fullwidth) are
# malformed task ids, never valid ones and never silently distinct.
_TASK_ID_RE = re.compile(r"^I-[0-9]+$")
_TASK_ID_TOKEN_RE = re.compile(r"\bI-[0-9]+\b")
# Malformed task-id-looking tokens: I179, I-ABC, I–179 (en dash), I_179,
# I-١٧٩ (non-ASCII digits).
_MALFORMED_TASK_TOKEN_RE = re.compile(
    r"\bI(?:[0-9]+|[-_–—][^\s0-9]\S*|[-_–—][0-9]*[A-Za-z]\S*)\b"
)
_FENCE_OPEN_RE = re.compile(r"^ {0,3}(`{3,}|~{3,})(.*)$")
_INDENTED_CODE_RE = re.compile(r"^(?:\t| {4,})")
_HEADING_RE = re.compile(r"^\s{0,3}#{1,6}\s+(.*\S)\s*$")
_TABLE_SEPARATOR_RE = re.compile(r"^:?-{3,}:?$")


@dataclass(frozen=True)
class Issue:
    field: str
    code: str

    def __str__(self) -> str:  # field + code only, never the card value
        return f"{self.field}: {self.code}"


def _strip_emphasis(text: str) -> str:
    """Strip surrounding markdown emphasis / code ticks / quotes."""
    text = text.strip()
    changed = True
    while changed and len(text) >= 2:
        changed = False
        for marker in ("**", "__", "*", "_", "`"):
            if (
                text.startswith(marker)
                and text.endswith(marker)
                and len(text) > 2 * len(marker)
            ):
                text = text[len(marker) : -len(marker)].strip()
                changed = True
    return text.strip(" \t\"'«»")


def _normalize_value(text: str) -> str:
    """Normalize a value for comparison: emphasis off, spaces collapsed."""
    cleaned = _strip_emphasis(text).strip("*_` \t")
    return " ".join(cleaned.split())


def _normalize_label(text: str) -> str:
    # Handles both "**المالك**" and "**المالك:" (colon inside the bold).
    cleaned = _strip_emphasis(text).strip("*_` \t")
    return " ".join(cleaned.split()).casefold().rstrip(":：").strip("*_` \t")


def _nfkc(text: str) -> str:
    """Unicode NFKC: fullwidth letters/digits (ＴＯＤＯ, １６) and other
    compatibility forms fold to their plain equivalents.  Applied only
    to placeholder and identity comparison, never to task ids, where
    non-ASCII digits stay malformed."""
    return unicodedata.normalize("NFKC", text)


def _fold_digits(text: str) -> str:
    """Fold non-ASCII decimal digits to ASCII (١٦ -> 16).  NFKC alone
    does not fold Arabic-Indic digits, so identity comparison needs
    this explicit step; only Unicode decimal digits (category Nd) are
    folded, via their decimal value."""
    return "".join(
        str(decimal) if (decimal := unicodedata.decimal(char, None)) is not None
        else char
        for char in text
    )


def _placeholder_key(value: str) -> str:
    """Reduce a value for placeholder comparison.

    NFKC folds fullwidth forms (ＴＯＤＯ -> todo), emphasis, Arabic
    diacritics and case are removed, invisible/format characters
    become a separator (غير+ZWSP+محدد -> "غير محدد", not the joined
    "غيرمحدد"), and every punctuation/bracket run becomes one space, so
    "(owner)", "{owner}", "TODO!", "N.A.", "…" and "لم يُحدد" reduce to
    "owner", "owner", "todo", "n a", "" and "لم يحدد".  Letters split
    by punctuation/spaces ("T.B.D.", "p e n d i n g") reduce to
    single-letter tokens here and are caught by the compact key in
    _is_placeholder().
    """
    cleaned = _nfkc(_normalize_value(value))
    cleaned = _ANSI_ESCAPE_RE.sub("", cleaned)
    cleaned = _INVISIBLE_RE.sub(" ", cleaned)
    cleaned = _CONTROL_RE.sub("", cleaned)
    cleaned = _ARABIC_MARKS_RE.sub("", cleaned)
    cleaned = cleaned.casefold()
    cleaned = re.sub(r"[^\w]+|_+", " ", cleaned, flags=re.UNICODE)
    return " ".join(cleaned.split())


_PLACEHOLDERS = {_placeholder_key(phrase) for phrase in _PLACEHOLDER_PHRASES}
_PLACEHOLDER_PREFIX_KEYS = tuple(
    _placeholder_key(prefix) for prefix in _PLACEHOLDER_PREFIXES
)
# Compact keys: spaces (hence all punctuation, already turned into
# spaces) removed, so split-letter disguises ("t b d", "t o d o",
# "p e n d i n g", "غير محدد" with a zero-width separator) and joined
# forms ("tobeassigned", "غيرمحدد") compare equal to the plain phrase.
_PLACEHOLDERS_COMPACT = {key.replace(" ", "") for key in _PLACEHOLDERS}
_PLACEHOLDER_PREFIX_COMPACT = {
    key.replace(" ", "") for key in _PLACEHOLDER_PREFIX_KEYS
}


def _is_placeholder(value: str) -> bool:
    normalized = _normalize_value(value)
    # Template brackets are placeholders whatever they contain:
    # [اسم المالك], {owner}, <owner>.  Parentheses are not template
    # syntax: "(Muse 16, lead)" carries real content and is judged by
    # that content below, while "(owner)" / "(tools)" reduce to a lone
    # generic word and fail there.
    if re.fullmatch(r"\[.*\]|\{.*\}|<.*>", normalized, flags=re.DOTALL):
        return True
    key = _placeholder_key(value)
    if key in _PLACEHOLDERS:
        return True
    if key.replace(" ", "") in _PLACEHOLDERS_COMPACT:
        return True
    # Leading placeholder marker with a note, e.g. "TODO: يُسند لاحقًا",
    # "غير محدد بعد، يُسند غدًا", "T.B.D. later", "p e n d i n g
    # assignment".  Tokens are accumulated compactly and a match must
    # land exactly on a token boundary, so a real word that merely
    # starts with a marker ("todos", "unknowns") is not flagged.
    compact_prefix = ""
    for token in key.split():
        compact_prefix += token
        if compact_prefix in _PLACEHOLDER_PREFIX_COMPACT:
            return True
    return False


def _identity_tokens(value: str) -> list[str]:
    """Tokenize a person name for owner/reviewer comparison.

    ANSI escapes, control and invisible/format characters are removed,
    case is folded, separators between name and number (- _ . / ...)
    become spaces, and a letter/digit boundary is inserted, so
    "Muse 16", "Muse-16", "Muse_16", "Muse.16", "Muse16",
    "Muse<ZWSP>16" and "<ESC>[31mMuse 16" all tokenize to
    ["muse", "16"].  NFKC folds fullwidth forms ("Muse １６",
    "Ｍｕｓｅ 16", "ＭＵＳＥ１６") and non-ASCII decimal digits are
    folded to ASCII ("Muse ١٦" -> ["muse", "16"]) -- while "Muse 160"
    stays ["muse", "160"] and "Muse 1" stays ["muse", "1"], distinct
    from "Muse 16".
    """
    cleaned = _fold_digits(_nfkc(_normalize_value(value)))
    cleaned = _ANSI_ESCAPE_RE.sub("", cleaned)
    cleaned = _INVISIBLE_RE.sub("", cleaned)
    cleaned = _CONTROL_RE.sub(" ", cleaned)
    cleaned = cleaned.casefold()
    cleaned = re.sub(r"(?<=[^\W0-9_])(?=[0-9])", " ", cleaned)
    cleaned = re.sub(r"(?<=[0-9])(?=[^\W0-9_])", " ", cleaned)
    cleaned = re.sub(r"[^\w]+|_+", " ", cleaned, flags=re.UNICODE)
    return cleaned.split()


def _safe_path(path: str) -> str:
    """Escape a path for printing: control characters (ESC, CR, LF,
    tab, ...) and invisible/format characters become visible escapes,
    so a crafted file name cannot inject ANSI sequences or forge an
    output line.  Ordinary paths print unchanged."""
    out: list[str] = []
    for char in path:
        code = ord(char)
        if char == "\\":
            out.append("\\\\")
        elif char == "\n":
            out.append("\\n")
        elif char == "\r":
            out.append("\\r")
        elif char == "\t":
            out.append("\\t")
        elif code < 0x20 or 0x7F <= code <= 0x9F:
            out.append(f"\\x{code:02x}")
        elif _INVISIBLE_RE.match(char):
            out.append(f"\\u{code:04x}")
        else:
            out.append(char)
    return "".join(out)


def _match_label(label_text: str) -> str | None:
    normalized = _normalize_label(label_text)
    for label, field in _LABEL_INDEX:
        if normalized == label.casefold():
            return field
    return None


def _parse_line(line: str) -> tuple[str, str] | None:
    """Return (field, raw_value) if the line is a field line / table row."""
    stripped = line.strip()
    if not stripped:
        return None

    # Markdown table row: | label | value | (extra cells are joined so a
    # value containing '|' is not silently truncated).
    if stripped.startswith("|"):
        cells = [cell.strip() for cell in stripped.strip("|").split("|")]
        if len(cells) >= 2 and not all(
            _TABLE_SEPARATOR_RE.match(cell) for cell in cells if cell
        ):
            field = _match_label(cells[0])
            if field is not None:
                return field, " | ".join(cells[1:]).strip()
        return None

    # List item / plain line: [-*+•] [1.] label [:：] value
    body = re.sub(r"^[-*+•]\s+", "", stripped)
    body = re.sub(r"^\d+[.)]\s+", "", body)
    # Split on the first colon that follows a plausible label.  Try every
    # colon position so labels are matched exactly, never by prefix.
    for match in re.finditer(r"[:：]", body):
        field = _match_label(body[: match.start()])
        if field is not None:
            return field, body[match.end() :].strip()
    return None


def check_text(text: str) -> list[Issue]:
    """Check one card's text.  Returns issues in field order (may repeat a
    field with different codes).  An empty list means the card is clean."""
    if text.startswith("\ufeff"):  # BOM
        text = text[1:]

    values: dict[str, list[str]] = {field: [] for field in FIELDS}
    heading_task_ids: list[str] = []
    malformed_heading_id = False

    # Hidden text never supplies fields: fenced code (opening fence
    # character and length tracked, so a ```` fence can quote a ```
    # fence and only a fence at least as long closes it), HTML comments
    # (possibly multi-line; an unterminated comment hides the rest),
    # and indented code lines (4+ spaces or a tab).  A two-space nested
    # list item is not indented code and stays a field line.
    fence_char = ""
    fence_len = 0
    in_comment = False
    for raw_line in text.splitlines():  # splitlines handles CRLF / CR / LF
        line = raw_line
        if fence_char:
            closing = re.match(
                r"^ {0,3}(" + re.escape(fence_char) + r"{" + str(fence_len)
                + r",})[ \t]*$",
                line,
            )
            if closing:
                fence_char = ""
                fence_len = 0
            continue  # quoted examples in code fences are not card fields
        if in_comment or "<!--" in line:
            visible: list[str] = []
            rest = line
            while rest:
                if in_comment:
                    end = rest.find("-->")
                    if end == -1:
                        rest = ""
                    else:
                        in_comment = False
                        rest = rest[end + 3 :]
                else:
                    start = rest.find("<!--")
                    if start == -1:
                        visible.append(rest)
                        rest = ""
                    else:
                        visible.append(rest[:start])
                        in_comment = True
                        rest = rest[start + 4 :]
            line = "".join(visible)
            if not line.strip():
                continue
        if _INDENTED_CODE_RE.match(line):
            continue  # indented code block, not card fields
        fence = _FENCE_OPEN_RE.match(line)
        if fence and not (fence.group(1).startswith("`") and "`" in fence.group(2)):
            fence_char = fence.group(1)[0]
            fence_len = len(fence.group(1))
            continue
        heading = _HEADING_RE.match(line)
        if heading:
            title = heading.group(1)
            heading_task_ids.extend(_TASK_ID_TOKEN_RE.findall(title))
            # A malformed I-token in a heading (I179, I-ABC) is an issue
            # even if a well-formed id also appears somewhere.
            for token in re.findall(r"\bI\S*", title):
                token = token.strip(".,;:()[]{}«»\"'")
                if token and not _TASK_ID_RE.match(token) and (
                    _MALFORMED_TASK_TOKEN_RE.match(token)
                ):
                    malformed_heading_id = True
            continue
        parsed = _parse_line(line)
        if parsed is not None:
            field, raw_value = parsed
            values[field].append(raw_value)

    if heading_task_ids:
        values["task_id"].extend(heading_task_ids)

    issues: list[Issue] = []

    for field in FIELDS:
        raw_values = values[field]
        if not raw_values:
            issues.append(Issue(field, "missing_field"))
            continue

        normalized_values = [_normalize_value(v) for v in raw_values]

        if any(v == "" for v in normalized_values):
            issues.append(Issue(field, "empty_value"))
        if any(v != "" and _is_placeholder(v) for v in normalized_values):
            issues.append(Issue(field, "placeholder_value"))

        # Conflicting values: distinct non-empty, non-placeholder values.
        # For task_id, compare the extracted ids (a malformed value is
        # reported below, not as a conflict).
        if field == "task_id":
            distinct_ids = {
                v for v in normalized_values if _TASK_ID_RE.match(v)
            }
            if len(distinct_ids) > 1:
                issues.append(Issue(field, "multiple_task_ids"))
        else:
            if field in ("owner", "reviewer"):
                # Same person in a compatibility/digit-script variant
                # ("Muse 16" vs "Muse １６" / "Muse ١٦") is one value,
                # not a conflict.  Other fields (paths, prose) keep
                # exact comparison: digit-script variants there can
                # be genuinely different values.
                distinct = {
                    _fold_digits(
                        _nfkc(_INVISIBLE_RE.sub("", v))
                    ).casefold()
                    for v in normalized_values
                    if v != "" and not _is_placeholder(v)
                }
            else:
                distinct = {
                    v.casefold()
                    for v in normalized_values
                    if v != "" and not _is_placeholder(v)
                }
            if len(distinct) > 1:
                issues.append(Issue(field, "conflicting_values"))

    # Task-id format, per occurrence (heading occurrences are already
    # well-formed tokens by construction).
    task_values = [_normalize_value(v) for v in values["task_id"]]
    for value in task_values:
        if value == "" or _is_placeholder(value):
            continue  # already reported as empty / placeholder
        if _TASK_ID_RE.match(value):
            continue
        tokens = _TASK_ID_TOKEN_RE.findall(value)
        if len(set(tokens)) > 1:
            if Issue("task_id", "multiple_task_ids") not in issues:
                issues.append(Issue("task_id", "multiple_task_ids"))
        else:
            # Covers "179", "I179", "I-ABC", and "I-179 plus extra text":
            # a task-id field value must be exactly I-<digits>.
            issues.append(Issue("task_id", "invalid_task_id"))
            break
    if malformed_heading_id and Issue("task_id", "invalid_task_id") not in issues:
        issues.append(Issue("task_id", "invalid_task_id"))

    # Non-implementer review: reviewer must not be the owner.  Compared
    # as identity tokens (ANSI/control/format characters removed,
    # name/number separators normalized: "Muse-16" == "Muse 16"), and
    # a token-sequence containment (owner "Muse 16", reviewer
    # "Muse 16 (غير منفذ)"; owner "Bo", reviewer "Bo (lead)") also
    # fails.  Token comparison keeps "Muse 1" and "Muse 160" distinct
    # from "Muse 16".
    owners = [
        _identity_tokens(v)
        for v in values["owner"]
        if _normalize_value(v) and not _is_placeholder(v)
    ]
    reviewers = [
        _identity_tokens(v)
        for v in values["reviewer"]
        if _normalize_value(v) and not _is_placeholder(v)
    ]
    owners = [tokens for tokens in owners if tokens]
    reviewers = [tokens for tokens in reviewers if tokens]
    if any(
        owner == reviewer
        or _token_contains(reviewer, owner)
        or _token_contains(owner, reviewer)
        for owner in owners
        for reviewer in reviewers
    ):
        issues.append(Issue("reviewer", "reviewer_equals_owner"))

    # Stable order: by field order, then code; duplicates removed.
    order = {field: index for index, field in enumerate(FIELDS)}
    unique = sorted(set(issues), key=lambda i: (order[i.field], i.code))
    return unique


def _token_contains(haystack: list[str], needle: list[str]) -> bool:
    """True if needle is a contiguous token subsequence of haystack.
    Short names count too ("Bo" inside "Bo (lead)"), but whole tokens
    only, so "Muse 1" is not inside "Muse 16"."""
    if not needle or len(needle) >= len(haystack):
        return False
    return any(
        haystack[start : start + len(needle)] == needle
        for start in range(len(haystack) - len(needle) + 1)
    )


def collect_files(paths: list[str]) -> tuple[list[str], list[str]]:
    """Expand file/directory arguments.

    Returns (files, input_errors).  Directories are walked recursively and
    only ``.md`` / ``.txt`` files (case-insensitive) are collected; an
    explicitly named file is checked whatever its extension.  Duplicate
    files (same resolved path) are checked once.
    """
    files: list[str] = []
    errors: list[str] = []
    seen: set[str] = set()

    def add(path: str) -> None:
        resolved = os.path.realpath(path)
        if resolved not in seen:
            seen.add(resolved)
            files.append(path)

    for path in paths:
        if os.path.isdir(path):
            found: list[str] = []
            saw_candidate = False
            for root, dirs, names in os.walk(path):
                dirs.sort()
                for name in sorted(names):
                    if not name.lower().endswith((".md", ".txt")):
                        continue
                    saw_candidate = True
                    candidate = os.path.join(root, name)
                    # Refuse non-regular files (FIFO, device, socket)
                    # before any open: opening a FIFO would block.
                    if _is_regular_file(candidate):
                        found.append(candidate)
                    else:
                        errors.append(
                            f"{_safe_path(candidate)}: not a regular file"
                        )
            if not saw_candidate:
                errors.append(
                    f"{_safe_path(path)}: no .md/.txt files in directory"
                )
            for found_path in found:
                add(found_path)
        else:
            try:
                mode = os.stat(path).st_mode
            except OSError:
                errors.append(f"{_safe_path(path)}: not found")
            else:
                if stat.S_ISREG(mode):
                    add(path)
                else:
                    # FIFO / device / socket: refused before opening,
                    # never blocked on.
                    errors.append(f"{_safe_path(path)}: not a regular file")
    return files, errors


def _is_regular_file(path: str) -> bool:
    try:
        return stat.S_ISREG(os.stat(path).st_mode)
    except OSError:
        return False


def check_file(path: str) -> tuple[list[Issue] | None, str | None]:
    """Return (issues, None) or (None, input_error_message)."""
    # O_NONBLOCK + fstat: a FIFO (or device/socket) is refused as an
    # input error instead of blocking forever on open/read, even if it
    # was swapped in after collect_files() checked it.
    try:
        fd = os.open(path, os.O_RDONLY | getattr(os, "O_NONBLOCK", 0))
    except OSError as exc:
        return None, f"{_safe_path(path)}: cannot read ({exc.strerror or type(exc).__name__})"
    try:
        if not stat.S_ISREG(os.fstat(fd).st_mode):
            return None, f"{_safe_path(path)}: not a regular file"
        with os.fdopen(fd, "rb") as handle:
            fd = -1  # owned by handle now
            raw = handle.read()
    except OSError as exc:
        return None, f"{_safe_path(path)}: cannot read ({exc.strerror or type(exc).__name__})"
    finally:
        if fd >= 0:
            os.close(fd)
    try:
        text = raw.decode("utf-8-sig")  # BOM tolerated, other bytes are not
    except UnicodeDecodeError:
        return None, f"{_safe_path(path)}: not valid UTF-8"
    if text.strip() == "":
        return None, f"{_safe_path(path)}: empty file"
    return check_text(text), None


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="task_card_guard.py",
        description=(
            "Fail-closed check that task cards carry task id, owner, "
            "non-implementer reviewer, write scope and verification."
        ),
    )
    parser.add_argument(
        "paths",
        nargs="+",
        metavar="PATH",
        help="task-card file(s), or directory/directories scanned "
        "recursively for .md/.txt files",
    )
    parser.add_argument(
        "--version", action="version", version=f"%(prog)s {__version__}"
    )
    args = parser.parse_args(argv)  # argparse exits 2 on usage errors

    files, errors = collect_files(args.paths)
    if not files and not errors:
        errors.append("no files to check")

    clean = 0
    with_issues = 0
    for path in files:
        issues, error = check_file(path)
        if error is not None:
            errors.append(error)
            continue
        assert issues is not None
        if issues:
            with_issues += 1
            print(f"ISSUES {_safe_path(path)} ({len(issues)})")
            for issue in issues:
                print(f"  - {issue}")
        else:
            clean += 1
            print(f"OK {_safe_path(path)}")

    for error in errors:
        print(f"ERROR {error}", file=sys.stderr)

    checked = clean + with_issues
    print(
        f"checked={checked} clean={clean} with_issues={with_issues} "
        f"input_errors={len(errors)}"
    )

    if errors:
        return 2
    if with_issues:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
