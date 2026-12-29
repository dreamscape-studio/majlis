#!/usr/bin/env python3
"""Read-only guard for the peer-pairing contract (I-409).

A text/config file that mentions peer pairing must either carry a
non-empty ``signed-identity-evidence:`` marker in the same file, or
keep the pairing explicitly ``NOT TESTED``. Claiming pairing is
secure/safe additionally requires a non-empty
``signature-decision-evidence:`` marker (DreamScape's signature
decision); without it the secure claim is rejected, because the
decision is still pending. A literal pairing secret/code is rejected
and never echoed.

Exit 0 clean, 1 violations, 2 missing/empty/non-UTF-8 input
(fail closed; 2 beats 1 in a batch). JSON output, codes only.
"""
import json
import re
import sys
from pathlib import Path

PAIRING = re.compile(r"peer[\s_-]*pairing|pairing|إقران\s*الأقران|إقران", re.I)
SIGNED_IDENTITY = re.compile(
    r"signed-identity-evidence:[ \t]*\S|signed\s+identity|هوية\s+موقعة", re.I)
SIGNATURE_DECISION = re.compile(
    r"signature-decision-evidence:[ \t]*\S", re.I)
SECURE_CLAIM = re.compile(
    r"(pairing|إقران)[^\n]{0,40}\b(secure|safe|trusted)\b"
    r"|\b(secure|safe|trusted)\b[^\n]{0,40}(pairing|إقران)"
    r"|إقران[^\n]{0,20}آمن|آمن[^\n]{0,20}إقران", re.I)
NOT_TESTED = re.compile(r"NOT\s+TESTED|غير\s+مختبر", re.I)
SECRET_LITERAL = re.compile(
    r"(pairing[_\-]?(?:secret|code|key|token))\s*[:=]\s*"
    r"['\"]([^'\"]{4,})['\"]", re.I)
PLACEHOLDER = re.compile(
    r"^\$\{|^<|placeholder|example|changeme|redacted|xxx", re.I)


def check_text(text):
    codes = []
    if not PAIRING.search(text):
        return codes
    signed = bool(SIGNED_IDENTITY.search(text))
    if not signed:
        codes.append("PAIRING_WITHOUT_SIGNED_IDENTITY")
        if not NOT_TESTED.search(text):
            codes.append("MISSING_NOT_TESTED_FOR_UNSIGNED_PAIRING")
    if SECURE_CLAIM.search(text) and not SIGNATURE_DECISION.search(text):
        codes.append("PAIRING_SECURE_CLAIM_BEFORE_SIGNATURE_DECISION")
    for m in SECRET_LITERAL.finditer(text):
        if not PLACEHOLDER.search(m.group(2).strip()):
            codes.append("PAIRING_SECRET_LITERAL")
            break
    return codes


def main(argv):
    if not argv:
        print(json.dumps({"error": "usage: peer_pairing_guard.py <file>..."}))
        return 2
    results, worst = [], 0
    for name in argv:
        try:
            raw = Path(name).read_bytes()
            if not raw.strip():
                raise ValueError("empty")
            text = raw.decode("utf-8")
        except (OSError, ValueError, UnicodeDecodeError):
            results.append({"file": name, "codes": ["UNREADABLE_INPUT"]})
            worst = 2
            continue
        codes = check_text(text)
        results.append({"file": name, "codes": codes})
        if codes and worst == 0:
            worst = 1
    print(json.dumps({"checked": len(argv), "results": results},
                     ensure_ascii=False))
    return worst


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
