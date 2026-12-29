"""I-184 spacing-scale guard (pure Python, standard library only).

Fail-closed contract for a strictly increasing spacing scale, linked to the
existing M-005 design rule (M005-DESIGN-SYSTEM.md section 5): a 4px base unit
and a proposed scale of 4, 8, 12, 16, 24, 32, 48, with card padding 16 and
section separation 24. These values are proposed, not official tokens;
adoption stays with the I-00 gate. Nothing here claims official-token status.
"""

from __future__ import annotations

import json
import math
import re
import sys
from collections.abc import Mapping

BASE_UNIT = 4.0
MIN_VALUE = 4.0
MAX_VALUE = 96.0
MIN_STEP_RATIO = 1.25
MAX_STEP_RATIO = 2.0
MIN_STEPS = 2

# Proposed scale mirroring M-005 section 5; NOT official tokens.
DEFAULT_SCALE = {
    "xs": 4,
    "sm": 8,
    "md": 12,
    "lg": 16,
    "xl": 24,
    "xxl": 32,
    "xxxl": 48,
}

_NAME_RE = re.compile(r"^[a-z][a-z0-9_]*$")


class SpacingError(ValueError):
    """Raised when a spacing scale or lookup violates the contract."""


def _check_number(name, value):
    if isinstance(value, bool) or value is None or isinstance(value, str):
        raise SpacingError(f"{name}: value must be a number, got {type(value).__name__}")
    if not isinstance(value, (int, float)):
        raise SpacingError(f"{name}: value must be a number, got {type(value).__name__}")
    number = float(value)
    if math.isnan(number) or math.isinf(number):
        raise SpacingError(f"{name}: value must be finite, got {value!r}")
    if number <= 0:
        raise SpacingError(f"{name}: value must be positive, got {number}")
    if number < MIN_VALUE or number > MAX_VALUE:
        raise SpacingError(f"{name}: value {number} outside [{MIN_VALUE}, {MAX_VALUE}]")
    units = number / BASE_UNIT
    if units != int(units):
        raise SpacingError(
            f"{name}: value {number} is not a multiple of the {BASE_UNIT:g}px base unit"
        )
    return number


def validate_spacing_scale(scale):
    """Validate *scale* and return it as an ordered dict of floats.

    Fail-closed: rejects non-mappings, too few steps, bad or duplicate
    names, bool/text/None/NaN/infinite values, non-positive or out-of-bound
    values, values off the 4px base grid, non-increasing steps, and step
    ratios outside [MIN_STEP_RATIO, MAX_STEP_RATIO].
    """
    if isinstance(scale, bool) or not isinstance(scale, Mapping):
        raise SpacingError(f"scale must be a mapping, got {type(scale).__name__}")
    items = list(scale.items())
    if len(items) < MIN_STEPS:
        raise SpacingError(f"scale needs at least {MIN_STEPS} steps, got {len(items)}")
    seen = set()
    result = {}
    previous_name = None
    previous_value = None
    for name, value in items:
        if not isinstance(name, str) or not _NAME_RE.match(name):
            raise SpacingError(f"invalid step name: {name!r}")
        if name in seen:
            raise SpacingError(f"duplicate step name: {name}")
        seen.add(name)
        number = _check_number(name, value)
        if previous_value is not None:
            if number <= previous_value:
                raise SpacingError(
                    f"{name}: {number} must strictly exceed {previous_name}={previous_value}"
                )
            ratio = number / previous_value
            if ratio < MIN_STEP_RATIO or ratio > MAX_STEP_RATIO:
                raise SpacingError(
                    f"{previous_name}->{name}: step ratio {ratio:.4f} outside "
                    f"[{MIN_STEP_RATIO}, {MAX_STEP_RATIO}]"
                )
        result[name] = number
        previous_name, previous_value = name, number
    return result


def step_ratios(scale):
    """Return [(from_name, to_name, ratio), ...] for a validated scale."""
    validated = validate_spacing_scale(scale)
    entries = list(validated.items())
    return [
        (entries[i][0], entries[i + 1][0], entries[i + 1][1] / entries[i][1])
        for i in range(len(entries) - 1)
    ]


def spacing_value(name, scale=None):
    """Look up *name* in *scale* (default: DEFAULT_SCALE); unknown names fail."""
    if not isinstance(name, str) or not _NAME_RE.match(name):
        raise SpacingError(f"invalid step name: {name!r}")
    validated = validate_spacing_scale(DEFAULT_SCALE if scale is None else scale)
    if name not in validated:
        raise SpacingError(f"unknown spacing step: {name}")
    return validated[name]


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if len(argv) != 1:
        print("usage: spacing.py <scale.json>", file=sys.stderr)
        return 2
    try:
        with open(argv[0], encoding="utf-8") as handle:
            data = json.load(handle)
    except (OSError, ValueError) as exc:
        print(f"error: cannot read scale: {exc}", file=sys.stderr)
        return 2
    scale = data.get("scale", data) if isinstance(data, dict) else data
    try:
        validated = validate_spacing_scale(scale)
    except SpacingError as exc:
        print(f"FAIL: {exc}")
        return 1
    for name, value in validated.items():
        print(f"{name}: {value:g}")
    print("OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
