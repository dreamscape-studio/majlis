#!/usr/bin/env python3
"""I-162 - translation-key parity guard for the 14 Majlis UI languages.

Scope: app/lib/l10n/ only. Python standard library only, no network,
and inspected ARB content is never executed.

What it proves: every expected locale file exists, parses as an ARB
(JSON) object, declares a matching @@locale when present, and carries
exactly the template locale's message-key set - no missing key and no
extra key in any of the 14 languages. Orphan @metadata, duplicate JSON
keys, non-string message values, and unexpected locale files all fail
closed instead of passing silently.

Boundaries honoured here:
* The 14 language codes are the current interface set (I-23 audit
  order, as I-65/I-75/I-92). No pt/zh regional variant is decided:
  files are the bare app_pt.arb / app_zh.arb names, and a variant file
  such as app_pt_BR.arb is reported as an unexpected locale file
  rather than silently accepted as the pt catalog.
* No ar/en source string is judged; only key sets are compared.
* Exit codes: 0 = parity holds, 1 = parity/structure issues found,
  2 = input unreadable or not parseable at all (fatal wins over 1).
"""
from __future__ import annotations

import argparse
import json
import sys
from dataclasses import dataclass, field
from pathlib import Path

EXPECTED_LOCALES = (
    "ar", "en", "es", "pt", "fr", "de", "hi",
    "ur", "id", "tr", "zh", "ja", "ko", "ru",
)
DEFAULT_TEMPLATE = "en"
DEFAULT_PREFIX = "app_"


@dataclass
class Issue:
    code: str
    locale: str
    detail: str

    def line(self) -> str:
        return f"{self.code} [{self.locale}] {self.detail}"


@dataclass
class Catalog:
    locale: str
    keys: set = field(default_factory=set)


def _no_duplicates(pairs):
    obj = {}
    dupes = []
    for key, value in pairs:
        if key in obj:
            dupes.append(key)
        obj[key] = value
    if dupes:
        raise ValueError("duplicate JSON key(s): " + ", ".join(sorted(set(dupes))))
    return obj


def load_catalog(path: Path, locale: str):
    """Return (Catalog|None, issues, fatal_bool)."""
    issues = []
    try:
        raw = path.read_bytes()
    except OSError as exc:
        return None, [Issue("TKP-UNREADABLE", locale, f"{path.name}: {exc}")], True
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        return None, [Issue("TKP-ENCODING", locale, f"{path.name}: not UTF-8 ({exc})")], True
    try:
        data = json.loads(text, object_pairs_hook=_no_duplicates)
    except (json.JSONDecodeError, ValueError) as exc:
        return None, [Issue("TKP-PARSE", locale, f"{path.name}: {exc}")], True
    if not isinstance(data, dict):
        return None, [Issue("TKP-TOPLEVEL", locale, f"{path.name}: top level is not a JSON object")], True

    declared = data.get("@@locale")
    if declared is not None and declared != locale:
        issues.append(Issue(
            "TKP-LOCALE", locale,
            f"{path.name}: @@locale is {declared!r}, expected {locale!r}"))

    keys = set()
    metadata_for = set()
    for key, value in data.items():
        if key.startswith("@@"):
            continue
        if key.startswith("@"):
            metadata_for.add(key[1:])
            continue
        keys.add(key)
        if not isinstance(value, str):
            issues.append(Issue(
                "TKP-VALUE-TYPE", locale,
                f"{path.name}: message {key!r} is {type(value).__name__}, not a string"))
    for orphan in sorted(metadata_for - keys):
        issues.append(Issue(
            "TKP-ORPHAN-METADATA", locale,
            f"{path.name}: @{orphan} metadata has no message key {orphan!r}"))
    return Catalog(locale=locale, keys=keys), issues, False


def check_directory(directory: Path, template: str = DEFAULT_TEMPLATE,
                    prefix: str = DEFAULT_PREFIX):
    """Return (issues, fatal_bool, per-locale key counts)."""
    issues = []
    fatal = False
    if template not in EXPECTED_LOCALES:
        return [Issue("TKP-TEMPLATE", template,
                      f"template locale {template!r} is not one of the 14")], True, {}
    if not directory.is_dir():
        return [Issue("TKP-UNREADABLE", template,
                      f"{directory} is not a directory")], True, {}

    # Unexpected locale files fail closed (e.g. an undecided pt_BR variant).
    expected_names = {f"{prefix}{loc}.arb" for loc in EXPECTED_LOCALES}
    for path in sorted(directory.glob(f"{prefix}*.arb")):
        if path.name not in expected_names:
            issues.append(Issue(
                "TKP-UNEXPECTED-FILE", path.name[len(prefix):-len(".arb")],
                f"{path.name} is not one of the 14 expected locale files"))

    catalogs = {}
    for locale in EXPECTED_LOCALES:
        path = directory / f"{prefix}{locale}.arb"
        if not path.is_file():
            issues.append(Issue(
                "TKP-MISSING-LOCALE", locale, f"{path.name} is missing"))
            fatal = True
            continue
        catalog, found, is_fatal = load_catalog(path, locale)
        issues.extend(found)
        fatal = fatal or is_fatal
        if catalog is not None:
            catalogs[locale] = catalog

    counts = {loc: len(cat.keys) for loc, cat in sorted(catalogs.items())}
    if template not in catalogs:
        return issues, True, counts
    template_keys = catalogs[template].keys
    if not template_keys:
        issues.append(Issue("TKP-EMPTY-TEMPLATE", template,
                            "template catalog has no message keys"))
        return issues, fatal, counts

    for locale in EXPECTED_LOCALES:
        if locale == template or locale not in catalogs:
            continue
        keys = catalogs[locale].keys
        for key in sorted(template_keys - keys):
            issues.append(Issue("TKP-MISSING-KEY", locale,
                                f"missing key {key!r} present in template {template!r}"))
        for key in sorted(keys - template_keys):
            issues.append(Issue("TKP-EXTRA-KEY", locale,
                                f"extra key {key!r} absent from template {template!r}"))
    return issues, fatal, counts


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(
        description="Fail if any of the 14 UI locales misses or adds a "
                    "translation key versus the template locale.")
    parser.add_argument("directory", help="directory holding app_<locale>.arb files")
    parser.add_argument("--template", default=DEFAULT_TEMPLATE,
                        help="template locale (default: en)")
    parser.add_argument("--prefix", default=DEFAULT_PREFIX,
                        help="file-name prefix before the locale (default: app_)")
    parser.add_argument("--json", action="store_true", help="emit a JSON report")
    args = parser.parse_args(argv)

    issues, fatal, counts = check_directory(
        Path(args.directory), template=args.template, prefix=args.prefix)
    issues.sort(key=lambda i: (i.locale, i.code, i.detail))
    if args.json:
        print(json.dumps({
            "template": args.template,
            "locales": list(EXPECTED_LOCALES),
            "keyCounts": counts,
            "issues": [{"code": i.code, "locale": i.locale, "detail": i.detail}
                       for i in issues],
            "fatal": fatal,
        }, ensure_ascii=False, indent=2, sort_keys=True))
    else:
        for issue in issues:
            print(issue.line())
        if issues:
            print(f"FAIL: {len(issues)} issue(s) across "
                  f"{len({i.locale for i in issues})} locale(s); "
                  f"template {args.template!r}")
        else:
            print(f"PASS: all {len(EXPECTED_LOCALES)} locales carry exactly "
                  f"the {counts.get(args.template, 0)} template key(s)")
    if fatal:
        return 2
    return 1 if issues else 0


if __name__ == "__main__":
    sys.exit(main())
