#!/usr/bin/env python3
"""I-355: compare JSON locale files against a reference for key parity.

Reports, per locale file, keys that are missing (in the reference but not
in the locale), extra (in the locale but not in the reference), empty
(blank string, null, empty list, or empty object), and leaf type
mismatches. Nested objects are flattened with dot-separated keys.

Fail-closed: unreadable files, invalid JSON, duplicate keys at any level,
and a non-object top level are errors, never a silent pass.

Exit codes: 0 = parity, 1 = parity issues found, 2 = usage/IO/parse error.
Output is one deterministic JSON object on stdout (errors included).
"""
import argparse
import json
import sys
from pathlib import Path


class ParityError(Exception):
    """An input that cannot be checked; the tool must not pass it."""


def _no_duplicates(pairs):
    obj = {}
    for key, value in pairs:
        if key in obj:
            raise ParityError(f"duplicate key: {key!r}")
        obj[key] = value
    return obj


def load_locale(path):
    """Read one locale JSON file; raise ParityError on any problem."""
    try:
        raw = Path(path).read_text(encoding="utf-8")
    except OSError as exc:
        raise ParityError(f"cannot read {path}: {exc.strerror or exc}") from exc
    except UnicodeDecodeError as exc:
        raise ParityError(f"not valid UTF-8: {path}: {exc}") from exc
    try:
        data = json.loads(raw, object_pairs_hook=_no_duplicates)
    except ParityError:
        raise
    except json.JSONDecodeError as exc:
        raise ParityError(f"invalid JSON in {path}: {exc}") from exc
    if not isinstance(data, dict):
        raise ParityError(f"top level is not a JSON object: {path}")
    return data


def flatten(data, prefix=""):
    """Flatten nested objects to {dot.key: leaf}. Empty dicts are leaves."""
    flat = {}
    for key, value in data.items():
        dotted = f"{prefix}.{key}" if prefix else str(key)
        if isinstance(value, dict) and value:
            flat.update(flatten(value, dotted))
        else:
            flat[dotted] = value
    return flat


def is_empty(value):
    return (
        value is None
        or (isinstance(value, str) and value.strip() == "")
        or (isinstance(value, (list, dict)) and len(value) == 0)
    )


def leaf_type(value):
    if value is None:
        return "null"
    if isinstance(value, bool):  # before int: bool is an int subclass
        return "boolean"
    if isinstance(value, str):
        return "string"
    if isinstance(value, (int, float)):
        return "number"
    if isinstance(value, list):
        return "array"
    return "object"


def compare(reference, locale):
    """Return the issue dict for one flattened locale vs the reference."""
    ref_keys, loc_keys = set(reference), set(locale)
    shared = ref_keys & loc_keys
    return {
        "missing": sorted(ref_keys - loc_keys),
        "extra": sorted(loc_keys - ref_keys),
        "empty": sorted(k for k in shared if is_empty(locale[k])),
        "empty_reference": sorted(k for k in ref_keys if is_empty(reference[k])),
        "type_mismatch": sorted(
            k for k in shared
            if leaf_type(reference[k]) != leaf_type(locale[k])
            and not is_empty(locale[k]) and not is_empty(reference[k])
        ),
    }


def has_issues(issues):
    return any(issues.values())


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Check JSON locale files for key parity with a reference.")
    parser.add_argument("--reference", required=True,
                        help="reference locale JSON file")
    parser.add_argument("--locale", action="append", required=True,
                        dest="locales", metavar="FILE",
                        help="locale JSON file to check (repeatable)")
    args = parser.parse_args(argv)

    try:
        reference = flatten(load_locale(args.reference))
        results = {}
        for path in args.locales:
            if path in results:
                raise ParityError(f"locale given twice: {path}")
            results[path] = compare(reference, flatten(load_locale(path)))
    except ParityError as exc:
        print(json.dumps({"ok": False, "error": str(exc)},
                         ensure_ascii=False, sort_keys=True))
        return 2

    ok = not any(has_issues(issues) for issues in results.values())
    print(json.dumps(
        {"ok": ok, "reference": args.reference,
         "reference_keys": len(reference), "locales": results},
        ensure_ascii=False, sort_keys=True, indent=2))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
