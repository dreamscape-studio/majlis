#!/usr/bin/env python3
"""I-313: Android backup / data-extraction rules gate (Muse 8, G1/8).

Static, fail-closed checker for the AndroidManifest backup attributes
(android:allowBackup, android:fullBackupContent,
android:dataExtractionRules) and the XML rule files they reference
(<full-backup-content> for API <= 30 style, <data-extraction-rules>
with <cloud-backup>/<device-transfer> for API 31+).

Fail-closed contract:
- An unknown element, attribute, domain, flag, config key, or rule
  shape is an issue, never silently ignored.
- A broad allow (allowBackup=true with no rules file, an empty rules
  file, or an <include> of a whole domain such as path="." ) and a
  sensitive-domain include (database / sharedpref / external) need a
  recorded justification in the config, matched by scope+domain+path
  with a non-empty reason. No justification -> issue.
- Malformed XML, DOCTYPE (XXE surface), traversal paths, duplicate
  or conflicting include/exclude entries are issues.

This is a static gate only: it does not run Android, Gradle, backup
transport, or a device. See README.md / DELIVERY.md NOT TESTED.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import xml.etree.ElementTree as ET

ANDROID_NS = "http://schemas.android.com/apk/res/android"
DOMAINS = {"root", "file", "database", "sharedpref", "external"}
SENSITIVE_DOMAINS = {"database", "sharedpref", "external"}
SCOPES = {"manifest", "full-backup", "cloud-backup", "device-transfer"}
REQUIRE_FLAGS = {"clientSideEncryption", "deviceToDeviceTransfer"}
BROAD_PATHS = {".", "./", "/", ""}
XML_REF = re.compile(r"^@xml/[A-Za-z][A-Za-z0-9_]*$")


def _local(tag):
    return tag.rsplit("}", 1)[-1] if isinstance(tag, str) else ""


def _parse_xml(text, label, issues):
    if not isinstance(text, str) or not text.strip():
        issues.append(f"{label}: empty or non-text XML")
        return None
    if "<!DOCTYPE" in text or "<!ENTITY" in text:
        issues.append(f"{label}: DOCTYPE/ENTITY forbidden (fail closed)")
        return None
    try:
        return ET.fromstring(text)
    except ET.ParseError as exc:
        issues.append(f"{label}: malformed XML ({exc})")
        return None


def _norm_path(path):
    p = path.strip()
    while p.startswith("./") and len(p) > 2:
        p = p[2:]
    return p.rstrip("/") if len(p) > 1 else p


def _is_broad(path):
    return _norm_path(path) in BROAD_PATHS or "*" in path


def _load_justifications(config, issues):
    """Return {(scope, domain, norm_path): reason}; validate strictly."""
    out = {}
    if config is None:
        return out
    if not isinstance(config, dict):
        issues.append("config: must be a JSON object")
        return out
    for key in config:
        if key != "justifications":
            issues.append(f"config: unknown key {key!r} (fail closed)")
    entries = config.get("justifications", [])
    if not isinstance(entries, list):
        issues.append("config: justifications must be a list")
        return out
    for i, e in enumerate(entries):
        where = f"config.justifications[{i}]"
        if not isinstance(e, dict):
            issues.append(f"{where}: must be an object")
            continue
        for key in e:
            if key not in {"scope", "domain", "path", "reason"}:
                issues.append(f"{where}: unknown key {key!r} (fail closed)")
        scope, domain, path, reason = (e.get("scope"), e.get("domain"),
                                       e.get("path"), e.get("reason"))
        if scope not in SCOPES:
            issues.append(f"{where}: unknown scope {scope!r}")
            continue
        if not isinstance(domain, str) or not domain:
            issues.append(f"{where}: domain must be a non-empty string")
            continue
        if not isinstance(path, str) or not path:
            issues.append(f"{where}: path must be a non-empty string")
            continue
        if not isinstance(reason, str) or len(reason.strip()) < 10:
            issues.append(f"{where}: reason must be recorded (>=10 chars)")
            continue
        key = (scope, domain, _norm_path(path))
        if key in out:
            issues.append(f"{where}: duplicate justification for {key}")
        out[key] = reason.strip()
    return out


def _need_justification(just, used, scope, domain, path, why, issues):
    key = (scope, domain, _norm_path(path))
    if key in just:
        used.add(key)
    else:
        issues.append(
            f"{scope}: {why} domain={domain} path={path!r} has no "
            f"recorded justification (fail closed)")


def _check_entry(elem, scope, just, used, seen, issues):
    kind = _local(elem.tag)
    if kind not in {"include", "exclude"}:
        issues.append(f"{scope}: unknown rule element <{kind}> (fail closed)")
        return
    if len(elem):
        issues.append(f"{scope}: <{kind}> must not contain child elements")
    if elem.text and elem.text.strip():
        issues.append(f"{scope}: <{kind}> must not contain text")
    attrs = {}
    for k, v in elem.attrib.items():
        name = _local(k)
        if k != name:  # namespaced attr in a rules file: unknown here
            issues.append(f"{scope}: <{kind}> unknown namespaced "
                          f"attribute {k!r} (fail closed)")
        attrs[name] = v
    for name in attrs:
        if name not in {"domain", "path", "requireFlags"}:
            issues.append(f"{scope}: <{kind}> unknown attribute "
                          f"{name!r} (fail closed)")
    domain, path = attrs.get("domain"), attrs.get("path")
    if domain not in DOMAINS:
        issues.append(f"{scope}: <{kind}> unknown domain {domain!r} "
                      f"(fail closed)")
        return
    if not isinstance(path, str) or not path.strip():
        issues.append(f"{scope}: <{kind}> domain={domain} missing path")
        return
    if "\\" in path or ".." in path.split("/") or any(
            ord(c) < 32 for c in path):
        issues.append(f"{scope}: <{kind}> unsafe path {path!r}")
        return
    flags = attrs.get("requireFlags")
    if flags is not None:
        if kind != "include" or scope == "full-backup":
            issues.append(f"{scope}: requireFlags only on data-extraction "
                          f"<include>, not <{kind}> here")
        for flag in flags.split("|"):
            if flag not in REQUIRE_FLAGS:
                issues.append(f"{scope}: unknown requireFlag {flag!r} "
                              f"(fail closed)")
    key = (scope, domain, _norm_path(path))
    if key in seen:
        issues.append(f"{scope}: duplicate/conflicting rule for "
                      f"domain={domain} path={path!r} "
                      f"({seen[key]} then {kind})")
    seen[key] = kind
    if kind == "include":
        if _is_broad(path):
            _need_justification(just, used, scope, domain, path,
                                "broad include of whole domain", issues)
        elif domain in SENSITIVE_DOMAINS:
            _need_justification(just, used, scope, domain, path,
                                "sensitive-domain include", issues)


def _check_rules_file(text, label, just, used, issues):
    root = _parse_xml(text, label, issues)
    if root is None:
        return
    kind = _local(root.tag)
    seen = {}
    if kind == "full-backup-content":
        for name in root.attrib:
            issues.append(f"{label}: unknown attribute {_local(name)!r} "
                          f"on <full-backup-content> (fail closed)")
        if len(root) == 0:
            _need_justification(just, used, "full-backup", "*", ".",
                                "empty rules file backs up everything",
                                issues)
        for child in root:
            _check_entry(child, "full-backup", just, used, seen, issues)
    elif kind == "data-extraction-rules":
        for name in root.attrib:
            issues.append(f"{label}: unknown attribute {_local(name)!r} "
                          f"on <data-extraction-rules> (fail closed)")
        scopes_seen = set()
        if len(root) == 0:
            issues.append(f"{label}: empty <data-extraction-rules> "
                          f"(fail closed)")
        for child in root:
            scope = _local(child.tag)
            if scope not in {"cloud-backup", "device-transfer"}:
                issues.append(f"{label}: unknown element <{scope}> "
                              f"(fail closed)")
                continue
            if scope in scopes_seen:
                issues.append(f"{label}: duplicate <{scope}> section")
            scopes_seen.add(scope)
            for name, value in child.attrib.items():
                if _local(name) == "disableIfNoEncryptionCapabilities" \
                        and scope == "cloud-backup":
                    if value not in {"true", "false"}:
                        issues.append(f"{label}: "
                                      f"disableIfNoEncryptionCapabilities "
                                      f"must be true/false, got {value!r}")
                else:
                    issues.append(f"{label}: unknown attribute "
                                  f"{_local(name)!r} on <{scope}> "
                                  f"(fail closed)")
            if len(child) == 0:
                _need_justification(just, used, scope, "*", ".",
                                    "empty section backs up everything",
                                    issues)
            for entry in child:
                _check_entry(entry, scope, just, used, seen, issues)
    else:
        issues.append(f"{label}: unknown rules root <{kind}> (fail closed)")


def validate(manifest_text, rules_texts=None, config=None):
    """Return a list of issue strings; empty means the gate passes."""
    issues = []
    just = _load_justifications(config, issues)
    used = set()
    root = _parse_xml(manifest_text, "manifest", issues)
    allow = None
    refs = {}
    if root is not None:
        if _local(root.tag) != "manifest":
            issues.append(f"manifest: root is <{_local(root.tag)}>, "
                          f"expected <manifest>")
        apps = [c for c in root if _local(c.tag) == "application"]
        if len(apps) != 1:
            issues.append(f"manifest: expected exactly one <application>, "
                          f"found {len(apps)}")
        else:
            app = apps[0]
            for k, v in app.attrib.items():
                name = _local(k)
                if name in {"allowBackup", "fullBackupContent",
                            "dataExtractionRules"}:
                    if k != f"{{{ANDROID_NS}}}{name}":
                        issues.append(f"manifest: {name} without android: "
                                      f"namespace (fail closed)")
                    else:
                        refs[name] = v
            raw = refs.get("allowBackup")
            if raw is None:
                issues.append("manifest: android:allowBackup missing; "
                              "implicit default is a broad allow "
                              "(fail closed, state it explicitly)")
            elif raw not in {"true", "false"}:
                issues.append(f"manifest: allowBackup must be true/false, "
                              f"got {raw!r}")
            else:
                allow = raw == "true"
            for name in ("fullBackupContent", "dataExtractionRules"):
                if name in refs and not XML_REF.match(refs[name]):
                    issues.append(f"manifest: {name}={refs[name]!r} is "
                                  f"not an @xml/ reference (fail closed)")
    rules_texts = rules_texts or {}
    if not isinstance(rules_texts, dict):
        issues.append("rules: must map label -> XML text")
        rules_texts = {}
    has_rules_ref = any(n in refs for n in
                        ("fullBackupContent", "dataExtractionRules"))
    if allow is True and not has_rules_ref:
        _need_justification(just, used, "manifest", "*", "allowBackup",
                            "allowBackup=true with no rules file",
                            issues)
    if allow is True and has_rules_ref and not rules_texts:
        issues.append("manifest: rules referenced but no rules file "
                      "supplied to check (fail closed)")
    if allow is False and has_rules_ref:
        issues.append("manifest: allowBackup=false but backup rules are "
                      "referenced; dead rules mislead reviewers "
                      "(fail closed)")
    for label in sorted(rules_texts):
        _check_rules_file(rules_texts[label], label, just, used, issues)
    for key in sorted(set(just) - used):
        issues.append(f"config: stale justification {key} matches no "
                      f"broad/sensitive allow (fail closed)")
    return issues


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--manifest", required=True)
    ap.add_argument("--rules", action="append", default=[],
                    help="rules XML file; repeatable")
    ap.add_argument("--config", help="JSON justifications config")
    args = ap.parse_args(argv)
    try:
        with open(args.manifest, encoding="utf-8") as fh:
            manifest = fh.read()
        rules = {}
        for path in args.rules:
            with open(path, encoding="utf-8") as fh:
                rules[path] = fh.read()
        config = None
        if args.config:
            with open(args.config, encoding="utf-8") as fh:
                config = json.load(fh)
    except (OSError, ValueError) as exc:
        print(f"ERROR: cannot read inputs: {exc}")
        return 2
    issues = validate(manifest, rules, config)
    for issue in issues:
        print(f"ISSUE: {issue}")
    print(f"{'FAIL' if issues else 'OK'}: {len(issues)} issue(s)")
    return 1 if issues else 0


if __name__ == "__main__":
    sys.exit(main())
