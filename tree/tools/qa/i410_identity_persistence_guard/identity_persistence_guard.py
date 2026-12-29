#!/usr/bin/env python3
"""I-410 guard: no identity-persistence claim without proven secure
storage, and no key/secret in plaintext. Read-only, stdlib only.

A persistence claim (e.g. "identity persists across restarts",
"persistent identity", Arabic equivalents) is accepted only when the
same file carries a non-empty `secure-storage-evidence:` line naming
the proof (keychain/keystore/secure enclave/DPAPI/verified store).
Literal key/secret/token/password assignments and PEM private-key
headers are findings; environment references and placeholders are not.
Output is codes only: input text and secret values are never echoed.
Exit 0 clean, 1 findings, 2 unreadable/empty/non-UTF-8/no-args
(fail closed); in a batch 2 dominates 1.
"""
import json
import re
import sys
from pathlib import Path

CLAIM = re.compile(
    r"(identity\s+(persists|persistence|is\s+persistent|survives\s+restarts?)"
    r"|persistent\s+identity|identity\s+continuity|same\s+identity\s+across"
    r"|استمرارية\s+الهوية|هوية\s+مستمرة|الهوية\s+تستمر|نفس\s+الهوية\s+عبر)",
    re.IGNORECASE,
)
EVIDENCE = re.compile(r"secure-storage-evidence\s*:\s*\S+", re.IGNORECASE)
PEM = re.compile(r"-----BEGIN\s+(?:[A-Z]+\s+)?PRIVATE\s+KEY-----")
ASSIGN = re.compile(
    r"(?i)\b(private[_-]?key|api[_-]?key|secret|token|password|passwd)\b"
    r"\s*[:=]\s*[\"']?(\$\{[^}]+\}|[^\s\"',}]+)"
)
SAFE_VALUE = re.compile(
    r"^(\$\{.*\}|<.*>|REDACTED|CHANGE_ME|placeholder|example|"
    r"os\.environ.*|getenv.*|env:.*|vault:.*|keychain:.*|keystore:.*)$",
    re.IGNORECASE,
)


def check_text(text):
    codes = []
    if CLAIM.search(text) and not EVIDENCE.search(text):
        codes.append("IDENTITY_PERSISTENCE_WITHOUT_SECURE_STORAGE")
    if PEM.search(text):
        codes.append("PLAINTEXT_PRIVATE_KEY")
    for m in ASSIGN.finditer(text):
        if not SAFE_VALUE.match(m.group(2)):
            codes.append("PLAINTEXT_KEY")
            break
    return codes


def check_file(path):
    try:
        raw = Path(path).read_bytes()
    except OSError:
        return {"file": str(path), "violations": ["UNREADABLE"]}, 2
    if not raw.strip():
        return {"file": str(path), "violations": ["EMPTY_FILE"]}, 2
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError:
        return {"file": str(path), "violations": ["NON_UTF8"]}, 2
    codes = check_text(text)
    return {"file": str(path), "violations": codes}, (1 if codes else 0)


def main(argv):
    if not argv:
        print(json.dumps({"violations": ["NO_INPUT"]}))
        return 2
    worst = 0
    for path in argv:
        result, code = check_file(path)
        print(json.dumps(result, ensure_ascii=False))
        worst = max(worst, code)
    return worst


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
