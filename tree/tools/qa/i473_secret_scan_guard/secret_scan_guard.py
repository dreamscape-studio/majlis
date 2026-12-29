#!/usr/bin/env python3
"""I-473 QA guard: scan a tree for hardcoded secret-shaped strings.

Read-only, stdlib only. Findings print only ``path:line: CODE``; the matched
value is never printed, so the report itself cannot leak a secret.
Exit codes: 0 clean, 1 findings, 2 usage / unreadable root (fail closed).
"""
from __future__ import annotations

import os
import re
import sys
from pathlib import Path

MAX_FILE_BYTES = 1_000_000
SKIP_DIRS = {".git", "__pycache__", "node_modules", ".venv", "venv", ".dart_tool", "build"}

# Specific provider shapes. These fire regardless of surrounding words: a
# real key pasted next to the word "example" is still a real key.
PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    ("PRIVATE_KEY_HEADER", re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH |PGP )?PRIVATE KEY-----")),
    ("AWS_ACCESS_KEY_ID", re.compile(r"\b(?:AKIA|ASIA)[0-9A-Z]{16}\b")),
    ("GITHUB_TOKEN", re.compile(r"\b(?:gh[pousr]_[A-Za-z0-9]{36,}|github_pat_[A-Za-z0-9_]{40,})\b")),
    ("SLACK_TOKEN", re.compile(r"\bxox[baprs]-[A-Za-z0-9-]{10,}\b")),
    ("GOOGLE_API_KEY", re.compile(r"\bAIza[0-9A-Za-z_-]{35}\b")),
    ("OPENAI_STYLE_KEY", re.compile(r"\bsk-(?:proj-)?[A-Za-z0-9_-]{20,}\b")),
    ("JWT", re.compile(r"\beyJ[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}\b")),
    ("BEARER_TOKEN", re.compile(r"(?i)\bBearer\s+[A-Za-z0-9._~+/=-]{16,}")),
    ("URL_CREDENTIAL", re.compile(r"://[^/\s:@]+:[^/\s:@]{4,}@")),
]

GENERIC = re.compile(
    r"(?i)\b(?:api[_-]?key|secret(?:[_-]?key)?|password|passwd|access[_-]?token|"
    r"auth[_-]?token|private[_-]?key|client[_-]?secret)\b\s*[:=]\s*"
    r"(?P<q>['\"])(?P<value>[^'\"]{8,})(?P=q)"
)

# A generic assignment is not a finding when the value is an obvious
# placeholder or a reference to configuration, not a literal secret.
PLACEHOLDER = re.compile(
    r"(?i)(your[_-]|placeholder|change[_-]?me|replace[_-]?me|example\.|"
    r"^\$\{|^\$\(|^<[^>]+>$|^x{4,}$|^\*{4,}$|^\.{3,}$|^(?:none|null|todo|tbd)$)"
)
ENV_REF = re.compile(r"(?i)(environ|getenv|process\.env|String\.fromEnvironment|dotenv)")


def scan_line(line: str) -> list[str]:
    codes = [code for code, pattern in PATTERNS if pattern.search(line)]
    match = GENERIC.search(line)
    if match and not ENV_REF.search(line):
        value = match.group("value")
        if not PLACEHOLDER.search(value):
            codes.append("HARDCODED_SECRET_ASSIGNMENT")
    return codes


def iter_files(root: Path):
    if root.is_file():
        yield root
        return
    for dirpath, dirnames, filenames in os.walk(root, followlinks=False):
        dirnames[:] = sorted(d for d in dirnames if d not in SKIP_DIRS)
        for name in sorted(filenames):
            yield Path(dirpath) / name


def scan(root: Path) -> tuple[list[str], int, int]:
    findings: list[str] = []
    scanned = skipped = 0
    for path in iter_files(root):
        if path.is_symlink():
            skipped += 1
            continue
        try:
            if path.stat().st_size > MAX_FILE_BYTES:
                skipped += 1
                continue
            raw = path.read_bytes()
        except OSError:
            findings.append(f"{path}:0: UNREADABLE_FILE")
            continue
        if b"\x00" in raw[:8192]:
            skipped += 1
            continue
        scanned += 1
        text = raw.decode("utf-8", errors="replace")
        for number, line in enumerate(text.splitlines(), 1):
            for code in scan_line(line):
                findings.append(f"{path}:{number}: {code}")
    return findings, scanned, skipped


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print("usage: secret_scan_guard.py <file-or-directory>", file=sys.stderr)
        return 2
    root = Path(argv[1])
    if not root.exists():
        print(f"{root}:0: INPUT_UNREADABLE", file=sys.stderr)
        return 2
    findings, scanned, skipped = scan(root)
    for finding in findings:
        print(finding)
    print(f"scanned={scanned} skipped={skipped} findings={len(findings)}")
    return 1 if findings else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
