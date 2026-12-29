#!/usr/bin/env python3
"""I-472 Majlis QA guard: placeholder parity across .arb locale files.

Usage:
  arb_placeholder_parity_guard.py [--expect-count N] [--reference FILE] FILE.arb ...

The first file (or --reference) defines the reference message-key set and,
where @key metadata declares placeholders, their names/types. Every other
file must carry exactly the same message keys and, per key, exactly the same
placeholder names (ICU-style {name} / {name, plural, ...} and printf %s/%d
style tokens, compared as multisets for printf). Fail-closed: unreadable,
non-object, duplicate-key or NaN/Infinity JSON is an input error.

Exit codes: 0 clean, 1 findings, 2 input error. JSON report on stdout.
Placeholder values themselves are never printed beyond names/types.
"""
import json, re, sys
from collections import Counter

ICU = re.compile(r"\{\s*([A-Za-z_][A-Za-z0-9_]*)\s*(?:,|\})")
PRINTF = re.compile(r"%(?:\d+\$)?([sdif])")
ESCAPED_BRACE = re.compile(r"''|'\{[^']*'\}?")


def _no_dupes(pairs):
    obj = {}
    for k, v in pairs:
        if k in obj:
            raise ValueError(f"duplicate key: {k}")
        obj[k] = v
    return obj


def _reject_const(name):
    raise ValueError(f"non-JSON constant: {name}")


def load_arb(path):
    with open(path, encoding="utf-8") as fh:
        data = json.load(fh, object_pairs_hook=_no_dupes,
                         parse_constant=_reject_const)
    if not isinstance(data, dict):
        raise ValueError("top level is not a JSON object")
    return data


def placeholders_in(text):
    # Drop ICU quoted literals ('{...}' and doubled apostrophes) first.
    cleaned = ESCAPED_BRACE.sub("", text)
    return set(ICU.findall(cleaned)), Counter(PRINTF.findall(cleaned))


def declared_types(data, key):
    meta = data.get("@" + key)
    if not isinstance(meta, dict):
        return None
    ph = meta.get("placeholders")
    if not isinstance(ph, dict):
        return None
    out = {}
    for name, spec in ph.items():
        out[name] = spec.get("type") if isinstance(spec, dict) else None
    return out


def check(files, expect_count=None, reference=None):
    """files: list of (label, data). Returns (findings, input_errors)."""
    findings, errors = [], []
    if expect_count is not None and len(files) != expect_count:
        findings.append({"code": "FILE_COUNT_MISMATCH",
                         "expected": expect_count, "actual": len(files)})
    if not files:
        return findings, ["no input files"]
    ref_label, ref = reference if reference else files[0]
    ref_keys = {k for k in ref if not k.startswith("@")}
    if not ref_keys:
        findings.append({"code": "EMPTY_REFERENCE", "file": ref_label})
    for label, data in files:
        keys = {k for k in data if not k.startswith("@")}
        for k in sorted(ref_keys - keys):
            findings.append({"code": "MISSING_KEY", "file": label, "key": k})
        for k in sorted(keys - ref_keys):
            findings.append({"code": "EXTRA_KEY", "file": label, "key": k})
        for k in sorted(data):
            if k.startswith("@") and not k.startswith("@@"):
                if k[1:] not in keys:
                    findings.append({"code": "ORPHAN_METADATA",
                                     "file": label, "key": k[1:]})
        for k in sorted(keys & ref_keys):
            value, ref_value = data[k], ref[k]
            if not isinstance(value, str) or not value.strip():
                findings.append({"code": "EMPTY_OR_NONSTRING_VALUE",
                                 "file": label, "key": k})
                continue
            if not isinstance(ref_value, str):
                continue
            got, got_printf = placeholders_in(value)
            want, want_printf = placeholders_in(ref_value)
            if got != want:
                findings.append({"code": "PLACEHOLDER_MISMATCH", "file": label,
                                 "key": k, "missing": sorted(want - got),
                                 "extra": sorted(got - want)})
            if got_printf != want_printf:
                findings.append({"code": "PRINTF_MISMATCH", "file": label,
                                 "key": k,
                                 "expected": sorted(want_printf.elements()),
                                 "actual": sorted(got_printf.elements())})
            decl, ref_decl = declared_types(data, k), declared_types(ref, k)
            if decl is not None and set(decl) != got:
                findings.append({"code": "DECLARED_PLACEHOLDER_MISMATCH",
                                 "file": label, "key": k,
                                 "declared": sorted(decl), "used": sorted(got)})
            if decl is not None and ref_decl is not None:
                for name in sorted(set(decl) & set(ref_decl)):
                    if decl[name] != ref_decl[name]:
                        findings.append({"code": "PLACEHOLDER_TYPE_MISMATCH",
                                         "file": label, "key": k,
                                         "placeholder": name,
                                         "expected": ref_decl[name],
                                         "actual": decl[name]})
    # Reference's own declared-vs-used parity is covered above (it is in files
    # unless --reference points outside the list; then check it explicitly).
    if reference and all(label != ref_label for label, _ in files):
        extra, _ = check([(ref_label, ref)])
        findings.extend(extra)
    findings.sort(key=lambda f: (f["code"], f.get("file", ""), f.get("key", "")))
    return findings, errors


def main(argv):
    expect_count, reference_path, paths = None, None, []
    i = 1
    while i < len(argv):
        arg = argv[i]
        if arg == "--expect-count" and i + 1 < len(argv):
            try:
                expect_count = int(argv[i + 1])
            except ValueError:
                print(json.dumps({"ok": False, "input_errors":
                                  ["--expect-count needs an integer"]}))
                return 2
            i += 2
        elif arg == "--reference" and i + 1 < len(argv):
            reference_path = argv[i + 1]
            i += 2
        elif arg.startswith("--"):
            print(json.dumps({"ok": False, "input_errors":
                              [f"unknown option: {arg}"]}))
            return 2
        else:
            paths.append(arg)
            i += 1
    if not paths:
        print(json.dumps({"ok": False, "input_errors": ["no input files"]}))
        return 2
    files, errors = [], []
    for path in paths:
        try:
            files.append((path, load_arb(path)))
        except (OSError, ValueError) as exc:
            errors.append({"code": "INPUT_UNREADABLE", "file": path,
                           "error": str(exc)})
    reference = None
    if reference_path:
        try:
            reference = (reference_path, load_arb(reference_path))
        except (OSError, ValueError) as exc:
            errors.append({"code": "INPUT_UNREADABLE", "file": reference_path,
                           "error": str(exc)})
    if errors:
        print(json.dumps({"ok": False, "input_errors": errors},
                         ensure_ascii=False, sort_keys=True))
        return 2
    findings, errs = check(files, expect_count, reference)
    if errs:
        print(json.dumps({"ok": False, "input_errors": errs},
                         ensure_ascii=False, sort_keys=True))
        return 2
    print(json.dumps({"ok": not findings, "files": len(files),
                      "findings": findings}, ensure_ascii=False, sort_keys=True))
    return 0 if not findings else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
