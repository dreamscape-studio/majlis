#!/usr/bin/env python3
"""Guard the Majlis corner-radius scale against drift in Dart and CSS.

Canonical values come from M005-DESIGN-SYSTEM.md section 5 and are kept
in majlis_radius_tokens.json beside this file: 8 for small elements,
12 for cards, 16 for dialogs, and a full circle for badges and
avatars. The guard extracts named radius declarations from Dart and
CSS, proves the ordering small < card < dialog, and fails closed on
drift, unknown radius tokens, duplicates inside one file, negative or
fractional values, a non-full value for radius-full, and (with
--require-all) missing tokens.

radius-full accepts the spellings each platform uses for a full
circle: Dart double.infinity or 9999, CSS 9999px or 50%.

Standard library only, no network. Exit codes: 0 = no findings,
1 = findings, 2 = usage / IO / canonical-file error.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import dataclass
from pathlib import Path

CANONICAL_PATH = Path(__file__).with_name("majlis_radius_tokens.json")
ROLES = ("small", "card", "dialog", "full")
FULL_SPELLINGS = {"infinity", "9999", "9999px", "50%"}


@dataclass(frozen=True)
class Finding:
    code: str
    source: str
    detail: str

    def __str__(self) -> str:
        return f"{self.code} {self.source}: {self.detail}"


def _no_duplicate_keys(pairs):
    obj = {}
    for key, value in pairs:
        if key in obj:
            raise ValueError(f"duplicate JSON key: {key!r}")
        obj[key] = value
    return obj


def load_canonical(path: Path = CANONICAL_PATH) -> dict:
    """Load and strictly validate the canonical radius file."""
    data = json.loads(path.read_text(encoding="utf-8"),
                      object_pairs_hook=_no_duplicate_keys)
    if not isinstance(data, dict):
        raise ValueError("canonical file must be a JSON object")
    unknown = set(data) - {"source", "scale", "tokens"}
    if unknown:
        raise ValueError(f"unknown top-level keys: {sorted(unknown)}")
    scale = data.get("scale")
    tokens = data.get("tokens")
    if scale != [8, 12, 16]:
        raise ValueError(f"scale must be [8, 12, 16], got {scale!r}")
    if not isinstance(tokens, dict):
        raise ValueError("canonical file needs a 'tokens' object")
    expected = {f"radius-{r}" for r in ROLES}
    if set(tokens) != expected:
        raise ValueError(f"tokens must be exactly {sorted(expected)}")
    numeric = [tokens[f"radius-{r}"] for r in ROLES[:3]]
    if numeric != scale:
        raise ValueError(f"numeric radii must equal the scale {scale}")
    if tokens["radius-full"] != "full":
        raise ValueError("radius-full must be the 'full' circle token")
    return data


def normalize_name(raw: str) -> str | None:
    """Map radiusSmall / --radius-card / majlisRadiusFull to canonical.

    Returns None when the identifier is not a radius token name.
    """
    name = raw.strip().lstrip("-")
    name = re.sub(r"^(majlis|token)[-_ ]?", "", name, flags=re.I)
    squashed = re.sub(r"[-_ ]", "", name).lower()
    for role in ROLES:
        if squashed in (f"radius{role}", role + "radius"):
            return f"radius-{role}"
    return None


def unknown_radius_name(raw: str) -> str | None:
    """Label a radius-like name whose role is not canonical, else None.

    radiusHuge, --radius-huge, majlisRadiusHuge and hugeRadius are
    radius tokens outside the scale and must fail closed (R1); a bare
    "radius" and non-radius names stay ignored.
    """
    name = raw.strip().lstrip("-")
    name = re.sub(r"^(majlis|token)[-_ ]?", "", name, flags=re.I)
    words = [w.lower() for w in
             re.findall(r"[A-Z]+(?![a-z])|[A-Z][a-z0-9]*|[a-z0-9]+", name)]
    if len(words) < 2:
        return None
    # Generic property names, not scale tokens: borderRadius,
    # --border-radius, borderTopLeftRadius, cornerRadius.
    if words[0] in ("border", "corner") and words[-1] == "radius":
        return None
    if words[0] == "radius":
        return "radius-" + "-".join(words[1:])
    if words[-1] == "radius":
        return "radius-" + "-".join(words[:-1])
    return None


_DART_DECL = re.compile(
    r"(?P<name>[A-Za-z_][A-Za-z0-9_]*)\s*=\s*"
    r"(?P<value>-?\d+(?:\.\d+)?|double\.infinity)\s*;")
_CSS_PROP = re.compile(
    r"--(?P<name>[A-Za-z][A-Za-z0-9_-]*)\s*:\s*(?P<value>[^;]+);")


def _classify(token, raw, source):
    """Return (value, finding): value is int px or the string 'full'."""
    raw = raw.strip().lower()
    if token == "radius-full":
        if raw in FULL_SPELLINGS or raw == "double.infinity":
            return "full", None
        return None, Finding(
            "TOKEN_DRIFT", source,
            f"radius-full={raw[:64]} is not a full-circle spelling "
            f"{sorted(FULL_SPELLINGS)}")
    px = re.fullmatch(r"(-?)(\d+)(?:\.(\d+))?(?:px)?", raw)
    if not px:
        return None, Finding("INVALID_VALUE", source,
                             f"{token} value {raw[:64]!r} is not a px length")
    sign, digits, fraction = px.group(1), px.group(2), px.group(3) or ""
    # Parse textually, never via float/int on unbounded digits: a huge
    # value is a clean finding, not an OverflowError traceback (R2).
    if fraction.strip("0"):
        return None, Finding("INVALID_VALUE", source,
                             f"{token}={raw[:64]} is not a whole pixel value")
    significant = digits.lstrip("0") or "0"
    if sign == "-" and significant != "0":
        shown = f"=-{significant}" if len(significant) <= 6 else " value"
        return None, Finding("BOUNDARY_VIOLATION", source,
                             f"{token}{shown} is negative")
    if len(significant) > 6:
        return None, Finding(
            "TOKEN_DRIFT", source,
            f"{token} value has {len(significant)} digits, far above "
            f"the canonical scale")
    return int(significant), None


def extract_dart(text: str, source: str):
    for m in _DART_DECL.finditer(text):
        token = normalize_name(m.group("name"))
        if token is None:
            unknown = unknown_radius_name(m.group("name"))
            if unknown is not None:
                yield unknown, None, Finding(
                    "UNKNOWN_TOKEN", source,
                    f"{unknown} is not a Majlis radius token")
            continue
        value, finding = _classify(token, m.group("value"), source)
        yield token, value, finding


def extract_css(text: str, source: str):
    for m in _CSS_PROP.finditer(text):
        token = normalize_name(m.group("name"))
        if token is None:
            unknown = unknown_radius_name(m.group("name"))
            if unknown is not None:
                yield unknown, None, Finding(
                    "UNKNOWN_TOKEN", source,
                    f"{unknown} is not a Majlis radius token")
            continue
        raw = m.group("value").strip()
        if token != "radius-full" and not raw.lower().endswith("px"):
            yield token, None, Finding(
                "INVALID_VALUE", source,
                f"{token} value {raw!r} is not a px length")
            continue
        value, finding = _classify(token, raw, source)
        yield token, value, finding


def extract(text: str, source: str):
    if source.endswith(".css"):
        yield from extract_css(text, source)
    elif source.endswith(".dart"):
        yield from extract_dart(text, source)
    else:
        raise ValueError(f"unsupported source type: {source} (want .dart/.css)")


def check(sources: dict[str, str], canonical: dict,
          require_all: bool = False) -> list[Finding]:
    tokens = canonical["tokens"]
    findings: list[Finding] = []
    seen: dict[str, object] = {}
    for source, text in sources.items():
        in_file: set[str] = set()
        for token, value, finding in extract(text, source):
            if finding is not None:
                if finding.code == "UNKNOWN_TOKEN":
                    if token in in_file:
                        continue
                    in_file.add(token)
                findings.append(finding)
                continue
            if token in in_file:
                findings.append(Finding(
                    "DUPLICATE_TOKEN", source,
                    f"{token} defined more than once in this file"))
                continue
            in_file.add(token)
            if token not in tokens:
                findings.append(Finding(
                    "UNKNOWN_TOKEN", source,
                    f"{token}={value} is not a Majlis radius token"))
                continue
            if value != tokens[token]:
                findings.append(Finding(
                    "TOKEN_DRIFT", source,
                    f"{token}={value}, canonical is {tokens[token]}"))
                continue
            seen[token] = value
    declared = [(r, seen[f"radius-{r}"]) for r in ROLES[:3]
                if f"radius-{r}" in seen]
    for (role_a, val_a), (role_b, val_b) in zip(declared, declared[1:]):
        if not val_a < val_b:
            findings.append(Finding(
                "ORDER_VIOLATION", "<all sources>",
                f"radius-{role_a}={val_a} must be below "
                f"radius-{role_b}={val_b}"))
    if require_all:
        for token in sorted(tokens):
            if token not in seen:
                findings.append(Finding(
                    "MISSING_TOKEN", "<all sources>",
                    f"{token} ({tokens[token]}) not declared anywhere"))
    return findings


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--require-all", action="store_true",
                        help="fail unless every canonical token is declared")
    parser.add_argument("--canonical", type=Path, default=CANONICAL_PATH)
    parser.add_argument("files", nargs="+", type=Path,
                        help="Dart (.dart) and/or CSS (.css) sources")
    args = parser.parse_args(argv)
    try:
        canonical = load_canonical(args.canonical)
        sources = {str(p): p.read_text(encoding="utf-8") for p in args.files}
        findings = check(sources, canonical, require_all=args.require_all)
    except (OSError, ValueError, OverflowError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2
    for finding in findings:
        print(finding)
    if findings:
        print(f"FAIL: {len(findings)} finding(s)")
        return 1
    print(f"PASS: radius tokens match canonical scale "
          f"{canonical['scale']} + full ({len(sources)} source(s))")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
