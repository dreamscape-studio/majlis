"""I-202 keyboard focus-order guard (pure logic, no UI).

Deterministic ordering of focusable elements for Majlis client UI.
No existing screen is modified; callers pass element descriptors and
receive the traversal order. Disabled, hidden, or non-focusable
elements are skipped in the order but still validated, so a duplicate
id or a negative index fails closed even on a skipped element.
"""

from __future__ import annotations

import json
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable, Mapping, Optional, Sequence, Union

__all__ = [
    "FocusElement",
    "FocusOrderError",
    "order_focusable",
    "next_focus",
    "previous_focus",
    "main",
]

_ALLOWED_KEYS = {"id", "index", "enabled", "visible", "focusable"}


class FocusOrderError(ValueError):
    """Fail-closed validation error with a stable machine code."""

    def __init__(self, code: str, message: str) -> None:
        super().__init__(message)
        self.code = code


@dataclass(frozen=True)
class FocusElement:
    id: str
    index: Optional[int] = None
    enabled: bool = True
    visible: bool = True
    focusable: bool = True

    @property
    def traversable(self) -> bool:
        return self.enabled and self.visible and self.focusable


def _validate_id(value: object) -> str:
    if not isinstance(value, str) or not value or value != value.strip():
        raise FocusOrderError(
            "INVALID_ID", "element id must be a non-empty string without surrounding whitespace"
        )
    return value


def _validate_index(value: object) -> Optional[int]:
    if value is None:
        return None
    if isinstance(value, bool) or not isinstance(value, int):
        raise FocusOrderError("INVALID_INDEX", "element index must be an integer or null")
    if value < 0:
        raise FocusOrderError("NEGATIVE_INDEX", "element index must not be negative")
    return value


def _validate_flag(name: str, value: object) -> bool:
    if not isinstance(value, bool):
        raise FocusOrderError("INVALID_ELEMENT", f"element {name} must be a boolean")
    return value


def _coerce(item: Union[FocusElement, Mapping[str, object]]) -> FocusElement:
    if isinstance(item, FocusElement):
        return FocusElement(
            id=_validate_id(item.id),
            index=_validate_index(item.index),
            enabled=_validate_flag("enabled", item.enabled),
            visible=_validate_flag("visible", item.visible),
            focusable=_validate_flag("focusable", item.focusable),
        )
    if not isinstance(item, Mapping):
        raise FocusOrderError("INVALID_ELEMENT", "each element must be an object")
    unknown = set(item) - _ALLOWED_KEYS
    if unknown:
        raise FocusOrderError(
            "INVALID_ELEMENT", f"unknown element keys: {sorted(str(k) for k in unknown)}"
        )
    if "id" not in item:
        raise FocusOrderError("INVALID_ID", "each element requires an id")
    return FocusElement(
        id=_validate_id(item["id"]),
        index=_validate_index(item.get("index")),
        enabled=_validate_flag("enabled", item.get("enabled", True)),
        visible=_validate_flag("visible", item.get("visible", True)),
        focusable=_validate_flag("focusable", item.get("focusable", True)),
    )


def _validated(elements: Iterable[Union[FocusElement, Mapping[str, object]]]) -> list[FocusElement]:
    if isinstance(elements, (str, bytes, Mapping)) or elements is None:
        raise FocusOrderError("INVALID_INPUT", "elements must be a list of element objects")
    try:
        items = list(elements)
    except TypeError:
        raise FocusOrderError("INVALID_INPUT", "elements must be iterable") from None
    coerced = [_coerce(item) for item in items]
    seen: set[str] = set()
    for element in coerced:
        if element.id in seen:
            raise FocusOrderError("DUPLICATE_ID", f"duplicate element id: {element.id}")
        seen.add(element.id)
    return coerced


def order_focusable(
    elements: Iterable[Union[FocusElement, Mapping[str, object]]],
) -> tuple[str, ...]:
    """Return traversable ids in deterministic keyboard order.

    Indexed elements come first, ascending by index; ties keep
    declaration order. Unindexed elements follow in declaration order.
    Disabled, hidden, and non-focusable elements are skipped.
    """
    coerced = _validated(elements)
    traversable = [(pos, el) for pos, el in enumerate(coerced) if el.traversable]
    indexed = sorted(
        (pair for pair in traversable if pair[1].index is not None),
        key=lambda pair: (pair[1].index, pair[0]),
    )
    unindexed = [pair for pair in traversable if pair[1].index is None]
    return tuple(el.id for _, el in indexed + unindexed)


def _step(
    current_id: str,
    elements: Iterable[Union[FocusElement, Mapping[str, object]]],
    delta: int,
    wrap: bool,
) -> Optional[str]:
    if not isinstance(wrap, bool):
        raise FocusOrderError("INVALID_INPUT", "wrap must be a boolean")
    order = order_focusable(elements)
    if current_id not in order:
        raise FocusOrderError(
            "UNKNOWN_ID", f"current id is not in the traversable order: {current_id}"
        )
    pos = order.index(current_id) + delta
    if 0 <= pos < len(order):
        return order[pos]
    if wrap and order:
        return order[pos % len(order)]
    return None


def next_focus(
    current_id: str,
    elements: Iterable[Union[FocusElement, Mapping[str, object]]],
    *,
    wrap: bool = True,
) -> Optional[str]:
    """Id after ``current_id`` in traversal order, or None at the end."""
    return _step(current_id, elements, 1, wrap)


def previous_focus(
    current_id: str,
    elements: Iterable[Union[FocusElement, Mapping[str, object]]],
    *,
    wrap: bool = True,
) -> Optional[str]:
    """Id before ``current_id`` in traversal order, or None at the start."""
    return _step(current_id, elements, -1, wrap)


def _load(path: str) -> Sequence[object]:
    try:
        raw = Path(path).read_text(encoding="utf-8")
    except UnicodeDecodeError:
        raise FocusOrderError(
            "INVALID_INPUT", "input is not valid UTF-8 JSON"
        ) from None
    except OSError as exc:
        raise FocusOrderError("INVALID_INPUT", f"cannot read input: {exc.strerror or exc}") from None
    try:
        data = json.loads(raw)
    except (json.JSONDecodeError, RecursionError, ValueError):
        raise FocusOrderError("INVALID_INPUT", "input is not valid JSON") from None
    if isinstance(data, Mapping):
        if set(data) != {"elements"}:
            raise FocusOrderError("INVALID_INPUT", 'input object must have exactly one key: "elements"')
        data = data["elements"]
    if not isinstance(data, list):
        raise FocusOrderError("INVALID_INPUT", "elements must be a JSON array")
    return data


def main(argv: Optional[Sequence[str]] = None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    if len(args) != 1:
        print(json.dumps({"error": "INVALID_INPUT", "message": "usage: focus_order_guard.py <input.json>"}), file=sys.stderr)
        return 2
    try:
        order = order_focusable(_load(args[0]))  # type: ignore[arg-type]
    except FocusOrderError as exc:
        print(json.dumps({"error": exc.code, "message": str(exc)}), file=sys.stderr)
        return 2
    print(json.dumps({"order": list(order)}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
