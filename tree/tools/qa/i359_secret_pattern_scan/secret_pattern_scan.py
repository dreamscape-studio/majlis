#!/usr/bin/env python3
"""Scan delivery text files for obvious secret patterns. Never prints a full match."""
import argparse, re, sys
from pathlib import Path

PATTERNS = [
    ("private_key_header", re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH |PGP )?PRIVATE KEY-----")),
    ("aws_access_key_id", re.compile(r"\b(?:AKIA|ASIA)[0-9A-Z]{16}\b")),
    ("github_token", re.compile(r"\b(?:gh[pousr]_[A-Za-z0-9]{36,}|github_pat_[A-Za-z0-9_]{20,})\b")),
    ("slack_token", re.compile(r"\bxox[baprs]-[A-Za-z0-9-]{10,}\b")),
    ("bearer_token", re.compile(r"(?i)\bBearer\s+([A-Za-z0-9._\-]{16,})")),
    ("generic_secret_assignment", re.compile(r"(?i)\b(?:api[_-]?key|secret|password|passwd|token)\s*[:=]\s*['\"]([^'\"]{8,})['\"]")),
]
PLACEHOLDERS = ("example", "dummy", "placeholder", "changeme", "your-", "xxxx", "redacted", "<", "${")

def is_placeholder(value):
    v = value.lower()
    return any(p in v for p in PLACEHOLDERS)

def redact(value):
    return (value[:2] + "***") if len(value) > 2 else "***"

def scan_text(text, name):
    findings = []
    for lineno, line in enumerate(text.splitlines(), 1):
        for kind, rx in PATTERNS:
            for m in rx.finditer(line):
                value = m.group(1) if m.groups() else m.group(0)
                # Generic assignments with obvious placeholders are not findings;
                # provider-shaped tokens always are, even in samples.
                if kind == "generic_secret_assignment" and is_placeholder(value):
                    continue
                findings.append((name, lineno, kind, redact(value)))
    return findings

def collect(paths):
    files = []
    for p in paths:
        path = Path(p)
        if path.is_dir():
            files.extend(sorted(x for x in path.rglob("*") if x.is_file()))
        elif path.is_file():
            files.append(path)
        else:
            raise FileNotFoundError(str(path))
    return files

def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("paths", nargs="+", help="text files or directories to scan")
    args = ap.parse_args(argv)
    try:
        files = collect(args.paths)
    except FileNotFoundError as e:
        print(f"ERROR: not found: {e}", file=sys.stderr); return 2
    if not files:
        print("ERROR: no files to scan", file=sys.stderr); return 2
    findings = []
    for f in files:
        try:
            text = f.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError) as e:
            print(f"ERROR: cannot read as UTF-8 text: {f}: {e}", file=sys.stderr); return 2
        findings.extend(scan_text(text, str(f)))
    for name, lineno, kind, red in findings:
        print(f"{name}:{lineno}: {kind}: {red}")
    print(f"scanned={len(files)} findings={len(findings)}")
    return 1 if findings else 0

if __name__ == "__main__":
    raise SystemExit(main())
