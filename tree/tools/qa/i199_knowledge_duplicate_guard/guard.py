#!/usr/bin/env python3
"""I-199 knowledge duplicate-names guard.

Reads a JSON inventory of knowledge entries (see README.md for the schema):
``{"files": [{"name": str, ...}, ...]}`` (``"entries"`` is an alias; if
both keys are present both lists are checked, never one ignored) or a bare
list of entries. Duplicate JSON keys at any level are INVALID_INPUT.
Read-only: it never deletes, renames, or modifies anything, and uses no
network. Fails closed:

Exit 1 (violations, printed sorted, then a FAIL line):
- DUPLICATE_NAME: two names identical after NFC normalization + strip
  (exact duplicates, including whitespace-only or NFC-only differences).
- CASE_ONLY_DUPLICATE: two names that differ after NFC + strip but collide
  after casefold (they differ only by letter case).
- MULTIPLE_LIVE_COPIES: more than one entry with ``"live": true`` for the
  same normalized (NFC + strip + casefold) name; at most one live copy.

Exit 2 (INVALID_INPUT, no traceback): unreadable file, invalid JSON
(including deeply nested JSON), wrong top-level shape, or malformed
entries (missing/empty/non-string name, control characters or newlines in
a name, non-boolean ``live``, malformed ``bytes``/``size``/``id``).

Exit 0: PASS. An empty list passes. File count is never a limit: more
than 200 files is not a violation by itself, and nothing is ever deleted
to satisfy this guard.
"""
import json
import sys
import unicodedata


def _exact_key(name):
    """NFC + strip, case preserved: identity for exact duplicates."""
    return unicodedata.normalize("NFC", name).strip()


def _fold_key(name):
    """NFC + strip + casefold: identity for case-insensitive collisions."""
    return _exact_key(name).casefold()


def _has_control(name):
    return any(unicodedata.category(ch) == "Cc" for ch in name)


def _validate_entry(index, entry):
    """Return a list of INVALID_INPUT detail strings for one entry."""
    problems = []
    if not isinstance(entry, dict):
        return [f"entry index={index} is not an object"]
    name = entry.get("name")
    if not isinstance(name, str) or not name.strip():
        problems.append(f"entry index={index} has missing or empty name")
    elif _has_control(name):
        problems.append(f"entry index={index} name contains control characters")
    if "live" in entry and not isinstance(entry["live"], bool):
        problems.append(f"entry index={index} live is not a boolean")
    for field in ("bytes", "size"):
        if field in entry:
            value = entry[field]
            if isinstance(value, bool) or not isinstance(value, int) or value < 0:
                problems.append(
                    f"entry index={index} {field} is not a non-negative integer"
                )
    if (
        "bytes" in entry
        and "size" in entry
        and isinstance(entry["bytes"], int)
        and isinstance(entry["size"], int)
        and entry["bytes"] != entry["size"]
    ):
        problems.append(f"entry index={index} bytes and size disagree")
    if "id" in entry:
        value = entry["id"]
        if isinstance(value, bool) or not isinstance(value, (str, int)):
            problems.append(f"entry index={index} id is not a string or integer")
        elif isinstance(value, str) and (not value.strip() or _has_control(value)):
            problems.append(f"entry index={index} id is empty or has control characters")
    return problems


def check(files):
    """Return (violations, invalid) as two sorted lists of strings.

    ``invalid`` non-empty means the input is malformed (exit 2); in that
    case ``violations`` is empty and no duplicate verdict is given.
    """
    invalid = []
    for i, entry in enumerate(files):
        invalid.extend(_validate_entry(i, entry))
    if invalid:
        return [], sorted(invalid)

    violations = []
    seen_exact = {}   # exact key -> first original name
    seen_fold = {}    # fold key -> (exact key, first original name)
    live_counts = {}  # fold key -> [count, first original name]
    for entry in files:
        name = entry["name"]
        exact = _exact_key(name)
        fold = exact.casefold()
        if exact in seen_exact:
            violations.append(
                f"DUPLICATE_NAME name={name!r} collides_with={seen_exact[exact]!r}"
            )
        elif fold in seen_fold:
            violations.append(
                f"CASE_ONLY_DUPLICATE name={name!r} "
                f"collides_with={seen_fold[fold][1]!r}"
            )
        else:
            seen_exact[exact] = name
            seen_fold[fold] = (exact, name)
        if entry.get("live") is True:
            if fold in live_counts:
                live_counts[fold][0] += 1
            else:
                live_counts[fold] = [1, name]
    for fold in sorted(live_counts):
        count, first_name = live_counts[fold]
        if count > 1:
            violations.append(
                f"MULTIPLE_LIVE_COPIES name={first_name!r} live_copies={count}"
            )
    return sorted(violations), []


def _no_duplicate_keys(pairs):
    """object_pairs_hook: duplicate JSON keys are INVALID_INPUT.

    Plain json.load silently keeps the last value, so
    {"files": [duplicates...], "files": []} would hide every duplicate.
    """
    obj = {}
    for key, value in pairs:
        if key in obj:
            raise ValueError(f"duplicate JSON key {key!r}")
        obj[key] = value
    return obj


def _load(path):
    """Return (files, error_detail). Exactly one of the two is not None."""
    try:
        with open(path, encoding="utf-8") as fh:
            data = json.load(fh, object_pairs_hook=_no_duplicate_keys)
    except RecursionError:
        return None, "JSON is nested too deeply"
    except (OSError, ValueError) as exc:
        return None, str(exc)
    if isinstance(data, dict):
        # "files" and "entries" are aliases; if both are present, check
        # both -- never silently ignore one list and its duplicates.
        lists = []
        for key in ("files", "entries"):
            if key in data:
                if not isinstance(data[key], list):
                    return None, f'top-level "{key}" must be a list'
                lists.append(data[key])
        if not lists:
            return None, 'top-level must be a list or {"files": [...]}'
        files = [entry for lst in lists for entry in lst]
    else:
        files = data
    if not isinstance(files, list):
        return None, 'top-level must be a list or {"files": [...]}'
    return files, None


def main(argv):
    if len(argv) != 2:
        print("usage: guard.py <inventory.json>", file=sys.stderr)
        return 2
    files, error = _load(argv[1])
    if error is not None:
        print(f"INVALID_INPUT {error}")
        return 2
    violations, invalid = check(files)
    if invalid:
        for detail in invalid:
            print(f"INVALID_INPUT {detail}")
        return 2
    if violations:
        for violation in violations:
            print(violation)
        print(f"FAIL files={len(files)} problems={len(violations)}")
        return 1
    print(f"PASS files={len(files)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
