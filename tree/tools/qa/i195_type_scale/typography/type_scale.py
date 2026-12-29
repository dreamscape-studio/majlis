"""Majlis type-scale guard (I-195).

Pure, standard-library-only reference guard for the proposed Majlis type
scale in M005-DESIGN-SYSTEM.md section 4: screen title 22 bold, section
title 17 bold, body 15, secondary 13, caption/badge 12, no UI text below
12, line height 1.6 for Arabic body text and 1.35 for headings.

The values are a proposal, not official tokens (``official_tokens`` is
false in the JSON twin); adoption or replacement happens at the I-00
integration gate. No font, dependency, network, or account is involved.

Fail-closed contract: unknown step names, extra or missing keys, bool,
strings, None, NaN, and infinities are rejected with ValueError instead
of being defaulted, dropped, or clamped silently. Step-name uniqueness
is case-insensitive, so two names differing only by case cannot both
enter a scale. A user text-scale factor below 1.0 is rejected because it
would push the 12px caption step under the M-005 floor; scaled results
are re-checked for strict ordering and unchanged line-height ratios,
while their absolute sizes are deliberately not re-validated as base
sizes (a 2.00 factor legitimately takes the screen title to 44px).
"""

from __future__ import annotations

import json
import math
import sys
from typing import Any

MIN_SIZE = 12.0  # M-005 section 4: no UI text smaller than 12.
MAX_SIZE = 22.0  # Largest proposed step (screen title).
MIN_STEP_RATIO = 1.05
MAX_STEP_RATIO = 1.35
TEXT_LINE_HEIGHT = (1.50, 1.70)  # Proposed 1.6 for Arabic body text.
HEADING_LINE_HEIGHT = (1.25, 1.45)  # Proposed 1.35 for headings.
MIN_TEXT_SCALE = 1.00  # Below 1.0 the caption step breaks the 12px floor.
MAX_TEXT_SCALE = 2.00
ALLOWED_WEIGHTS = (400, 700)  # M-005: one Arabic family, normal + bold.
ROLES = ("text", "heading")
STEP_KEYS = frozenset({"name", "role", "size", "line_height_ratio", "weight"})
DOCUMENT_KEYS = frozenset({"official_tokens", "source", "unit", "steps"})

# Proposed Majlis scale, smallest to largest, sizes in logical pixels.
MAJLIS_TYPE_SCALE: tuple[dict[str, Any], ...] = (
    {"name": "caption", "role": "text", "size": 12.0,
     "line_height_ratio": 1.6, "weight": 400},
    {"name": "secondary", "role": "text", "size": 13.0,
     "line_height_ratio": 1.6, "weight": 400},
    {"name": "body", "role": "text", "size": 15.0,
     "line_height_ratio": 1.6, "weight": 400},
    {"name": "sectionTitle", "role": "heading", "size": 17.0,
     "line_height_ratio": 1.35, "weight": 700},
    {"name": "screenTitle", "role": "heading", "size": 22.0,
     "line_height_ratio": 1.35, "weight": 700},
)


def _finite_number(value: Any, field: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{field} must be a real number, got {value!r}")
    number = float(value)
    if not math.isfinite(number):
        raise ValueError(f"{field} must be finite, got {value!r}")
    return number


def validate_step(step: Any, index: int) -> dict[str, Any]:
    """Validate one step and return it normalized with line_height."""
    if not isinstance(step, dict):
        raise ValueError(f"step {index} must be a dict, got {step!r}")
    keys = frozenset(step)
    if keys != STEP_KEYS:
        raise ValueError(
            f"step {index} keys must be exactly {sorted(STEP_KEYS)}, "
            f"got {sorted(keys)}"
        )
    name = step["name"]
    if not isinstance(name, str) or not name.strip() or name != name.strip():
        raise ValueError(f"step {index} name must be a trimmed non-empty string")
    role = step["role"]
    if role not in ROLES:
        raise ValueError(f"{name}.role must be one of {ROLES}, got {role!r}")
    size = _finite_number(step["size"], f"{name}.size")
    if not MIN_SIZE <= size <= MAX_SIZE:
        raise ValueError(f"{name}.size {size} outside [{MIN_SIZE}, {MAX_SIZE}]")
    ratio = _finite_number(step["line_height_ratio"], f"{name}.line_height_ratio")
    low, high = TEXT_LINE_HEIGHT if role == "text" else HEADING_LINE_HEIGHT
    if not low <= ratio <= high:
        raise ValueError(
            f"{name}.line_height_ratio {ratio} outside [{low}, {high}] "
            f"for role {role}"
        )
    weight = step["weight"]
    if isinstance(weight, bool) or not isinstance(weight, int) \
            or weight not in ALLOWED_WEIGHTS:
        raise ValueError(
            f"{name}.weight must be one of {ALLOWED_WEIGHTS}, got {weight!r}"
        )
    expected_weight = 700 if role == "heading" else 400
    if weight != expected_weight:
        raise ValueError(
            f"{name}.weight {weight} does not match role {role} "
            f"(expected {expected_weight})"
        )
    return {
        "name": name,
        "role": role,
        "size": size,
        "line_height_ratio": ratio,
        "line_height": size * ratio,
        "weight": weight,
    }


def validate_scale(scale: Any) -> list[dict[str, Any]]:
    """Validate a whole scale: exact keys per step, case-insensitively
    unique names, strictly increasing sizes, bounded step ratios."""
    if isinstance(scale, (str, bytes)) or not isinstance(scale, (list, tuple)):
        raise ValueError(f"scale must be a list or tuple of steps, got {scale!r}")
    if len(scale) < 2:
        raise ValueError("scale needs at least two steps to prove ordering")
    steps = [validate_step(step, i) for i, step in enumerate(scale)]
    folded = [step["name"].casefold() for step in steps]
    if len(set(folded)) != len(folded):
        raise ValueError(f"duplicate step names (case-insensitive): {folded}")
    for previous, current in zip(steps, steps[1:]):
        if current["size"] <= previous["size"]:
            raise ValueError(
                f"sizes must strictly increase: {previous['name']} "
                f"{previous['size']} then {current['name']} {current['size']}"
            )
        ratio = current["size"] / previous["size"]
        if not MIN_STEP_RATIO <= ratio <= MAX_STEP_RATIO:
            raise ValueError(
                f"step ratio {previous['name']}->{current['name']} "
                f"{ratio:.4f} outside [{MIN_STEP_RATIO}, {MAX_STEP_RATIO}]"
            )
    return steps


def get_step(name: Any, scale: Any = MAJLIS_TYPE_SCALE) -> dict[str, Any]:
    """Look a step up by exact name; unknown names fail closed."""
    if not isinstance(name, str) or not name.strip() or name != name.strip():
        raise ValueError(f"step name must be a trimmed non-empty string, got {name!r}")
    for step in validate_scale(scale):
        if step["name"] == name:
            return step
    raise ValueError(f"unknown type-scale step: {name!r}")


def apply_text_scale(scale: Any, text_scale: Any) -> list[dict[str, Any]]:
    """Return the validated scale at a user text-scale factor in
    [1.00, 2.00]. Ordering and line-height ratios are re-checked on the
    scaled result; absolute scaled sizes are not base sizes and are not
    re-validated against [MIN_SIZE, MAX_SIZE]."""
    steps = validate_scale(scale)
    factor = _finite_number(text_scale, "text_scale")
    if not MIN_TEXT_SCALE <= factor <= MAX_TEXT_SCALE:
        raise ValueError(
            f"text_scale {factor} outside [{MIN_TEXT_SCALE}, {MAX_TEXT_SCALE}]"
        )
    scaled = [
        {**step, "size": step["size"] * factor,
         "line_height": step["line_height"] * factor}
        for step in steps
    ]
    for previous, current in zip(scaled, scaled[1:]):
        if current["size"] <= previous["size"]:
            raise ValueError("scaled sizes lost strict ordering")
    for step in scaled:
        if not math.isclose(step["line_height"] / step["size"],
                            step["line_height_ratio"], rel_tol=1e-9):
            raise ValueError(f"scaled {step['name']} line-height ratio drifted")
    return scaled


def validate_document(document: Any) -> list[dict[str, Any]]:
    """Validate the JSON twin: exact top-level keys, proposal flag off."""
    if not isinstance(document, dict):
        raise ValueError(f"document must be a dict, got {document!r}")
    keys = frozenset(document)
    if keys != DOCUMENT_KEYS:
        raise ValueError(
            f"document keys must be exactly {sorted(DOCUMENT_KEYS)}, "
            f"got {sorted(keys)}"
        )
    if document["official_tokens"] is not False:
        raise ValueError("official_tokens must be false until the I-00 gate")
    if document["unit"] != "logical pixels":
        raise ValueError(f"unit must be 'logical pixels', got {document['unit']!r}")
    if not isinstance(document["source"], str) or not document["source"].strip():
        raise ValueError("source must be a non-empty string")
    return validate_scale(document["steps"])


def _reject_constant(value: str) -> Any:
    raise ValueError(f"non-finite JSON constant not allowed: {value}")


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print("usage: python3 type_scale.py majlis_type_scale.json", file=sys.stderr)
        return 2
    try:
        with open(argv[1], encoding="utf-8") as handle:
            document = json.load(handle, parse_constant=_reject_constant)
        steps = validate_document(document)
    except (OSError, ValueError) as error:
        print(f"FAIL: {error}", file=sys.stderr)
        return 1
    for step in steps:
        print(
            f"{step['name']}: {step['size']:g}px/{step['line_height']:g}px "
            f"weight {step['weight']} ({step['role']})"
        )
    print("OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
