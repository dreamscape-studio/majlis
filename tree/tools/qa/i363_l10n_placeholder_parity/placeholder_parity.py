#!/usr/bin/env python3
"""Check {name} placeholder parity between locale JSON files and a reference.

Standard library only. Fail-closed: invalid JSON, duplicate keys, unreadable
files, a non-object top level, missing/extra keys, missing/extra placeholders
(count-sensitive), malformed braces, or a string/non-string type mismatch all
produce a nonzero exit. Doubled braces {{ and }} are escaped literals.
"""
import argparse
import json
import re
import sys
from collections import Counter
from pathlib import Path

PLACEHOLDER = re.compile(r"\{([A-Za-z_][A-Za-z0-9_]*)\}")


class BadInput(Exception):
    def __init__(self, kind, detail):
        super().__init__(detail)
        self.kind = kind
        self.detail = detail


def _no_duplicates(pairs):
    obj = {}
    for key, value in pairs:
        if key in obj:
            raise BadInput("duplicate_key", f"duplicate key: {key!r}")
        obj[key] = value
    return obj


def load_locale(path):
    """Return flattened {path_tuple: leaf} or raise BadInput."""
    try:
        text = Path(path).read_text(encoding="utf-8")
    except OSError as exc:
        raise BadInput("unreadable_file", f"{path}: {exc.strerror or exc}") from None
    except UnicodeDecodeError as exc:
        raise BadInput("invalid_encoding", f"{path}: {exc}") from None
    try:
        data = json.loads(text, object_pairs_hook=_no_duplicates)
    except BadInput:
        raise
    except json.JSONDecodeError as exc:
        raise BadInput("invalid_json", f"{path}: line {exc.lineno} col {exc.colno}: {exc.msg}") from None
    if not isinstance(data, dict):
        raise BadInput("top_level_not_object", f"{path}: top level must be a JSON object")
    flat = {}

    def walk(node, prefix):
        if isinstance(node, dict):
            if not node:
                flat[prefix] = node
            for key in sorted(node):
                walk(node[key], prefix + (key,))
        else:
            flat[prefix] = node

    walk(data, ())
    if not flat or set(flat) == {()}:
        raise BadInput("empty_locale", f"{path}: no entries")
    return flat


def placeholders(value):
    """Return (Counter of names, malformed_brace_count) for a string."""
    stripped = value.replace("{{", "").replace("}}", "")
    names = Counter(PLACEHOLDER.findall(stripped))
    residue = PLACEHOLDER.sub("", stripped)
    malformed = residue.count("{") + residue.count("}")
    return names, malformed


def _path_str(path):
    return ".".join(path) if path else "<root>"


def compare(reference, target, target_name):
    issues = []
    for path in sorted(set(reference) | set(target)):
        label = _path_str(path)
        if path not in target:
            issues.append({"file": target_name, "path": label, "kind": "missing_key"})
            continue
        if path not in reference:
            issues.append({"file": target_name, "path": label, "kind": "extra_key"})
            continue
        ref, tgt = reference[path], target[path]
        if isinstance(ref, str) != isinstance(tgt, str):
            issues.append({"file": target_name, "path": label, "kind": "type_mismatch",
                           "reference_type": type(ref).__name__,
                           "target_type": type(tgt).__name__})
            continue
        if not isinstance(ref, str):
            continue
        ref_names, ref_bad = placeholders(ref)
        tgt_names, tgt_bad = placeholders(tgt)
        if ref_bad:
            issues.append({"file": "<reference>", "path": label,
                           "kind": "malformed_placeholder", "count": ref_bad})
        if tgt_bad:
            issues.append({"file": target_name, "path": label,
                           "kind": "malformed_placeholder", "count": tgt_bad})
        for name in sorted(set(ref_names) | set(tgt_names)):
            if tgt_names[name] < ref_names[name]:
                issues.append({"file": target_name, "path": label,
                               "kind": "missing_placeholder", "placeholder": name,
                               "reference_count": ref_names[name],
                               "target_count": tgt_names[name]})
            elif tgt_names[name] > ref_names[name]:
                issues.append({"file": target_name, "path": label,
                               "kind": "extra_placeholder", "placeholder": name,
                               "reference_count": ref_names[name],
                               "target_count": tgt_names[name]})
    return issues


def check(reference_path, target_paths):
    """Return (report_dict, exit_code): 0 clean, 1 issues, 2 bad input."""
    try:
        reference = load_locale(reference_path)
    except BadInput as exc:
        return {"ok": False, "error": {"file": str(reference_path),
                "kind": exc.kind, "detail": exc.detail}}, 2
    all_issues = []
    files_checked = 0
    for target_path in target_paths:
        try:
            target = load_locale(target_path)
        except BadInput as exc:
            return {"ok": False, "error": {"file": str(target_path),
                    "kind": exc.kind, "detail": exc.detail},
                    "issues": all_issues}, 2
        files_checked += 1
        all_issues.extend(compare(reference, target, str(target_path)))
    report = {"ok": not all_issues, "reference": str(reference_path),
              "reference_keys": len(reference), "files_checked": files_checked,
              "issue_count": len(all_issues), "issues": all_issues}
    return report, 0 if not all_issues else 1


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Check {name} placeholder parity of locale JSON files "
                    "against a reference file. Exit 0 clean, 1 issues, "
                    "2 bad input (fail-closed).")
    parser.add_argument("reference", help="reference locale JSON file")
    parser.add_argument("targets", nargs="+", help="locale JSON file(s) to check")
    args = parser.parse_args(argv)
    report, code = check(args.reference, args.targets)
    print(json.dumps(report, ensure_ascii=False, indent=2, sort_keys=True))
    return code


if __name__ == "__main__":
    sys.exit(main())
