#!/usr/bin/env python3
"""Majlis l10n unused/missing key gate (unused-key audit 2026-12-31).

Every key in the template catalog (app_en.arb) must be referenced from
app Dart code, and every AppLocalizations member referenced from app
Dart code must exist in the catalog. Generated localizations are the
definition, never usage, so lib/l10n/generated/ is excluded.

A receiver counts as AppLocalizations-typed only when the same file
declares it so: `final x = AppLocalizations.of(...)`, a parameter or
field typed `AppLocalizations x`, or a direct
`AppLocalizations.of(...).key` chain. That keeps look-alike receivers
(e.g. KnowledgeStrings `strings.loading`) from masking a dead key.
`localeName` is a generated non-key member and is allowed.

Usage: check_unused_keys.py [arb-dir] [lib-dir]
Defaults: app/lib/l10n/arb and app/lib (relative to the tree root).
Exit code 0 = pass, 1 = unused/missing keys, 2 = usage/IO error.
Standard library only.
"""
import json
import re
import sys
from pathlib import Path

NON_KEY_MEMBERS = {"localeName"}
IDENT = r"[A-Za-z_][A-Za-z0-9_]*"


def catalog_keys(arb_dir):
    template = Path(arb_dir) / "app_en.arb"
    data = json.loads(template.read_text(encoding="utf-8"))
    return [key for key in data if not key.startswith("@")]


def receivers_in(text):
    names = set()
    # final l10n = AppLocalizations.of(context); / var strings = ...
    names.update(re.findall(
        r"\b(?:final|var)\s+(" + IDENT + r")\s*=\s*AppLocalizations\.of\(",
        text))
    # AppLocalizations l10n (parameter or field declaration)
    names.update(re.findall(r"\bAppLocalizations\s+(" + IDENT + r")\b", text))
    return names


def referenced_members(lib_dir):
    refs = {}  # member -> set of files
    lib = Path(lib_dir)
    for path in sorted(lib.rglob("*.dart")):
        if "generated" in path.parts:
            continue
        text = path.read_text(encoding="utf-8", errors="ignore")
        members = set(re.findall(
            r"AppLocalizations\.of\([^)]*\)\.(" + IDENT + r")", text))
        for name in receivers_in(text):
            members.update(re.findall(
                r"\b" + re.escape(name) + r"\.(" + IDENT + r")", text))
        for member in members:
            refs.setdefault(member, set()).add(str(path))
    return refs


def check(arb_dir, lib_dir):
    keys = catalog_keys(arb_dir)
    refs = referenced_members(lib_dir)
    unused = [key for key in keys if key not in refs]
    missing = {member: sorted(files) for member, files in refs.items()
               if member not in keys and member not in NON_KEY_MEMBERS}
    return keys, unused, missing


def main(argv):
    arb_dir = argv[1] if len(argv) > 1 else "app/lib/l10n/arb"
    lib_dir = argv[2] if len(argv) > 2 else "app/lib"
    if len(argv) > 3:
        print(__doc__)
        return 2
    try:
        keys, unused, missing = check(arb_dir, lib_dir)
    except (OSError, json.JSONDecodeError) as exc:
        print(f"ERROR: {exc}")
        return 2
    for key in unused:
        print(f"UNUSED key '{key}': in catalog, never referenced in {lib_dir}")
    for member, files in sorted(missing.items()):
        print(f"MISSING key '{member}': referenced in {', '.join(files)}, "
              "not in catalog")
    if unused or missing:
        print(f"FAIL: {len(keys)} keys, {len(unused)} unused, "
              f"{len(missing)} referenced-but-missing")
        return 1
    print(f"PASS: {len(keys)}/{len(keys)} keys referenced, "
          "0 referenced-but-missing")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
