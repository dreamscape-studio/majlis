#!/usr/bin/env python3
"""I-412: chat l10n parity guard across exactly 14 ARB files (stdlib only, no network).

Fail-closed: every ARB must carry exactly the declared chat keys -- none missing,
no extra chat-prefixed key -- with non-empty string values. Locale list itself is
not invented here; only the count (14 distinct) is enforced, optionally matched
against --expected-locales when the caller declares it.
Exit codes: 0 parity holds, 1 violations, 2 usage/IO error.
"""
import argparse, json, re, sys
from pathlib import Path

EXPECTED_COUNT = 14

def load_arb(path):
    text = path.read_text(encoding="utf-8")
    dups = []
    def hook(pairs):
        obj = {}
        for k, v in pairs:
            if k in obj:
                dups.append(k)
            obj[k] = v
        return obj
    data = json.loads(text, object_pairs_hook=hook)
    return data, dups

def locale_of(path, data):
    declared = data.get("@@locale") if isinstance(data, dict) else None
    stem = path.stem
    suffix = stem.rsplit("_", 1)[-1] if "_" in stem else None
    return declared, suffix

def check(arb_paths, declared_keys, prefix="chat", expected_locales=None):
    violations = []
    if not declared_keys:
        return [{"code": "NO_DECLARED_KEYS"}], {}
    if len(set(declared_keys)) != len(declared_keys):
        violations.append({"code": "DUPLICATE_DECLARED_KEY"})
    for k in declared_keys:
        if not k.startswith(prefix):
            violations.append({"code": "DECLARED_KEY_WITHOUT_PREFIX", "key": k})
    if len(arb_paths) != EXPECTED_COUNT:
        violations.append({"code": "LOCALE_COUNT", "expected": EXPECTED_COUNT, "got": len(arb_paths)})
    locales = {}
    declared_set = set(declared_keys)
    for path in arb_paths:
        try:
            data, dups = load_arb(path)
        except (OSError, UnicodeDecodeError, json.JSONDecodeError) as e:
            violations.append({"code": "UNREADABLE_ARB", "file": path.name, "error": type(e).__name__})
            continue
        if not isinstance(data, dict):
            violations.append({"code": "ARB_NOT_OBJECT", "file": path.name}); continue
        for d in dups:
            violations.append({"code": "DUPLICATE_JSON_KEY", "file": path.name, "key": d})
        declared_loc, suffix = locale_of(path, data)
        loc = declared_loc or suffix
        if not loc or not re.fullmatch(r"[A-Za-z]{2,3}([_-][A-Za-z0-9]+)*", str(loc)):
            violations.append({"code": "BAD_LOCALE", "file": path.name}); continue
        if declared_loc and suffix and declared_loc.replace("-", "_") != suffix:
            violations.append({"code": "LOCALE_MISMATCH", "file": path.name, "locale": declared_loc, "suffix": suffix})
        if loc in locales:
            violations.append({"code": "DUPLICATE_LOCALE", "locale": loc, "file": path.name})
        locales[loc] = path.name
        present = {k for k in data if not k.startswith("@")}
        for k in sorted(declared_set - present):
            violations.append({"code": "MISSING_CHAT_KEY", "locale": loc, "key": k})
        for k in sorted(present - declared_set):
            if k.startswith(prefix):
                violations.append({"code": "EXTRA_CHAT_KEY", "locale": loc, "key": k})
        for k in sorted(declared_set & present):
            if not isinstance(data[k], str) or not data[k].strip():
                violations.append({"code": "EMPTY_CHAT_VALUE", "locale": loc, "key": k})
    if expected_locales is not None:
        exp = set(expected_locales)
        if len(exp) != EXPECTED_COUNT:
            violations.append({"code": "EXPECTED_LOCALES_COUNT", "expected": EXPECTED_COUNT, "got": len(exp)})
        for loc in sorted(exp - set(locales)):
            violations.append({"code": "MISSING_LOCALE", "locale": loc})
        for loc in sorted(set(locales) - exp):
            violations.append({"code": "EXTRA_LOCALE", "locale": loc})
    return violations, locales

def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("arb_dir", help="directory containing the 14 .arb files (non-recursive)")
    p.add_argument("--declared-keys", required=True, help="text file, one declared chat key per line")
    p.add_argument("--prefix", default="chat")
    p.add_argument("--expected-locales", help="comma-separated 14 locales to match exactly")
    p.add_argument("--json", action="store_true")
    a = p.parse_args(argv)
    d = Path(a.arb_dir)
    if not d.is_dir():
        print(json.dumps({"error": "NO_INPUT", "detail": str(d)})); return 2
    try:
        keys = [l.strip() for l in Path(a.declared_keys).read_text(encoding="utf-8").splitlines() if l.strip() and not l.strip().startswith("#")]
    except (OSError, UnicodeDecodeError):
        print(json.dumps({"error": "UNREADABLE_DECLARED_KEYS"})); return 2
    paths = sorted(d.glob("*.arb"))
    if not paths:
        print(json.dumps({"error": "NO_INPUT", "detail": "no .arb files"})); return 2
    expected = [s.strip() for s in a.expected_locales.split(",") if s.strip()] if a.expected_locales else None
    violations, locales = check(paths, keys, a.prefix, expected)
    result = {"locales": sorted(locales), "locale_count": len(locales),
              "declared_chat_keys": len(keys), "violations": violations}
    if a.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(f"locales={len(locales)} declared_chat_keys={len(keys)} violations={len(violations)}")
        for v in violations:
            print(v)
    return 1 if violations else 0

if __name__ == "__main__":
    sys.exit(main())
