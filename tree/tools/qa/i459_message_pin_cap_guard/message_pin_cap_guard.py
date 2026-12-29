#!/usr/bin/env python3
"""I-459 Majlis message pin-cap guard (stdlib, read-only).

A pinned-message snapshot is accepted only when it names an explicit
conversation, a positive pin cap, an explicit authorized-pinner roster,
and pins whose message is explicit, not deleted, not duplicated, and
pinned by an authorized pinner, with a matching declared count and a
valid timezone-aware non-future timestamp. Anything missing fails closed.
This guard only checks snapshots; it pins/unpins nothing.
Output is JSON codes only; input is never echoed, secrets never printed.
Exit: 0 clean, 1 violations, 2 unreadable/invalid input (dominates a batch).
"""
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

PLACEHOLDERS = {"", "tbd", "todo", "none", "null", "n/a", "unknown",
                "placeholder", "example", "changeme"}
WILDCARD = {"*", "all", "any", "everything", "wildcard"}
SECRET_FIELDS = {"token", "secret", "password", "apikey", "privatekey",
                 "accesstoken", "refreshtoken", "auth"}
SECRET_PLACEHOLDERS = {"", "redacted", "[redacted]", "<redacted>", "placeholder",
                       "example", "changeme", "none", "null", "***"}
SECRET_PATTERNS = [
    re.compile(r"Bearer\s+[A-Za-z0-9._\-]{8,}"),
    re.compile(r"\bsk-[A-Za-z0-9]{8,}"),
    re.compile(r"\bghp_[A-Za-z0-9]{8,}"),
    re.compile(r"(?i)\b(token|secret|password|api[_-]?key|private[_-]?key)\s*[:=]\s*\S+"),
]


def _is_placeholder(value):
    return not isinstance(value, str) or value.strip().lower() in PLACEHOLDERS


def _not_explicit(value):
    return value.strip().lower() in WILDCARD or "*" in value


def _parse_ts(value):
    if not isinstance(value, str) or not value.strip():
        return None
    text = value.strip()
    if text.endswith(("Z", "z")):
        text = text[:-1] + "+00:00"
    try:
        dt = datetime.fromisoformat(text)
    except ValueError:
        return None
    if dt.tzinfo is None or dt.utcoffset() is None:
        return None
    return dt


def _secret_codes(node):
    codes = set()
    if isinstance(node, dict):
        for key, value in node.items():
            norm = re.sub(r"[^a-z0-9]", "", key.lower()) if isinstance(key, str) else ""
            if (norm in SECRET_FIELDS and isinstance(value, str)
                    and value.strip().lower() not in SECRET_PLACEHOLDERS):
                codes.add("SECRET_LITERAL")
            codes |= _secret_codes(value)
    elif isinstance(node, list):
        for item in node:
            codes |= _secret_codes(item)
    elif isinstance(node, str):
        for pat in SECRET_PATTERNS:
            if pat.search(node):
                codes.add("SECRET_LITERAL")
                break
    return codes


def _valid_cap(value):
    return isinstance(value, int) and not isinstance(value, bool) and value > 0


def check_document(doc, now=None):
    if not isinstance(doc, dict):
        return ["MISSING_PINS"]
    codes = set(_secret_codes(doc))
    now = now or datetime.now(timezone.utc)

    conversation = doc.get("conversation_id") or doc.get("conversation")
    if _is_placeholder(conversation):
        codes.add("PIN_WITHOUT_CONVERSATION")
    elif _not_explicit(conversation):
        codes.add("PIN_CONVERSATION_NOT_EXPLICIT")

    cap = doc.get("cap", doc.get("max_pinned"))
    if cap is None:
        codes.add("PIN_WITHOUT_CAP")
    elif not _valid_cap(cap):
        codes.add("PIN_CAP_INVALID")

    authorized = doc.get("authorized_pinners")
    roster = set()
    if not isinstance(authorized, list) or not authorized:
        codes.add("PIN_WITHOUT_AUTHORIZED")
    else:
        for person in authorized:
            if _is_placeholder(person):
                codes.add("PIN_WITHOUT_AUTHORIZED")
            elif _not_explicit(person):
                codes.add("PIN_AUTHORIZED_NOT_EXPLICIT")
            elif person.strip() in roster:
                codes.add("DUPLICATE_AUTHORIZED_PINNER")
            else:
                roster.add(person.strip())

    pinned = doc.get("pinned")
    if not isinstance(pinned, list):
        codes.add("MISSING_PINS")
        pinned = []
    seen = set()
    for pin in pinned:
        if not isinstance(pin, dict):
            codes.add("PIN_WITHOUT_MESSAGE")
            codes.add("PIN_WITHOUT_PINNER")
            continue
        message = pin.get("message_id") or pin.get("message")
        if _is_placeholder(message):
            codes.add("PIN_WITHOUT_MESSAGE")
        elif _not_explicit(message):
            codes.add("PIN_MESSAGE_NOT_EXPLICIT")
        elif message.strip() in seen:
            codes.add("DUPLICATE_PIN")
        else:
            seen.add(message.strip())
        for flag in ("deleted", "message_deleted"):
            if flag in pin and pin[flag] is not False:
                codes.add("PIN_DELETED_MESSAGE")
        pinner = pin.get("pinned_by") or pin.get("pinner")
        if _is_placeholder(pinner):
            codes.add("PIN_WITHOUT_PINNER")
        elif _not_explicit(pinner):
            codes.add("PIN_PINNER_NOT_EXPLICIT")
        elif roster and pinner.strip() not in roster:
            codes.add("PINNER_NOT_AUTHORIZED")

    if _valid_cap(cap) and len(pinned) > cap:
        codes.add("PIN_COUNT_OVER_CAP")

    declared = doc.get("declared_count", doc.get("count"))
    if declared is None:
        codes.add("PIN_WITHOUT_DECLARED_COUNT")
    elif (not isinstance(declared, int)
            or isinstance(declared, bool) or declared != len(pinned)):
        codes.add("PIN_COUNT_MISMATCH")

    raw_ts = doc.get("timestamp") or doc.get("counted_at")
    if raw_ts is None or (isinstance(raw_ts, str) and not raw_ts.strip()):
        codes.add("MISSING_TIMESTAMP")
    else:
        dt = _parse_ts(raw_ts)
        if dt is None:
            codes.add("INVALID_TIMESTAMP")
        elif dt > now:
            codes.add("TIMESTAMP_IN_FUTURE")
    return sorted(codes)


def _no_dupes(pairs):
    obj = {}
    for key, value in pairs:
        if key in obj:
            raise ValueError("duplicate key")
        obj[key] = value
    return obj


def check_file(path):
    """Return (exit_code, codes). 2 = unreadable/invalid, fail closed."""
    try:
        text = Path(path).read_bytes().decode("utf-8")
        if not text.strip():
            return 2, ["UNREADABLE_INPUT"]
        doc = json.loads(text, object_pairs_hook=_no_dupes)
    except (OSError, UnicodeDecodeError, ValueError):
        return 2, ["UNREADABLE_INPUT"]
    codes = check_document(doc)
    return (1 if codes else 0), codes


def main(argv):
    if len(argv) < 2:
        print(json.dumps({"codes": ["UNREADABLE_INPUT"], "ok": False}, sort_keys=True))
        return 2
    worst = 0
    all_codes = set()
    for path in argv[1:]:
        code, codes = check_file(path)
        worst = max(worst, code)
        all_codes.update(codes)
    print(json.dumps({"codes": sorted(all_codes), "ok": worst == 0}, sort_keys=True))
    return worst


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
