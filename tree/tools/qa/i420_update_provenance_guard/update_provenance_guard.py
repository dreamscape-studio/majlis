#!/usr/bin/env python3
"""I-420 update provenance guard: fail-closed check of an update record.
An update without a documented, verified source or without a signature is
rejected. No literal secret may appear in the record/evidence. Output is
JSON codes only; secret values are never printed.
Exit 0 = ok, 1 = violations, 2 = missing/unreadable/malformed input."""
import json, re, sys

ALLOWED_ALGORITHMS = {"ed25519", "ecdsa-p256", "rsa-pss-sha256"}
SECRET_RE = re.compile(r"(password|secret|token|api[_-]?key)\s*[:=]\s*\S+|bearer\s+\S+|-----BEGIN [A-Z ]*PRIVATE KEY-----", re.I)
FINGERPRINT_RE = re.compile(r"^[0-9a-f]{64}$")
SECRET_FIELD_NAMES = {"secret", "token", "password", "api_key", "private_key"}
# Declared placeholders only: these exact values in a named secret field are
# not literal secrets. Anything else non-empty is rejected.
SECRET_PLACEHOLDERS = {"<redacted>", "redacted", "<placeholder>", "placeholder", "***"}

def strings(value):
    if isinstance(value, str):
        yield value
    elif isinstance(value, dict):
        for v in value.values():
            yield from strings(v)
    elif isinstance(value, list):
        for v in value:
            yield from strings(v)

def has_named_secret(value):
    """True if a JSON field named secret/token/password/api_key/private_key
    (any depth, case-insensitive) holds a literal non-placeholder value."""
    if isinstance(value, dict):
        for key, item in value.items():
            name = str(key).strip().lower().replace("-", "_")
            if name in SECRET_FIELD_NAMES:
                if isinstance(item, str):
                    if item.strip() and item.strip().lower() not in SECRET_PLACEHOLDERS:
                        return True
                elif item not in (None, False, "", [], {}):
                    return True
            if has_named_secret(item):
                return True
    elif isinstance(value, list):
        return any(has_named_secret(item) for item in value)
    return False

def check(record):
    codes = []
    if not isinstance(record, dict):
        return ["RECORD_NOT_OBJECT"]
    if not str(record.get("update_id") or "").strip():
        codes.append("MISSING_UPDATE_ID")
    source = record.get("source") if isinstance(record.get("source"), dict) else {}
    if not (str(source.get("name") or "").strip() and str(source.get("origin") or "").strip()):
        codes.append("MISSING_PROVENANCE_SOURCE")
    elif source.get("verified") is not True:
        codes.append("UNVERIFIED_SOURCE")
    signature = record.get("signature") if isinstance(record.get("signature"), dict) else {}
    if signature.get("present") is not True:
        codes.append("MISSING_SIGNATURE")
    else:
        if str(signature.get("algorithm") or "").lower() not in ALLOWED_ALGORITHMS:
            codes.append("WEAK_OR_UNKNOWN_SIGNATURE_ALGORITHM")
        if not FINGERPRINT_RE.match(str(signature.get("fingerprint") or "")):
            codes.append("MALFORMED_SIGNATURE_FINGERPRINT")
    if has_named_secret(record) or any(SECRET_RE.search(s) for s in strings(record)):
        codes.append("PLAINTEXT_SECRET_IN_RECORD")
    return codes

def main(argv):
    if len(argv) != 2:
        print(json.dumps({"ok": False, "codes": ["USAGE"]}))
        return 2
    try:
        with open(argv[1], encoding="utf-8") as fh:
            record = json.load(fh)
    except (OSError, ValueError):
        print(json.dumps({"ok": False, "codes": ["UNREADABLE_OR_MALFORMED_INPUT"]}))
        return 2
    codes = check(record)
    print(json.dumps({"ok": not codes, "codes": codes}))
    return 0 if not codes else 1

if __name__ == "__main__":
    sys.exit(main(sys.argv))
