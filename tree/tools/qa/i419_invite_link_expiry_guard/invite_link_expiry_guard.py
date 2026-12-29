#!/usr/bin/env python3
"""Read-only guard for the invite-link expiry contract (I-419).

A file describing invite links must: reject expired or already-used
invite links fail-closed (never claim they are accepted), state an
explicit expiry duration, state an explicit single-use limit, never
allow reuse, and carry no literal invite secret.

Exit 0 clean, 1 violations, 2 missing/empty/non-UTF-8 input
(fail closed; 2 beats 1 in a batch). JSON output, codes only;
secret values are never echoed.
"""
import json
import re
import sys
from pathlib import Path

TOPIC = re.compile(
    r"invite\s+link|invitation\s+link|رابط\s+دعوة|روابط\s+الدعوة", re.I)
ACCEPTED_BAD = re.compile(
    r"(expired|used|redeemed)\s+invite(?:\s+link)?[^\n]{0,40}"
    r"\b(accepted|allowed|valid)\b"
    r"|\b(accept|allow)[^\n]{0,30}(expired|used|redeemed)\s+invite"
    r"|رابط\s+دعوة\s+(منتهٍ|منتهي|مستخدم)[^\n]{0,30}(مقبول|مسموح|صالح)",
    re.I)
REUSE_BAD = re.compile(
    r"invite(?:\s+link)?[^\n]{0,30}\b(reusable|reused|multiple\s+uses)\b"
    r"|\b(reuse|reused)\b[^\n]{0,30}invite"
    r"|رابط\s+دعوة[^\n]{0,30}(قابل\s+لإعادة\s+الاستخدام|يُعاد\s+استخدامه)",
    re.I)
EXPIRY = re.compile(
    r"invite-link-expiry:[ \t]*\S|expiry\s+duration\s*[:=][ \t]*\S"
    r"|مدة\s+صلاحية\s+رابط\s+الدعوة\s*[:：]?[ \t]*\S", re.I)
SINGLE_USE = re.compile(
    r"invite-max-uses:\s*1\b|single[-\s]use\s+invite"
    r"|حد\s+استخدام\s+واحد|استخدام\s+واحد\s+لرابط\s+الدعوة", re.I)
SECRET_LITERAL = re.compile(
    r"(invite[_\-]?(?:secret|token|code|key))\s*[:=]\s*['\"]([^'\"]{4,})['\"]",
    re.I)
PLACEHOLDER = re.compile(r"^\$\{|^<|placeholder|example|changeme|redacted|xxx", re.I)


def check_text(text):
    codes = []
    if not TOPIC.search(text):
        return codes
    if ACCEPTED_BAD.search(text):
        codes.append("EXPIRED_OR_USED_INVITE_ACCEPTED")
    if REUSE_BAD.search(text):
        codes.append("INVITE_REUSE_ALLOWED")
    if not EXPIRY.search(text):
        codes.append("MISSING_INVITE_EXPIRY")
    if not SINGLE_USE.search(text):
        codes.append("MISSING_INVITE_SINGLE_USE")
    for m in SECRET_LITERAL.finditer(text):
        if not PLACEHOLDER.search(m.group(2).strip()):
            codes.append("INVITE_SECRET_LITERAL")
            break
    return codes


def main(argv):
    if not argv:
        print(json.dumps({"error": "usage: invite_link_expiry_guard.py <file>..."}))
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
