#!/usr/bin/env python3
"""Guard the Majlis spacing scale against drift in Dart and CSS.

Canonical values come from M005-DESIGN-SYSTEM.md section 5 and are kept
in majlis_spacing_tokens.json beside this file: a 4px base unit, the
scale 4/8/12/16/24/32/48, card padding 16, section gap 24, radii
8/12/16, a minimum 44px touch target and a minimum 8px gap between
adjacent targets. The guard extracts named spacing declarations from
Dart and CSS, proves the scale ordering and boundary values, and fails
closed on drift, unknown scale steps, duplicates inside one file,
non-integer or off-grid values, and (with --require-all) missing
tokens.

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

CANONICAL_PATH = Path(__file__).with_name("majlis_spacing_tokens.json")
ALIASES = {
    "cardpadding": "card-padding",
    "sectiongap": "section-gap",
    "radiussmall": "radius-small",
    "radiuscard": "radius-card",
    "radiusdialog": "radius-dialog",
    "touchtargetmin": "touch-target-min",
    "mintouchtarget": "touch-target-min",
    "adjacentgapmin": "adjacent-gap-min",
    "minadjacentgap": "adjacent-gap-min",
}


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
    """Load and strictly validate the canonical spacing file.

    Beyond shape checks this proves the invariants the scale promises:
    strictly increasing steps, every step a multiple of the base unit,
    semantic tokens on the scale, touch target at least 44 and
    adjacent gap at least 8.
    """
    data = json.loads(path.read_text(encoding="utf-8"),
                      object_pairs_hook=_no_duplicate_keys)
    if not isinstance(data, dict):
        raise ValueError("canonical file must be a JSON object")
    unknown = set(data) - {"source", "baseUnit", "scale", "tokens"}
    if unknown:
        raise ValueError(f"unknown top-level keys: {sorted(unknown)}")
    base = data.get("baseUnit")
    scale = data.get("scale")
    tokens = data.get("tokens")
    if base != 4:
        raise ValueError(f"baseUnit must be 4, got {base!r}")
    if (not isinstance(scale, list) or not scale
            or any(type(v) is not int for v in scale)):
        raise ValueError("scale must be a non-empty list of integers")
    if scale != sorted(scale) or len(set(scale)) != len(scale):
        raise ValueError(f"scale must be strictly increasing: {scale}")
    if any(v <= 0 or v % base for v in scale):
        raise ValueError(f"every scale step must be a positive multiple "
                         f"of {base}: {scale}")
    if not isinstance(tokens, dict) or not tokens:
        raise ValueError("canonical file needs a non-empty 'tokens' object")
    for name, value in tokens.items():
        if type(value) is not int:
            raise ValueError(f"token {name} must be an integer, got {value!r}")
        step = re.fullmatch(r"space-(\d+)", name)
        if step and int(step.group(1)) != value:
            raise ValueError(f"token {name} must equal its step {value}")
        if name.startswith(("space-", "radius-")) or name in (
                "card-padding", "section-gap"):
            if value not in scale:
                raise ValueError(f"token {name}={value} is off the scale")
    if tokens.get("touch-target-min", 0) < 44:
        raise ValueError("touch-target-min must be at least 44")
    if tokens.get("adjacent-gap-min", 0) < 8:
        raise ValueError("adjacent-gap-min must be at least 8")
    if not (tokens.get("radius-small", 0) < tokens.get("radius-card", 0)
            < tokens.get("radius-dialog", 0)):
        raise ValueError("radii must increase small < card < dialog")
    return data


def normalize_name(raw: str) -> str | None:
    """Map space4 / spacing-4 / --space-4 / cardPadding to canonical names.

    Returns None when the identifier is not a spacing token name.
    """
    name = raw.strip().lstrip("-")
    name = re.sub(r"^(majlis|token)[-_ ]?", "", name, flags=re.I)
    m = re.fullmatch(r"(?:space|spacing)[-_ ]?(\d+)", name, flags=re.I)
    if m:
        return f"space-{m.group(1)}"
    squashed = re.sub(r"[-_ ]", "", name).lower()
    return ALIASES.get(squashed)


_DART_DECL = re.compile(
    r"(?P<name>[A-Za-z_][A-Za-z0-9_]*)\s*=\s*(?P<value>-?\d+(?:\.\d+)?)\s*;")
_CSS_PROP = re.compile(
    r"--(?P<name>[A-Za-z][A-Za-z0-9_-]*)\s*:\s*(?P<value>[^;]+);")
_CSS_PX = re.compile(r"^(-?\d+(?:\.\d+)?)px$")


def _value_or_finding(token, raw, source):
    value = float(raw)
    if value != int(value):
        return None, Finding("INVALID_VALUE", source,
                             f"{token}={raw} is not a whole pixel value")
    return int(value), None


def extract_dart(text: str, source: str):
    for m in _DART_DECL.finditer(text):
        token = normalize_name(m.group("name"))
        if token is None:
            continue
        value, finding = _value_or_finding(token, m.group("value"), source)
        yield token, value, finding


def extract_css(text: str, source: str):
    for m in _CSS_PROP.finditer(text):
        token = normalize_name(m.group("name"))
        if token is None:
            continue
        raw = m.group("value").strip()
        px = _CSS_PX.match(raw)
        if not px:
            yield token, None, Finding(
                "INVALID_VALUE", source,
                f"{token} value {raw!r} is not a px length")
            continue
        value, finding = _value_or_finding(token, px.group(1), source)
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
    scale = canonical["scale"]
    base = canonical["baseUnit"]
    findings: list[Finding] = []
    seen: dict[str, int] = {}
    for source, text in sources.items():
        in_file: set[str] = set()
        for token, value, finding in extract(text, source):
            if finding is not None:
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
                    f"{token}={value} is not on the Majlis scale {scale}"))
                continue
            if value <= 0 or value % base:
                findings.append(Finding(
                    "OFF_GRID", source,
                    f"{token}={value} is not a positive multiple of {base}"))
                continue
            if token == "touch-target-min" and value < 44:
                findings.append(Finding(
                    "BOUNDARY_VIOLATION", source,
                    f"touch-target-min={value} is below 44"))
                continue
            if token == "adjacent-gap-min" and value < 8:
                findings.append(Finding(
                    "BOUNDARY_VIOLATION", source,
                    f"adjacent-gap-min={value} is below 8"))
                continue
            if value != tokens[token]:
                findings.append(Finding(
                    "TOKEN_DRIFT", source,
                    f"{token}={value}, canonical is {tokens[token]}"))
                continue
            seen[token] = value
    # Ordering proof over whatever scale steps were declared.
    declared = [(int(t.split("-")[1]), seen[t]) for t in seen
                if t.startswith("space-")]
    declared.sort()
    for (step_a, val_a), (step_b, val_b) in zip(declared, declared[1:]):
        if not val_a < val_b:
            findings.append(Finding(
                "ORDER_VIOLATION", "<all sources>",
                f"space-{step_a}={val_a} must be below "
                f"space-{step_b}={val_b}"))
    if require_all:
        for token in sorted(tokens):
            if token not in seen:
                findings.append(Finding(
                    "MISSING_TOKEN", "<all sources>",
                    f"{token} ({tokens[token]}px) not declared anywhere"))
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
    except (OSError, ValueError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2
    for finding in findings:
        print(finding)
    if findings:
        print(f"FAIL: {len(findings)} finding(s)")
        return 1
    print(f"PASS: spacing tokens match canonical scale "
          f"{canonical['scale']} ({len(sources)} source(s))")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
