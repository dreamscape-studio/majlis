"""Majlis typography scale guard (I-165).

Pure, standard-library-only reference guard for the proposed Majlis type
scale. It proves the scale stays strictly ordered and does not break at
boundary values (smallest/largest sizes, tightest/widest step ratios, and
the minimum/maximum supported text-scale factors).

The scale values are a proposal, not official tokens: STUDIO.md fixes the
navy/gold identity and Arabic-first direction but no font sizes. Adoption
or replacement happens at the I-00 integration gate. No font, dependency,
network, or file access is involved.
"""

from __future__ import annotations

import math
from typing import Any

# Boundary contract. Values exactly on a boundary are accepted; anything
# outside is rejected (fail closed) rather than silently clamped.
MIN_SIZE = 11.0
MAX_SIZE = 48.0
MIN_STEP_RATIO = 1.05
MAX_STEP_RATIO = 1.50
MIN_LINE_HEIGHT_RATIO = 1.15
MAX_LINE_HEIGHT_RATIO = 1.70
MIN_TEXT_SCALE = 0.85
MAX_TEXT_SCALE = 2.00
MIN_WEIGHT = 100
MAX_WEIGHT = 900

# Proposed Majlis scale, smallest to largest. Sizes in logical pixels.
MAJLIS_SCALE: tuple[dict[str, Any], ...] = (
    {"name": "caption", "size": 12.0, "line_height": 18.0, "weight": 400},
    {"name": "bodySmall", "size": 14.0, "line_height": 21.0, "weight": 400},
    {"name": "body", "size": 16.0, "line_height": 24.0, "weight": 400},
    {"name": "titleSmall", "size": 20.0, "line_height": 28.0, "weight": 600},
    {"name": "title", "size": 24.0, "line_height": 32.0, "weight": 700},
    {"name": "headline", "size": 32.0, "line_height": 40.0, "weight": 700},
    {"name": "display", "size": 40.0, "line_height": 48.0, "weight": 700},
)


def _finite_number(value: Any, field: str) -> float:
    """Return value as float, rejecting bool/str/None/NaN/infinity."""
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{field} must be a real number, got {value!r}")
    number = float(value)
    if not math.isfinite(number):
        raise ValueError(f"{field} must be finite, got {value!r}")
    return number


def validate_step(step: Any, index: int) -> dict[str, Any]:
    """Validate one scale step and return it normalized."""
    if not isinstance(step, dict):
        raise ValueError(f"step {index} must be a dict, got {step!r}")
    name = step.get("name")
    if not isinstance(name, str) or not name.strip() or name != name.strip():
        raise ValueError(f"step {index} name must be a trimmed non-empty string")
    size = _finite_number(step.get("size"), f"{name}.size")
    if not MIN_SIZE <= size <= MAX_SIZE:
        raise ValueError(
            f"{name}.size {size} outside [{MIN_SIZE}, {MAX_SIZE}]"
        )
    line_height = _finite_number(step.get("line_height"), f"{name}.line_height")
    ratio = line_height / size
    if not MIN_LINE_HEIGHT_RATIO <= ratio <= MAX_LINE_HEIGHT_RATIO:
        raise ValueError(
            f"{name}.line_height ratio {ratio:.4f} outside "
            f"[{MIN_LINE_HEIGHT_RATIO}, {MAX_LINE_HEIGHT_RATIO}]"
        )
    weight = step.get("weight")
    if (
        isinstance(weight, bool)
        or not isinstance(weight, int)
        or not MIN_WEIGHT <= weight <= MAX_WEIGHT
        or weight % 100 != 0
    ):
        raise ValueError(
            f"{name}.weight must be an int multiple of 100 in "
            f"[{MIN_WEIGHT}, {MAX_WEIGHT}], got {weight!r}"
        )
    return {"name": name, "size": size, "line_height": line_height, "weight": weight}


def validate_scale(scale: Any) -> list[dict[str, Any]]:
    """Validate a whole scale: unique names, strictly increasing sizes,
    and every adjacent step ratio inside the boundary contract."""
    if isinstance(scale, (str, bytes)) or not isinstance(scale, (list, tuple)):
        raise ValueError(f"scale must be a list or tuple of steps, got {scale!r}")
    if len(scale) < 2:
        raise ValueError("scale needs at least two steps to prove ordering")
    steps = [validate_step(step, i) for i, step in enumerate(scale)]
    names = [step["name"] for step in steps]
    if len(set(names)) != len(names):
        raise ValueError(f"duplicate step names: {names}")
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


def scaled_size(size: Any, text_scale: Any) -> float:
    """Apply a user text-scale factor to one size.

    The factor is accepted only inside [MIN_TEXT_SCALE, MAX_TEXT_SCALE]
    inclusive; out-of-range, bool, string, NaN, and infinite factors raise
    ValueError instead of being clamped silently.
    """
    base = _finite_number(size, "size")
    if not MIN_SIZE <= base <= MAX_SIZE:
        raise ValueError(f"size {base} outside [{MIN_SIZE}, {MAX_SIZE}]")
    factor = _finite_number(text_scale, "text_scale")
    if not MIN_TEXT_SCALE <= factor <= MAX_TEXT_SCALE:
        raise ValueError(
            f"text_scale {factor} outside [{MIN_TEXT_SCALE}, {MAX_TEXT_SCALE}]"
        )
    return base * factor


def apply_text_scale(scale: Any, text_scale: Any) -> list[dict[str, Any]]:
    """Return the validated scale with every size/line-height scaled.

    Ordering is preserved at both boundary factors because every step is
    multiplied by the same positive factor; the result is re-checked for
    strict increase before it is returned.
    """
    steps = validate_scale(scale)
    factor = _finite_number(text_scale, "text_scale")
    if not MIN_TEXT_SCALE <= factor <= MAX_TEXT_SCALE:
        raise ValueError(
            f"text_scale {factor} outside [{MIN_TEXT_SCALE}, {MAX_TEXT_SCALE}]"
        )
    scaled = [
        {
            "name": step["name"],
            "size": step["size"] * factor,
            "line_height": step["line_height"] * factor,
            "weight": step["weight"],
        }
        for step in steps
    ]
    for previous, current in zip(scaled, scaled[1:]):
        if current["size"] <= previous["size"]:
            raise ValueError("scaled sizes lost strict ordering")
    return scaled
