#!/usr/bin/env python3
"""I-476 — THIRD-PARTY-LICENCES.md vs declared dependencies guard.

Pure stdlib, no network. Fail-closed: an unreadable register, no
declared dependencies, or an unparsable dependency file is an error
(exit 2), never a silent pass.

Register format (either or both):
  Markdown table rows:  | name | licence | ... |
  Bullet lines:         - name — licence   (also ``- name: licence``)
Header/separator table rows are ignored. A licence cell must be a
recognised SPDX-style identifier (or ``LicenseRef-*``); empty,
``TBD``/``unknown``/``-`` is MISSING_LICENCE, anything else
unrecognised is UNKNOWN_LICENCE.

Declared dependencies are read from any of:
  pubspec.yaml   dependencies:/dev_dependencies: keys
                 (entries whose value is an ``sdk:`` mapping, and
                 ``flutter``/``flutter_test``, are SDK, not third party)
  package.json   dependencies/devDependencies keys
  requirements.txt  requirement names (extras/markers stripped)

Names are compared case-insensitively with ``-``/``_``/``.`` folded,
so ``Foo_Bar`` in the register matches ``foo-bar`` declared.

Findings (exit 1): UNREGISTERED_DEPENDENCY, STALE_REGISTER_ENTRY,
MISSING_LICENCE, UNKNOWN_LICENCE, DUPLICATE_REGISTER_ENTRY.
Exit 0: register and declared set agree. Exit 2: usage/input error.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

KNOWN_LICENCES = {
    "0bsd", "afl-3.0", "agpl-3.0", "agpl-3.0-only", "agpl-3.0-or-later",
    "apache-2.0", "artistic-2.0", "bsd-1-clause", "bsd-2-clause",
    "bsd-3-clause", "bsl-1.0", "cc-by-4.0", "cc-by-sa-4.0", "cc0-1.0",
    "cddl-1.0", "epl-1.0", "epl-2.0", "eupl-1.2", "gfdl-1.3", "gpl-2.0",
    "gpl-2.0-only", "gpl-2.0-or-later", "gpl-3.0", "gpl-3.0-only",
    "gpl-3.0-or-later", "isc", "lgpl-2.1", "lgpl-2.1-only",
    "lgpl-2.1-or-later", "lgpl-3.0", "lgpl-3.0-only",
    "lgpl-3.0-or-later", "mit", "mpl-2.0", "ms-pl", "ofl-1.1",
    "postgresql", "python-2.0", "unlicense", "wtfpl", "zlib",
}
MISSING_MARKERS = {"", "-", "—", "tbd", "todo", "unknown", "n/a", "none", "?"}
SDK_NAMES = {"flutter", "flutter-test", "flutter-web-plugins"}


def normalize(name: str) -> str:
    name = name.strip().strip("`'\"[]()").lower()
    return re.sub(r"[-_.]+", "-", name)


def parse_register(text: str) -> list[tuple[str, str]]:
    """Return (name, licence) pairs from table rows and bullet lines."""
    entries: list[tuple[str, str]] = []
    for raw in text.splitlines():
        line = raw.strip()
        if line.startswith("|") and line.endswith("|"):
            cells = [c.strip() for c in line.strip("|").split("|")]
            if len(cells) < 2 or not cells[0]:
                continue
            if set(cells[0]) <= {"-", ":", " "}:
                continue  # separator row
            if normalize(cells[0]) in {"name", "package", "dependency", "library"}:
                continue  # header row
            entries.append((cells[0], cells[1]))
        else:
            m = re.match(r"^[-*]\s+`?([^`—:]+?)`?\s*(?:—|:|\s-\s)\s*(.+?)\s*$", line)
            if m:
                entries.append((m.group(1).strip(), m.group(2).strip()))
    return entries


def parse_pubspec(text: str) -> set[str]:
    deps: set[str] = set()
    section = None
    current = None
    for raw in text.splitlines():
        if not raw.strip() or raw.lstrip().startswith("#"):
            continue
        indent = len(raw) - len(raw.lstrip(" "))
        stripped = raw.strip()
        if indent == 0:
            key = stripped.split(":", 1)[0].strip()
            section = key if key in {"dependencies", "dev_dependencies"} else None
            current = None
            continue
        if section is None:
            continue
        if indent == 2 and ":" in stripped:
            current = stripped.split(":", 1)[0].strip()
            value = stripped.split(":", 1)[1].strip()
            if normalize(current) not in SDK_NAMES and not value.startswith("sdk:"):
                deps.add(current)
        elif indent > 2 and current is not None and stripped.startswith("sdk:"):
            deps.discard(current)  # SDK dependency, not third party
    return deps


def parse_package_json(text: str) -> set[str]:
    data = json.loads(text)
    if not isinstance(data, dict):
        raise ValueError("package.json is not an object")
    deps: set[str] = set()
    for key in ("dependencies", "devDependencies"):
        block = data.get(key) or {}
        if not isinstance(block, dict):
            raise ValueError(f"package.json {key} is not an object")
        deps.update(str(k) for k in block)
    return deps


def parse_requirements(text: str) -> set[str]:
    deps: set[str] = set()
    for raw in text.splitlines():
        line = raw.split("#", 1)[0].strip()
        if not line or line.startswith("-"):
            continue
        m = re.match(r"^([A-Za-z0-9][A-Za-z0-9._-]*)", line)
        if m:
            deps.add(m.group(1))
    return deps


PARSERS = {
    "pubspec.yaml": parse_pubspec,
    "pubspec.yml": parse_pubspec,
    "package.json": parse_package_json,
    "requirements.txt": parse_requirements,
}


def check(register_text: str, declared: set[str]) -> list[dict]:
    findings: list[dict] = []
    entries = parse_register(register_text)
    seen: dict[str, str] = {}
    for name, licence in entries:
        key = normalize(name)
        if key in seen:
            findings.append({"code": "DUPLICATE_REGISTER_ENTRY", "name": name})
            continue
        seen[key] = licence
        lic = licence.strip().strip("`").strip()
        if lic.lower() in MISSING_MARKERS:
            findings.append({"code": "MISSING_LICENCE", "name": name})
        elif lic.lower() not in KNOWN_LICENCES and not lic.lower().startswith("licenseref-"):
            # Compound SPDX expressions: every part must be known.
            parts = re.split(r"\s+(?:AND|OR|WITH)\s+|[()]", lic)
            parts = [p.strip() for p in parts if p.strip()]
            if not parts or any(
                p.lower() not in KNOWN_LICENCES
                and not p.lower().startswith("licenseref-")
                for p in parts
            ):
                findings.append(
                    {"code": "UNKNOWN_LICENCE", "name": name, "licence": lic}
                )
    declared_norm = {normalize(d): d for d in declared}
    for key, original in sorted(declared_norm.items()):
        if key not in seen:
            findings.append({"code": "UNREGISTERED_DEPENDENCY", "name": original})
    for key in sorted(seen):
        if key not in declared_norm:
            findings.append({"code": "STALE_REGISTER_ENTRY", "name": key})
    return findings


def main(argv: list[str]) -> int:
    if len(argv) < 3:
        print(json.dumps({"ok": False, "error": "usage: licence_register_guard.py "
                          "THIRD-PARTY-LICENCES.md DEP_FILE [DEP_FILE ...]"}))
        return 2
    register_path = Path(argv[1])
    try:
        register_text = register_path.read_text(encoding="utf-8")
    except OSError as exc:
        print(json.dumps({"ok": False, "error": f"register unreadable: {exc}"}))
        return 2
    declared: set[str] = set()
    for arg in argv[2:]:
        path = Path(arg)
        parser = PARSERS.get(path.name)
        if parser is None:
            print(json.dumps({"ok": False, "error": f"unsupported dependency file: {arg}"}))
            return 2
        try:
            declared |= parser(path.read_text(encoding="utf-8"))
        except (OSError, ValueError) as exc:
            print(json.dumps({"ok": False, "error": f"{arg}: {exc}"}))
            return 2
    if not declared:
        print(json.dumps({"ok": False, "error": "no declared dependencies found"}))
        return 2
    findings = check(register_text, declared)
    print(json.dumps({
        "ok": not findings,
        "declared": sorted(declared),
        "findings": findings,
    }, ensure_ascii=False, sort_keys=True))
    return 0 if not findings else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
