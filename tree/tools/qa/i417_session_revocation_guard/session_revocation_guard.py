#!/usr/bin/env python3
"""Read-only guard for the session-revocation contract (I-417).

A file describing session revocation/logout must: reject revoked or
expired sessions fail-closed (never claim they are accepted), scope
device revocation to that device only, carry no literal session
token, and state explicit behaviour when the revocation service is
unreachable (fail closed, never fail open).

Exit 0 clean, 1 violations, 2 missing/empty/non-UTF-8 input
(fail closed; 2 beats 1 in a batch). JSON output, codes only;
token values are never echoed.
"""
import json
import re
import sys
from pathlib import Path

TOPIC = re.compile(
    r"session\s+revocation|revoke[sd]?\s+(?:a\s+)?session|logout|"
    r"إلغاء\s+الجلسة|تسجيل\s+الخروج|جلسة\s+ملغاة", re.I)
ACCEPTED_BAD = re.compile(
    r"(revoked|expired)\s+session[^\n]{0,40}\b(accepted|allowed|valid)\b"
    r"|\b(accept|allow)[^\n]{0,30}(revoked|expired)\s+session"
    r"|جلسة\s+(ملغاة|منتهية)[^\n]{0,30}(مقبولة|مسموحة|صالحة)", re.I)
UNSCOPED = re.compile(
    r"revok\w*\s+(?:one\s+)?device[^\n]{0,40}\b(all|every|other)\b"
    r"|إلغاء\s+جهاز[^\n]{0,30}(كل|جميع|غيره)", re.I)
TOKEN_LITERAL = re.compile(
    r"(session[_\-]?(?:token|id|secret))\s*[:=]\s*['\"]([^'\"]{4,})['\"]",
    re.I)
PLACEHOLDER = re.compile(r"^\$\{|^<|placeholder|example|changeme|redacted|xxx", re.I)
UNAVAILABLE_BEHAVIOR = re.compile(
    r"revocation-service-unavailable:\s*\S|"
    r"تعذر\s+الوصول\s+لخدمة\s+الإلغاء", re.I)
FAIL_OPEN = re.compile(
    r"(revocation\s+service\s+unavailable|service\s+unreachable)"
    r"[^\n]{0,50}\b(allow|accept|fail\s+open)\b"
    r"|تعذر\s+الوصول[^\n]{0,40}(السماح|قبول|فتح)", re.I)


def check_text(text):
    codes = []
    if not TOPIC.search(text):
        return codes
    if ACCEPTED_BAD.search(text):
        codes.append("REVOKED_OR_EXPIRED_SESSION_ACCEPTED")
    if UNSCOPED.search(text):
        codes.append("DEVICE_REVOCATION_NOT_SCOPED")
    for m in TOKEN_LITERAL.finditer(text):
        if not PLACEHOLDER.search(m.group(2).strip()):
            codes.append("SESSION_TOKEN_LITERAL")
            break
    if FAIL_OPEN.search(text):
        codes.append("REVOCATION_UNAVAILABLE_FAIL_OPEN")
    elif not UNAVAILABLE_BEHAVIOR.search(text):
        codes.append("MISSING_REVOCATION_UNAVAILABLE_BEHAVIOR")
    return codes


def main(argv):
    if not argv:
        print(json.dumps({"error": "usage: session_revocation_guard.py <file>..."}))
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
