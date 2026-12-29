#!/usr/bin/env python3
"""Majlis l10n coverage checker (I-03).

Validates ARB catalogs in a directory:
- exactly the 14 supported locales are present, no unknown locale files;
- all 14 locales are complete (slice 2 added fr/es/de/pt, slice 3
  added it/ru/tr/fa, slice 4 added ur/hi/zh/ja): identical key sets,
  no empty values, identical {placeholder} sets per key;
- scaffold rules remain in the checker for any future locale added to
  SUPPORTED without COMPLETE: translated keys must exist in en, be
  non-empty, and keep the same placeholders; missing keys fall back
  to en and are reported as coverage, not errors;
- every catalog's @@locale must match its file name, and every scaffold
  must declare @@x-fallback: en (complete catalogs must not declare a
  fallback other than en);
- duplicate JSON keys in any catalog are errors;
- slice 5: placeholder metadata consistency -- every locale's @key
  metadata must declare exactly the base (en) placeholders for that key
  with the same types, and no placeholders where en has none;
- slice 5: ICU plural consistency -- where en is a plural, every locale
  must be a plural on the same argument with =0, =1 and other branches,
  no duplicate or unknown selectors, no empty branch bodies, and the
  other branch must use {arg}; where en is not a plural/select, no
  locale may introduce one; braces must balance in every value;
- slice 6: CLDR cardinal completeness -- every locale must carry all of
  its CLDR cardinal categories as named branches (CLDR_CATEGORIES
  below; explicit =N branches are extra and do not substitute for a
  named category), and a named category that is not a CLDR cardinal
  category of that locale is an error.

Exit code 0 = pass, 1 = validation errors, 2 = usage/IO error.
Standard library only.
"""
import json
import re
import sys
from pathlib import Path

SUPPORTED = ["ar", "en", "fr", "es", "de", "pt", "it", "ru", "tr",
             "fa", "ur", "hi", "zh", "ja"]
COMPLETE = ["ar", "en", "fr", "es", "de", "pt", "it", "ru", "tr",
            "fa", "ur", "hi", "zh", "ja"]
FALLBACK = "en"
# Placeholder names are ASCII identifiers; ICU plural branches like
# =2{...} must not be read as placeholders.
PLACEHOLDER = re.compile(r"\{([A-Za-z_][A-Za-z0-9_]*)\}")
PLURAL_ARG = re.compile(r"\{([A-Za-z_][A-Za-z0-9_]*)\s*,\s*plural\b")


def load_arb(path, errors):
    objects = []

    def hook(items):
        objects.append(items)
        return dict(items)

    try:
        data = json.loads(path.read_text(encoding="utf-8"),
                          object_pairs_hook=hook)
    except (OSError, json.JSONDecodeError) as exc:
        errors.append(f"{path.name}: unreadable ({exc})")
        return {}, {}, {}
    # object_pairs_hook fires for nested @key metadata too; the top-level
    # object is the last one built, and only its keys can duplicate.
    seen, dupes = set(), set()
    for key, _ in (objects[-1] if objects else []):
        if key in seen:
            dupes.add(key)
        seen.add(key)
    for key in sorted(dupes):
        errors.append(f"{path.name}: duplicate key {key!r}")
    messages = {k: v for k, v in data.items() if not k.startswith("@")}
    meta = {k: v for k, v in data.items() if k.startswith("@@")}
    key_meta = {k[1:]: v for k, v in data.items()
                if k.startswith("@") and not k.startswith("@@")}
    return messages, meta, key_meta


def placeholders(value):
    if not isinstance(value, str):
        return set()
    return set(PLACEHOLDER.findall(value)) | set(PLURAL_ARG.findall(value))

PLURAL_SELECTORS = {"zero", "one", "two", "few", "many", "other"}
REQUIRED_PLURAL = {"=0", "=1", "other"}
# CLDR cardinal plural categories per supported locale (slice 6).
# ar uses all six; ru one/few/many/other; fr/es/pt/it one/many/other
# (many = exact millions); en/de/tr/fa/ur/hi one/other; zh/ja other.
CLDR_CATEGORIES = {
    "ar": {"zero", "one", "two", "few", "many", "other"},
    "en": {"one", "other"},
    "fr": {"one", "many", "other"},
    "es": {"one", "many", "other"},
    "de": {"one", "other"},
    "pt": {"one", "many", "other"},
    "it": {"one", "many", "other"},
    "ru": {"one", "few", "many", "other"},
    "tr": {"one", "other"},
    "fa": {"one", "other"},
    "ur": {"one", "other"},
    "hi": {"one", "other"},
    "zh": {"other"},
    "ja": {"other"},
}
FORMAT_ARG = re.compile(r"\{([A-Za-z_][A-Za-z0-9_]*)\s*,\s*(plural|select)\b")


def braces_balanced(value):
    depth = 0
    for ch in value:
        if ch == "{":
            depth += 1
        elif ch == "}":
            depth -= 1
            if depth < 0:
                return False
    return depth == 0


def parse_plural(value):
    """Return (arg, [(selector, body), ...]) or None if not a plural.

    A value that mentions a plural but does not parse returns
    (arg_or_None, None) so the caller can report it as malformed.
    """
    match = PLURAL_ARG.search(value)
    if not match:
        return None
    arg = match.group(1)
    head = re.match(r"\s*\{" + re.escape(arg) + r"\s*,\s*plural\s*,",
                    value)
    if not head:
        return arg, None
    rest = value[head.end():].rstrip()
    if not rest.endswith("}"):
        return arg, None
    rest = rest[:-1]
    branches, pos = [], 0
    while pos < len(rest):
        while pos < len(rest) and rest[pos].isspace():
            pos += 1
        if pos >= len(rest):
            break
        sel = re.match(r"(=\d+|[A-Za-z]+)\s*\{", rest[pos:])
        if not sel:
            return arg, None
        selector, pos = sel.group(1), pos + sel.end()
        depth, start = 1, pos
        while pos < len(rest) and depth:
            if rest[pos] == "{":
                depth += 1
            elif rest[pos] == "}":
                depth -= 1
            pos += 1
        if depth:
            return arg, None
        branches.append((selector, rest[start:pos - 1]))
    return arg, branches


def declared_placeholders(key_meta, key):
    """{name: type} from @key metadata, or None if absent/malformed."""
    entry = key_meta.get(key)
    if not isinstance(entry, dict):
        return None
    declared = entry.get("placeholders")
    if declared is None:
        return {}
    if not isinstance(declared, dict):
        return None
    return {name: (spec.get("type") if isinstance(spec, dict) else None)
            for name, spec in declared.items()}


def check_consistency(code, key, value, reference, key_meta, ref_meta,
                      errors):
    """Slice 5 placeholder-metadata and ICU plural rules for one key."""
    if not isinstance(value, str) or not value.strip():
        return  # emptiness is reported by the coverage rules
    if not braces_balanced(value):
        errors.append(f"{code}: unbalanced braces for {key!r}")
        return
    ref_declared = declared_placeholders(ref_meta, key)
    if code == FALLBACK and placeholders(value):
        # The base catalog must declare exactly the placeholders it uses.
        if not ref_declared or set(ref_declared) != placeholders(value):
            errors.append(
                f"{code}: placeholder metadata for {key!r} does not "
                f"match its own placeholders {sorted(placeholders(value))}")
    declared = declared_placeholders(key_meta, key)
    if placeholders(reference):
        if declared is None:
            errors.append(
                f"{code}: missing @key placeholder metadata for {key!r}")
        elif declared != ref_declared:
            errors.append(
                f"{code}: placeholder metadata for {key!r} "
                f"{sorted(declared.items())} != {FALLBACK} "
                f"{sorted((ref_declared or {}).items())}")
    elif declared:
        errors.append(
            f"{code}: placeholder metadata for {key!r} declared but "
            f"{FALLBACK} has no placeholders")
    ref_plural = parse_plural(reference) if isinstance(reference, str) else None
    if ref_plural is None:
        if FORMAT_ARG.search(value):
            errors.append(
                f"{code}: {key!r} introduces a plural/select format "
                f"absent from {FALLBACK}")
        return
    parsed = parse_plural(value)
    if parsed is None:
        errors.append(
            f"{code}: {key!r} is not an ICU plural like {FALLBACK}")
        return
    arg, branches = parsed
    if branches is None:
        errors.append(f"{code}: malformed ICU plural for {key!r}")
        return
    if arg != ref_plural[0]:
        errors.append(
            f"{code}: plural argument for {key!r} {arg!r} != "
            f"{ref_plural[0]!r}")
    selectors = [sel for sel, _ in branches]
    for sel in sorted(set(selectors)):
        if selectors.count(sel) > 1:
            errors.append(
                f"{code}: duplicate plural selector {sel!r} for {key!r}")
        if sel not in PLURAL_SELECTORS and not re.fullmatch(r"=\d+", sel):
            errors.append(
                f"{code}: unknown plural selector {sel!r} for {key!r}")
    for sel in sorted(REQUIRED_PLURAL - set(selectors)):
        errors.append(
            f"{code}: plural for {key!r} missing required {sel!r} branch")
    named = {sel for sel in selectors if sel in PLURAL_SELECTORS}
    allowed = CLDR_CATEGORIES.get(code, PLURAL_SELECTORS)
    for sel in sorted(allowed - named):
        errors.append(
            f"{code}: plural for {key!r} missing CLDR category "
            f"{sel!r} for locale {code!r}")
    for sel in sorted(named - allowed):
        errors.append(
            f"{code}: plural category {sel!r} for {key!r} is not a "
            f"CLDR cardinal category of locale {code!r}")
    for sel, body in branches:
        if not body.strip():
            errors.append(
                f"{code}: empty plural branch {sel!r} for {key!r}")
        extra = placeholders(body) - placeholders(reference)
        if extra:
            errors.append(
                f"{code}: plural branch {sel!r} for {key!r} uses "
                f"undeclared placeholders {sorted(extra)}")
        if sel == "other" and "{" + arg + "}" not in body:
            errors.append(
                f"{code}: plural 'other' branch for {key!r} must use "
                f"{{{arg}}}")


def check(arb_dir):
    errors, rows = [], []
    arb_dir = Path(arb_dir)
    files = {p.stem.removeprefix("app_"): p for p in arb_dir.glob("app_*.arb")}
    for code in sorted(set(files) - set(SUPPORTED)):
        errors.append(f"unknown locale file: {files[code].name}")
    catalogs, metas, key_metas = {}, {}, {}
    for code in SUPPORTED:
        if code not in files:
            errors.append(f"missing catalog: app_{code}.arb")
            catalogs[code], metas[code], key_metas[code] = {}, {}, {}
        else:
            catalogs[code], metas[code], key_metas[code] = load_arb(files[code], errors)
        declared = metas[code].get("@@locale")
        if code in files and declared != code:
            errors.append(
                f"{code}: @@locale {declared!r} does not match file name")
        fallback = metas[code].get("@@x-fallback")
        if code in COMPLETE:
            if fallback not in (None, FALLBACK):
                errors.append(f"{code}: @@x-fallback {fallback!r} != {FALLBACK!r}")
        elif code in files and fallback != FALLBACK:
            errors.append(
                f"{code}: scaffold @@x-fallback {fallback!r} != {FALLBACK!r}")

    reference = catalogs.get(FALLBACK, {})
    ref_keys = set(reference)
    for code in COMPLETE:
        keys = set(catalogs[code])
        for key in sorted(ref_keys - keys):
            errors.append(f"{code}: missing key {key!r}")
        for key in sorted(keys - ref_keys):
            errors.append(f"{code}: unknown key {key!r} not in {FALLBACK}")
        for key in sorted(keys & ref_keys):
            value = catalogs[code][key]
            if not isinstance(value, str) or not value.strip():
                errors.append(f"{code}: empty value for {key!r}")
            elif placeholders(value) != placeholders(reference[key]):
                errors.append(
                    f"{code}: placeholders for {key!r} "
                    f"{sorted(placeholders(value))} != "
                    f"{sorted(placeholders(reference[key]))}")
            check_consistency(code, key, value, reference[key],
                              key_metas[code], key_metas[FALLBACK], errors)

    for code in SUPPORTED:
        keys = set(catalogs[code])
        if code not in COMPLETE:
            for key in sorted(keys - ref_keys):
                errors.append(
                    f"{code}: unknown key {key!r} not in {FALLBACK}")
            for key in sorted(keys & ref_keys):
                value = catalogs[code][key]
                if not isinstance(value, str) or not value.strip():
                    errors.append(
                        f"{code}: empty scaffold value for {key!r}")
                elif placeholders(value) != placeholders(reference[key]):
                    errors.append(
                        f"{code}: placeholders for {key!r} differ "
                        f"from {FALLBACK}")
                check_consistency(code, key, value, reference[key],
                                  key_metas[code], key_metas[FALLBACK],
                                  errors)
        done = len([k for k in keys & ref_keys
                    if isinstance(catalogs[code][k], str)
                    and catalogs[code][k].strip()])
        total = len(ref_keys)
        pct = (100.0 * done / total) if total else 0.0
        rows.append((code, done, total, pct,
                     "complete" if code in COMPLETE else "scaffold->en"))
    return errors, rows


def main(argv):
    if len(argv) != 2:
        print("usage: check_coverage.py <arb-dir>", file=sys.stderr)
        return 2
    if not Path(argv[1]).is_dir():
        print(f"not a directory: {argv[1]}", file=sys.stderr)
        return 2
    errors, rows = check(argv[1])
    for code, done, total, pct, kind in rows:
        print(f"{code}: {done}/{total} keys ({pct:.1f}%) [{kind}]")
    if errors:
        print(f"\nFAIL: {len(errors)} error(s)")
        for error in errors:
            print(f"  - {error}")
        return 1
    print("\nPASS: 14 complete "
          "(ar/en/fr/es/de/pt/it/ru/tr/fa/ur/hi/zh/ja), 0 scaffolds")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
