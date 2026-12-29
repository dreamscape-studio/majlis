#!/usr/bin/env python3
"""I-463 — Majlis profile display-name guard, fail-closed.

Input JSON: {"profiles": [{"id": "...", "display_name": "..."}]}
Validates display-name shape only; never edits a profile and never
echoes the name. Output is JSON with codes only.
Exit 0 = clean, 1 = violations, 2 = unreadable/invalid input.

Red-team cases covered: placeholder/padded ids, numeric secrets,
bidi/invisible spoofing, links/HTML, reserved impersonation names,
leading combining marks, and symbol-only names.
"""
import json
import re
import sys
import unicodedata

MAX_NAME_LENGTH = 50  # Unicode code points after NFC normalization

BIDI_CONTROLS = set(
    "\u061c\u202a\u202b\u202c\u202d\u202e\u2066\u2067\u2068\u2069\u200e\u200f")
# Invisible (R1): every Unicode format char (category Cf) is rejected,
# which covers U+200B, U+2060, U+206A-U+206F, U+FEFF, U+00AD, the
# interlinear annotation anchors U+FFF9-U+FFFB and the tag chars
# U+E0001/U+E0020-U+E007F, instead of a short hand list. Two justified
# exceptions: U+200C ZWNJ and U+200D ZWJ, which real Arabic-script
# orthography and emoji sequences need. Bidi controls (also Cf) get
# their own code above, not this one. Non-Cf invisibles are listed
# explicitly: combining grapheme joiner U+034F, Mongolian vowel
# separator U+180E, filler letters U+115F/U+1160/U+17B4/U+17B5/
# U+2800/U+3164/U+FFA0, and variation selectors other than U+FE0F
# (emoji presentation, which legitimate names use).
_INVISIBLE_EXCEPTIONS = set("\u200c\u200d")
_INVISIBLE_EXTRA = set(
    "\u034f\u180e\u115f\u1160\u17b4\u17b5\u2800\u3164\uffa0"
    + "".join(chr(c) for c in range(0xFE00, 0xFE0F))
    + "".join(chr(c) for c in range(0xE0100, 0xE01F0)))


def _is_invisible(ch):
    if ch in _INVISIBLE_EXCEPTIONS or ch in BIDI_CONTROLS:
        return False
    return unicodedata.category(ch) == "Cf" or ch in _INVISIBLE_EXTRA

LINK_RE = re.compile(
    r"(?i)(?:\b[a-z][a-z0-9+.-]*://|\bwww\.|\]\s*\(|\b(?:javascript|data|mailto|tel):"
    r"|\b[a-z0-9](?:[a-z0-9-]*[a-z0-9])?\.(?:com|net|org|io|ai|co|me|app|dev|xyz|info|site|online)\b)"
)
HTML_RE = re.compile(r"<\s*/?\s*[a-zA-Z][^>]*>|&(?:lt|gt|#0*60|#0*62);")
SECRET_VALUE_RE = re.compile(r"(?i)\bBearer\s+\S+|\bsk-[A-Za-z0-9_-]{8,}|\bghp_[A-Za-z0-9]{8,}")

_PLACEHOLDER_IDS = {
    "tbd", "todo", "*", "?", "n/a", "na", "none", "null", "unknown",
    "placeholder", "xxx", "-", "example",
}
_PLACEHOLDER_ID_RE = re.compile(r"^(\*+|\?+|-+|<[^>]*>|\{[^}]*\})$")
_PLACEHOLDER_NAMES = _PLACEHOLDER_IDS | {"user", "name", "display name", "اسم"}
_RESERVED_NAMES = {
    "admin", "administrator", "support", "system", "moderator", "official",
    "majlis", "majlis support", "majlis admin",
    "المشرف", "الدعم", "النظام", "المسؤول", "رسمي",
}


def _norm_key(key):
    return re.sub(r"[^a-z0-9]", "", str(key).lower())


_SECRET_KEYS = {_norm_key(k) for k in (
    "api_key", "access_token", "auth_token", "password", "passwd", "secret",
    "private_key", "credential", "session_token", "refresh_token",
    "client_secret", "authorization", "token", "bearer",
    # R2: compound secret fields; _norm_key folds camelCase, so
    # bearerToken/authToken/apiKey spellings land on these too.
    "bearer_token", "api_token", "id_token", "oauth_token",
    "csrf_token", "xsrf_token", "jwt", "jwt_token", "secret_key",
    "signing_key", "webhook_secret", "shared_secret",
)}


def _comparison_form(text):
    """Fold a name for reserved/placeholder comparison (R1, R2).

    NFKD, drop combining marks (Arabic diacritics included) and the
    tatweel U+0640, casefold, turn punctuation/symbols into spaces,
    and collapse whitespace, so stretched, vocalized, punctuated or
    double-spaced spellings of a reserved name still match it.
    R2: also drop every format char (category Cf) here, including
    the U+200C/U+200D exceptions the invisible check allows, so a
    reserved name split by ZWNJ/ZWJ still matches it. The exception
    itself stays in the invisible check; only comparison folds it.
    """
    decomposed = unicodedata.normalize("NFKD", text)
    kept = []
    for ch in decomposed:
        if ch == "\u0640" or unicodedata.category(ch) in ("Mn", "Me", "Cf"):
            continue
        if unicodedata.category(ch)[0] in "PS":
            kept.append(" ")
        else:
            kept.append(ch)
    return " ".join("".join(kept).casefold().split())


_PLACEHOLDER_FOLDED = {_comparison_form(n) for n in _PLACEHOLDER_NAMES} - {""}
_RESERVED_FOLDED = {_comparison_form(n) for n in _RESERVED_NAMES} - {""}


def _secret_value_present(value):
    if value is None:
        return False
    if isinstance(value, str):
        return bool(value.strip()) and value.strip().lower() not in (
            "[redacted]", "redacted", "***", "<redacted>")
    if isinstance(value, (list, dict)):
        return bool(value)
    return True


def _scan_secrets(node, codes):
    if isinstance(node, dict):
        for key, value in node.items():
            if _norm_key(key) in _SECRET_KEYS and _secret_value_present(value):
                codes.add("SECRET_LITERAL")
            _scan_secrets(value, codes)
    elif isinstance(node, list):
        for item in node:
            _scan_secrets(item, codes)
    elif isinstance(node, str):
        if SECRET_VALUE_RE.search(node):
            codes.add("SECRET_LITERAL")


def _is_placeholder_id(pid):
    stripped = pid.strip()
    return stripped.lower() in _PLACEHOLDER_IDS or bool(
        _PLACEHOLDER_ID_RE.match(stripped))


def check(data):
    codes = set()
    if not isinstance(data, dict):
        return {"INVALID_INPUT"}
    _scan_secrets(data, codes)
    profiles = data.get("profiles")
    if not isinstance(profiles, list) or not profiles:
        codes.add("PROFILES_EMPTY")
        return codes
    seen_ids = set()
    for entry in profiles:
        if not isinstance(entry, dict) or not entry:
            codes.add("PROFILE_ENTRY_EMPTY")
            continue
        pid = entry.get("id")
        if not isinstance(pid, str) or not pid.strip():
            codes.add("PROFILE_ID_MISSING")
        elif _is_placeholder_id(pid):
            codes.add("PROFILE_ID_PLACEHOLDER")
        elif pid != pid.strip():
            codes.add("PROFILE_ID_WHITESPACE")
            if pid.strip() in seen_ids:
                codes.add("DUPLICATE_PROFILE_ID")
            else:
                seen_ids.add(pid.strip())
        elif pid in seen_ids:
            codes.add("DUPLICATE_PROFILE_ID")
        else:
            seen_ids.add(pid)
        if "display_name" not in entry:
            codes.add("DISPLAY_NAME_MISSING")
            continue
        name = entry["display_name"]
        if not isinstance(name, str):
            codes.add("DISPLAY_NAME_NOT_STRING")
            continue
        if not name.strip():
            codes.add("DISPLAY_NAME_EMPTY")
            continue
        if name != name.strip():
            codes.add("DISPLAY_NAME_WHITESPACE")
        text = unicodedata.normalize("NFC", name.strip())
        if len(text) > MAX_NAME_LENGTH:
            codes.add("DISPLAY_NAME_TOO_LONG")
        folded = _comparison_form(text)
        if folded in _PLACEHOLDER_FOLDED or _PLACEHOLDER_ID_RE.match(text):
            codes.add("DISPLAY_NAME_PLACEHOLDER")
        if folded in _RESERVED_FOLDED:
            codes.add("DISPLAY_NAME_RESERVED")
        if "\n" in text or "\r" in text:
            codes.add("DISPLAY_NAME_MULTILINE")
        for ch in text:
            if unicodedata.category(ch) == "Cc" or ch == "\u007f":
                codes.add("DISPLAY_NAME_CONTROL_CHARS")
                break
        if any(ch in BIDI_CONTROLS for ch in text):
            codes.add("DISPLAY_NAME_BIDI_CONTROL")
        if any(_is_invisible(ch) for ch in text):
            codes.add("DISPLAY_NAME_INVISIBLE_CHARS")
        if LINK_RE.search(text):
            codes.add("DISPLAY_NAME_LINK_PRESENT")
        if HTML_RE.search(text):
            codes.add("DISPLAY_NAME_HTML_PRESENT")
        if unicodedata.category(text[0]).startswith("M"):
            codes.add("DISPLAY_NAME_LEADING_MARK")
        if not any(unicodedata.category(ch)[0] in "LN" for ch in text):
            codes.add("DISPLAY_NAME_NO_LETTER_OR_DIGIT")
    return codes


def _no_duplicates(pairs):
    obj = {}
    for key, value in pairs:
        if key in obj:
            raise ValueError("duplicate key")
        obj[key] = value
    return obj


def main(argv):
    if len(argv) != 2:
        print(json.dumps({"codes": ["UNREADABLE_INPUT"], "ok": False}))
        return 2
    try:
        with open(argv[1], "r", encoding="utf-8") as fh:
            data = json.load(fh, object_pairs_hook=_no_duplicates)
    except (OSError, ValueError, UnicodeDecodeError):
        print(json.dumps({"codes": ["UNREADABLE_INPUT"], "ok": False}))
        return 2
    codes = check(data)
    if "INVALID_INPUT" in codes:
        print(json.dumps({"codes": ["INVALID_INPUT"], "ok": False}))
        return 2
    print(json.dumps({"codes": sorted(codes), "ok": not codes}))
    return 0 if not codes else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
