#!/usr/bin/env python3
"""I-462 Majlis thread pin-cap guard (read-only, stdlib only).

Fail-closed validation of declared thread pins: an explicit positive
pin cap per thread (null/unlimited is a violation), pinned count at or
under the cap, every pinned message present with a real (non-placeholder)
id, no duplicate pinned message in a thread or across threads, and every
pin made by an explicitly authorized pinner. No literal secrets (values
are never printed). The guard validates declared state only; it pins
and unpins nothing.
Exit codes: 0 clean, 1 violations, 2 unreadable/invalid input.
"""
import json
import re
import sys

SECRET_KEYS = {
    "token", "secret", "password", "passwd", "apikey", "privatekey",
    "accesstoken", "authtoken", "refreshtoken", "authorization",
    "bearer", "clientsecret", "sessiontoken", "credential",
}
PLACEHOLDERS = {"[redacted]", "redacted", "***", "<redacted>", "placeholder"}
ID_PLACEHOLDERS = {
    "tbd", "todo", "*", "?", "n/a", "na", "none", "null", "unknown",
    "placeholder", "xxx", "-", "example",
}
SECRET_PATTERNS = [
    re.compile(r"Bearer\s+[A-Za-z0-9._\-]{8,}", re.IGNORECASE),
    re.compile(r"\bsk-[A-Za-z0-9_\-]{8,}"),
    re.compile(r"\bghp_[A-Za-z0-9]{8,}"),
]


def _norm_key(key):
    return re.sub(r"[^a-z0-9]", "", str(key).lower())


def _is_placeholder(value):
    return isinstance(value, str) and value.strip().lower() in PLACEHOLDERS


def _has_secret(node):
    if isinstance(node, dict):
        for key, value in node.items():
            if _norm_key(key) in SECRET_KEYS and value not in (None, "", [], {}):
                if not _is_placeholder(value):
                    return True
            if _has_secret(value):
                return True
        return False
    if isinstance(node, list):
        return any(_has_secret(item) for item in node)
    if isinstance(node, str):
        if _is_placeholder(node):
            return False
        return any(p.search(node) for p in SECRET_PATTERNS)
    return False


def _id_state(value):
    """Return 'ok', 'missing', or 'placeholder' for an identifier."""
    if not isinstance(value, str) or not value.strip():
        return "missing"
    if value != value.strip() or value.strip().lower() in ID_PLACEHOLDERS:
        return "placeholder"
    return "ok"


def _threads(data):
    if isinstance(data, list):
        return data
    if isinstance(data, dict):
        for key in ("threads", "thread_pins"):
            if isinstance(data.get(key), list):
                return data[key]
        return [data]
    return None


def validate(data):
    threads = _threads(data)
    if threads is None:
        return ["THREAD_PIN_NOT_OBJECT"]
    if not threads:
        return ["THREAD_PIN_EMPTY"]
    violations = []
    seen_threads = set()
    seen_messages = set()
    for thread in threads:
        if not isinstance(thread, dict):
            violations.append("THREAD_PIN_NOT_OBJECT")
            continue
        thread_id = thread.get("thread_id", thread.get("id"))
        state = _id_state(thread_id)
        if state == "missing":
            violations.append("THREAD_WITHOUT_ID")
        elif state == "placeholder":
            violations.append("THREAD_ID_PLACEHOLDER")
        elif thread_id in seen_threads:
            violations.append("THREAD_DUPLICATE")
        else:
            seen_threads.add(thread_id)
        # Pin cap: explicit positive int; null/unlimited fails closed.
        cap = thread.get("pin_cap", thread.get("cap"))
        if cap is None:
            violations.append("THREAD_PIN_WITHOUT_CAP")
            cap = None
        elif not isinstance(cap, int) or isinstance(cap, bool) or cap <= 0:
            violations.append("THREAD_PIN_INVALID_CAP")
            cap = None
        # Authorized pinners: explicit non-empty list of real ids.
        authorized = thread.get("authorized_pinners")
        authorized_set = set()
        if not isinstance(authorized, list) or not authorized:
            violations.append("THREAD_PIN_WITHOUT_AUTHORIZED_PINNERS")
        else:
            for person in authorized:
                if _id_state(person) != "ok":
                    # Fail closed: never silently drop an invalid,
                    # placeholder, padded, or non-string entry (R1).
                    violations.append("AUTHORIZED_PINNER_INVALID")
                elif person in authorized_set:
                    violations.append("AUTHORIZED_PINNER_DUPLICATE")
                else:
                    authorized_set.add(person)
            if not authorized_set:
                violations.append("THREAD_PIN_WITHOUT_AUTHORIZED_PINNERS")
        # Pinned list must be declared (empty list is an explicit state).
        if "pinned" not in thread:
            violations.append("THREAD_PIN_WITHOUT_PINNED_LIST")
            pinned = None
        elif not isinstance(thread["pinned"], list):
            violations.append("THREAD_PIN_PINNED_NOT_LIST")
            pinned = None
        else:
            pinned = thread["pinned"]
        if pinned is not None:
            if cap is not None and len(pinned) > cap:
                violations.append("THREAD_PIN_CAP_EXCEEDED")
            for pin in pinned:
                if not isinstance(pin, dict):
                    violations.append("PINNED_MESSAGE_WITHOUT_ID")
                    continue
                message_id = pin.get("message_id", pin.get("id"))
                state = _id_state(message_id)
                if state == "missing":
                    violations.append("PINNED_MESSAGE_WITHOUT_ID")
                elif state == "placeholder":
                    violations.append("PINNED_MESSAGE_ID_PLACEHOLDER")
                elif message_id in seen_messages:
                    violations.append("PINNED_MESSAGE_DUPLICATE")
                else:
                    seen_messages.add(message_id)
                pinner = pin.get("pinned_by", pin.get("pinner"))
                state = _id_state(pinner)
                if state == "missing":
                    violations.append("PIN_WITHOUT_PINNER")
                elif state == "placeholder":
                    violations.append("PIN_PINNER_PLACEHOLDER")
                elif authorized_set and pinner not in authorized_set:
                    violations.append("PIN_BY_UNAUTHORIZED")
        if _has_secret(thread):
            violations.append("SECRET_LITERAL_IN_THREAD_PIN")
    return violations


def _no_duplicates(pairs):
    obj = {}
    for key, value in pairs:
        if key in obj:
            raise ValueError("duplicate key")
        obj[key] = value
    return obj


def main(argv):
    if len(argv) != 2:
        print(json.dumps({"violations": ["INPUT_UNREADABLE"]}))
        return 2
    try:
        with open(argv[1], "r", encoding="utf-8") as handle:
            data = json.load(handle, object_pairs_hook=_no_duplicates)
    except (OSError, UnicodeDecodeError, ValueError):
        print(json.dumps({"violations": ["INPUT_UNREADABLE"]}))
        return 2
    violations = validate(data)
    print(json.dumps({"violations": violations}))
    return 1 if violations else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
