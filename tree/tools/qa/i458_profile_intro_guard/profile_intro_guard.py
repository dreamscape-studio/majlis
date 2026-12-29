#!/usr/bin/env python3
"""I-458 — Majlis profile-intro guard (cap / control / links), fail-closed.

Input JSON: {"profiles": [{"id": "...", "intro": "..."}]}
The guard only validates intro text shape; it never edits a profile and
never echoes intro text. Output is JSON with codes only.
Exit 0 = clean, 1 = violations, 2 = unreadable/invalid input.
"""
import json
import re
import sys
import unicodedata

MAX_INTRO_LENGTH = 300  # Unicode code points after NFC normalization
MAX_LINES = 3

BIDI_CONTROLS = set("\u202a\u202b\u202c\u202d\u202e\u2066\u2067\u2068\u2069\u200e\u200f")
INVISIBLE = set("\u200b\u2060\ufeff\u00ad")

LINK_RE = re.compile(
    r"(?i)(?:\b[a-z][a-z0-9+.-]*://|\bwww\.|\]\s*\(|\b(?:javascript|data|mailto|tel):"
    r"|\b[a-z0-9](?:[a-z0-9-]*[a-z0-9])?\.(?:com|net|org|io|ai|co|me|app|dev|xyz|info|site|online)\b)"
)
HTML_RE = re.compile(r"<\s*/?\s*[a-zA-Z][^>]*>|&(?:lt|gt|#0*60|#0*62);")
SECRET_FIELD_RE = re.compile(
    r"(?i)^(api[-_]?key|access[-_]?token|auth[-_]?token|password|passwd|secret|"
    r"private[-_]?key|credential|session[-_]?token)$"
)
SECRET_VALUE_RE = re.compile(r"(?i)\bBearer\s+\S+|\bsk-[A-Za-z0-9_-]{8,}|\bghp_[A-Za-z0-9]{8,}")


def _norm_key(key):
    return re.sub(r"[^a-z0-9]", "", str(key).lower())


_SECRET_KEYS = {_norm_key(k) for k in (
    "api_key", "apiKey", "access_token", "accessToken", "auth_token", "password",
    "passwd", "secret", "private_key", "privateKey", "credential", "session_token",
)}


_PLACEHOLDER_IDS = {
    "tbd", "todo", "*", "?", "n/a", "na", "none", "null", "unknown",
    "placeholder", "xxx", "-", "example",
}
_PLACEHOLDER_ID_RE = re.compile(r"^(\*+|\?+|-+|<[^>]*>|\{[^}]*\})$")


def _is_placeholder_id(pid):
    stripped = pid.strip()
    return stripped.lower() in _PLACEHOLDER_IDS or bool(
        _PLACEHOLDER_ID_RE.match(stripped))


def _secret_value_present(value):
    """Any non-empty value under a secret key counts, whatever its type.

    Only an explicit redaction placeholder, an empty string, null, and
    empty containers are allowed; numbers, booleans, and non-empty
    containers are literal secrets (R1, Muse 11 review seq 22122).
    """
    if value is None:
        return False
    if isinstance(value, str):
        return bool(value.strip()) and value.strip().lower() not in (
            "[redacted]", "redacted", "***", "<redacted>")
    if isinstance(value, (list, dict)):
        return bool(value)
    return True  # numbers, booleans, anything else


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
            # Padded ids fail closed and still join duplicate comparison
            # in stripped form, so "u1" + " u1 " cannot slip past (R1).
            codes.add("PROFILE_ID_WHITESPACE")
            if pid.strip() in seen_ids:
                codes.add("DUPLICATE_PROFILE_ID")
            else:
                seen_ids.add(pid.strip())
        elif pid in seen_ids:
            codes.add("DUPLICATE_PROFILE_ID")
        else:
            seen_ids.add(pid)
        if "intro" not in entry:
            codes.add("INTRO_MISSING")
            continue
        intro = entry["intro"]
        if not isinstance(intro, str):
            codes.add("INTRO_NOT_STRING")
            continue
        if intro == "":
            continue  # empty intro = explicit clearing, allowed
        if not intro.strip():
            codes.add("INTRO_WHITESPACE_ONLY")
            continue
        text = unicodedata.normalize("NFC", intro)
        if len(text) > MAX_INTRO_LENGTH:
            codes.add("INTRO_TOO_LONG")
        if text.count("\n") + 1 > MAX_LINES:
            codes.add("INTRO_TOO_MANY_LINES")
        for ch in text:
            if ch == "\n":
                continue
            if unicodedata.category(ch) == "Cc" or ch == "\u007f":
                codes.add("INTRO_CONTROL_CHARS")
                break
        if any(ch in BIDI_CONTROLS for ch in text):
            codes.add("INTRO_BIDI_CONTROL")
        if any(ch in INVISIBLE for ch in text):
            codes.add("INTRO_INVISIBLE_CHARS")
        if LINK_RE.search(text):
            codes.add("INTRO_LINK_PRESENT")
        if HTML_RE.search(text):
            codes.add("INTRO_HTML_PRESENT")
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
