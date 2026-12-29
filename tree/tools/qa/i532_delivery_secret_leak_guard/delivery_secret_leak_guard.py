#!/usr/bin/env python3
"""Guard: flag secret-like values leaked into delivery texts/manifests.

Synthetic patterns only. Findings never echo the suspected value.
Exit 0 clean, 1 findings, 2 usage/absent/unreadable.
A bare SHA-256 (or other labelled hash) alone is not a finding.
A safe reference to a secret's existence/storage, without its value,
is not a finding.
"""
import re
import sys
from pathlib import Path

# Values that are references/placeholders, not leaked secrets.
SAFE_VALUE = re.compile(
    r"""^(?:
        \[?redacted\]?|\[?hidden\]?|\[?omitted\]?|none|null|nil|missing|
        required|unknown|not[-_ ]?set|not[-_ ]?provided|n/?a|tbd|todo|
        x{3,}|\*{3,}|\.{3,}|<[^>]*>|\$\{[^}]*\}|\$[A-Z_][A-Z0-9_]*|
        your[-_ ].*|example.*|placeholder.*|changeme|dummy|fake|synthetic|
        stored\b.*|in\b.*|kept\b.*|held\b.*|via\b.*|from\b.*|
        محذوف|مخفي|غير\s+موجود|لا\s+يوجد|محفوظ.*|في\s+.*|دون\s+.*
    )$""",
    re.IGNORECASE | re.VERBOSE,
)

LABEL = (
    r"(?:api[_-]?key|access[_-]?token|auth[_-]?token|refresh[_-]?token|"
    r"client[_-]?secret|secret[_-]?key|private[_-]?key|password|passwd|pwd|"
    r"secret|token|credentials?|بيانات\s*الاعتماد|كلمة\s*(?:السر|المرور)|المفتاح|مفتاح\s*الوصول|"
    r"رمز\s*الوصول|الرمز\s*السري)"
)
# label [: =] value   (value: quoted, backticked, or bare token)
# Markup may close after the separator too: **secret:** value,
# **كلمة المرور:** value, __secret:__ value. Consume closing
# bold/italic/quote marks on both sides of [:=] before the value.
LABELLED = re.compile(
    r"(?i)[\"'`*_#\s]*" + LABEL + r"[\"'`*_]*\s*[:=]\s*[\"'`*_]*\s*"
    r"(?:\"([^\"]{4,})\"|'([^']{4,})'|`([^`]{4,})`|([^\s,;\)\]]{4,}))"
)
# ENV style: SOMETHING_KEY= / SOMETHING_TOKEN= / SOMETHING_SECRET= / _PASSWORD=
ENV_LABELLED = re.compile(
    r"(?i)\b[A-Z][A-Z0-9_]*(?:_KEY|_TOKEN|_SECRET|_PASSWORD|_PASSWD)\s*=\s*"
    r"(?:\"([^\"]{4,})\"|'([^']{4,})'|`([^`]{4,})`|([^\s,;\)\]]{4,}))"
)

PATTERNS = [
    ("private-key-header", re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----")),
    ("bearer-token", re.compile(r"(?i)\bBearer\s+[A-Za-z0-9._\-]{16,}")),
    ("basic-auth", re.compile(r"(?i)\bAuthorization\s*:\s*Basic\s+[A-Za-z0-9+/=]{8,}")),
    ("known-prefix", re.compile(
        r"\b(?:sk-(?:live|test|proj)-[A-Za-z0-9_\-]{8,}|sk-[A-Za-z0-9]{20,}|"
        r"ghp_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}|"
        r"xox[baprs]-[A-Za-z0-9\-]{10,}|AKIA[0-9A-Z]{16}|AIza[A-Za-z0-9_\-]{20,}|"
        r"(?:sk|rk)_live_[A-Za-z0-9]{16,}|glpat-[A-Za-z0-9_\-]{16,})")),
    ("jwt", re.compile(r"\beyJ[A-Za-z0-9_\-]{8,}\.[A-Za-z0-9_\-]{8,}\.[A-Za-z0-9_\-]{8,}")),
    ("url-embedded-password",
     re.compile(r"\b[a-z][a-z0-9+.\-]*://[^\s/:@]+:[^\s/@]{4,}@[^\s/]+")),
]


def _value(match):
    for g in match.groups():
        if g:
            return g.strip().strip(".,")
    return ""


def _is_safe(value):
    v = value.strip().strip("`*_\"'")
    if SAFE_VALUE.match(v):
        return True
    # A bare hash value under a hash-like context is handled by not
    # labelling it secret at all; under a secret label it still flags.
    return False


def check_text(text):
    """Return list of (line_number, kind) findings; never the value."""
    findings = []
    for lineno, line in enumerate(text.splitlines(), 1):
        for kind, pat in PATTERNS:
            if pat.search(line):
                # Placeholder bearer/basic values are safe references.
                m = pat.search(line)
                tail = m.group(0)
                if re.search(r"(?i)(redacted|placeholder|<[^>]*>|\$\{)", tail):
                    continue
                findings.append((lineno, kind))
        for pat, kind in ((LABELLED, "labelled-secret"),
                          (ENV_LABELLED, "labelled-secret")):
            for m in pat.finditer(line):
                v = _value(m)
                if v and not _is_safe(v):
                    findings.append((lineno, kind))
                    break
    # Deduplicate same line+kind, keep order.
    seen, out = set(), []
    for f in findings:
        if f not in seen:
            seen.add(f)
            out.append(f)
    return out


def main(argv):
    if len(argv) < 2:
        print("usage: delivery_secret_leak_guard.py FILE...", file=sys.stderr)
        return 2
    status = 0
    for name in argv[1:]:
        p = Path(name)
        if not p.is_file():
            print(f"{name}: absent/unreadable", file=sys.stderr)
            return 2
        try:
            text = p.read_text(encoding="utf-8", errors="strict")
        except (OSError, UnicodeDecodeError) as exc:
            print(f"{name}: unreadable ({exc.__class__.__name__})", file=sys.stderr)
            return 2
        for lineno, kind in check_text(text):
            # Never echo the suspected value.
            print(f"{name}:{lineno}: secret-leak {kind} (value withheld)")
            status = 1
    return status


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
