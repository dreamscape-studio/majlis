#!/usr/bin/env python3
"""I-408 relay-setup contract guard (read-only, Python stdlib only).

Contract checked for every input file (a relay setup config or code/text
snippet that sets a relay up):

1. https only: at least one relay URL must be present and every URL in the
   file must use the ``https`` scheme with a host. ``http``, ``ws`` and
   ``wss`` are rejected, as are URLs carrying userinfo credentials or a
   secret-looking query parameter.
2. No secret in code: literal secret assignments (api_key / secret /
   password / token / private_key / client_secret / access_key), literal
   ``Authorization: Bearer ...`` values and PEM private-key blocks are
   rejected. Environment lookups and obvious placeholders are allowed.
3. Fail closed without permission: an explicit permission marker must be
   present and true -- ``"permission_granted": true``,
   ``"permission": {"granted": true}`` in JSON, or
   ``relay_permission_granted = True`` in code. Missing permission is a
   violation, and an explicit false is reported as denied. The guard never
   assumes permission.

Exit codes: 0 = clean, 1 = contract violations, 2 = usage / IO / parse
error. Output is JSON and never echoes a matched secret value.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path
from urllib.parse import parse_qsl, urlsplit

URL_RE = re.compile(r"\b([A-Za-z][A-Za-z0-9+.-]*)://([^\s\"'<>)\]}]+)")
SECRET_ASSIGN_RE = re.compile(
    r"(?i)[\"']?\b(api[_-]?key|client[_-]?secret|access[_-]?key|private[_-]?key|"
    r"secret|password|passwd|token)\b[\"']?\s*[:=]\s*([\"'])([^\"']+)\2"
)
BEARER_RE = re.compile(r"(?i)\bauthorization\b\s*[:=]\s*[\"']?\s*bearer\s+([^\s\"']+)")
PEM_RE = re.compile(r"-----BEGIN (?:[A-Z ]+ )?PRIVATE KEY-----")
PERMISSION_CODE_RE = re.compile(
    r"(?i)\brelay_permission_granted\b\s*=\s*(True|False|true|false)\b"
)
PLACEHOLDERS = {"", "redacted", "placeholder", "changeme", "example", "xxx", "***"}
SECRET_QUERY_KEYS = {"token", "api_key", "apikey", "secret", "password", "key", "auth"}


def _is_placeholder(value: str) -> bool:
    v = value.strip().lower()
    return (
        v in PLACEHOLDERS
        or (v.startswith("<") and v.endswith(">"))
        or v.startswith("${")
        or v.startswith("env:")
        or v.startswith("os.environ")
    )


def _permission_from_json(data) -> bool | None:
    """True/False if an explicit marker exists anywhere, else None."""
    found: bool | None = None
    stack = [data]
    while stack:
        node = stack.pop()
        if isinstance(node, dict):
            for key, value in node.items():
                lk = str(key).lower()
                if lk == "permission_granted" and isinstance(value, bool):
                    found = value if found is not False else found
                elif lk == "permission" and isinstance(value, dict):
                    granted = value.get("granted")
                    if isinstance(granted, bool):
                        found = granted if found is not False else found
                stack.append(value)
        elif isinstance(node, list):
            stack.extend(node)
    return found


def check_text(name: str, text: str) -> list[dict]:
    violations: list[dict] = []

    def add(code: str, detail: str) -> None:
        violations.append({"file": name, "code": code, "detail": detail})

    # 1. https only.
    urls = list(URL_RE.finditer(text))
    if not urls:
        add("MISSING_RELAY_URL", "no relay URL found; failing closed")
    for match in urls:
        scheme, rest = match.group(1).lower(), match.group(2)
        raw = f"{scheme}://{rest}"
        if scheme != "https":
            add("INSECURE_SCHEME", f"URL scheme is {scheme!r}, https required")
            continue
        parts = urlsplit(raw)
        if not parts.hostname:
            add("INVALID_URL", "https URL has no host")
        if parts.username or parts.password:
            add("URL_CREDENTIALS", "URL carries userinfo credentials")
        for qkey, _ in parse_qsl(parts.query):
            if qkey.lower() in SECRET_QUERY_KEYS:
                add("SECRET_IN_URL_QUERY", f"query parameter {qkey!r} looks secret")

    # 2. No secret in code (never echo the value).
    for match in SECRET_ASSIGN_RE.finditer(text):
        if not _is_placeholder(match.group(3)):
            add("SECRET_IN_CODE", f"literal value assigned to {match.group(1)!r}")
    for match in BEARER_RE.finditer(text):
        if not _is_placeholder(match.group(1)):
            add("SECRET_IN_CODE", "literal bearer token in Authorization value")
    if PEM_RE.search(text):
        add("SECRET_IN_CODE", "PEM private-key block present")

    # 3. Fail closed without explicit permission.
    permission: bool | None = None
    if name.lower().endswith(".json"):
        permission = _permission_from_json(json.loads(text))
    code_match = PERMISSION_CODE_RE.search(text)
    if code_match:
        code_permission = code_match.group(1).lower() == "true"
        permission = code_permission if permission is not False else permission
    if permission is None:
        add("PERMISSION_MISSING", "no explicit permission marker; failing closed")
    elif permission is False:
        add("PERMISSION_DENIED", "permission marker is explicitly false")

    return violations


def main(argv: list[str]) -> int:
    if not argv:
        print(json.dumps({"error": "usage: relay_setup_guard.py <file> [...]"}))
        return 2
    all_violations: list[dict] = []
    for arg in argv:
        path = Path(arg)
        try:
            text = path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError) as exc:
            print(json.dumps({"error": f"cannot read {arg}: {exc.__class__.__name__}"}))
            return 2
        if not text.strip():
            print(json.dumps({"error": f"empty file: {arg}"}))
            return 2
        try:
            all_violations.extend(check_text(arg, text))
        except json.JSONDecodeError:
            print(json.dumps({"error": f"invalid JSON: {arg}"}))
            return 2
    print(json.dumps(
        {"ok": not all_violations, "violations": all_violations},
        ensure_ascii=False, indent=2,
    ))
    return 0 if not all_violations else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
