#!/usr/bin/env python3
"""I-468 accessibility-receipt guard (stdlib only, receipts only).

Validates declared accessibility receipts. It does not modify any UI and
does not prove a real screen is accessible; it only fails closed when a
receipt is missing, placeholder, internally inconsistent, or below the
declared thresholds.

Exit codes: 0 clean, 1 violations, 2 input unreadable / not a receipt file.
Output is JSON and never echoes input text or secret-looking values.
"""
import json
import math
import re
import sys

PLACEHOLDERS = {"", "tbd", "todo", "xxx", "*", "-", "placeholder", "n/a", "na", "null", "none"}
HEX_RE = re.compile(r"^#[0-9A-Fa-f]{6}$")
SECRET_RE = re.compile(
    r"(api[_-]?key|access[_-]?token|auth[_-]?token|password|passwd|secret|bearer)\s*[:=]\s*\S+"
    r"|\bbearer\s+[A-Za-z0-9._~+/=-]{8,}"
    r"|\bsk-[A-Za-z0-9_-]{8,}"
    r"|\bghp_[A-Za-z0-9]{8,}",
    re.IGNORECASE,
)


class DuplicateKeyError(ValueError):
    """A JSON object repeats a key; the file is rejected, not merged."""


def _object_no_duplicates(pairs):
    obj = {}
    for key, value in pairs:
        if key in obj:
            raise DuplicateKeyError(key)
        obj[key] = value
    return obj
TOP_FIELDS = {"receipts"}
RECEIPT_FIELDS = {
    "id", "surface", "element_id", "text_alternative",
    "contrast", "touch_target", "focus_order", "focus_visible",
}
ALT_FIELDS = {"kind", "value"}
ALT_KINDS = {"label", "alt", "aria-label", "semantics", "content-description"}
CONTRAST_FIELDS = {"ratio", "foreground", "background", "large_text"}
TOUCH_FIELDS = {"width_dp", "height_dp"}

MIN_CONTRAST_NORMAL = 4.5
MIN_CONTRAST_LARGE = 3.0
MIN_TOUCH_DP = 44.0
RATIO_TOLERANCE = 0.05


def is_number(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v)


def is_real_text(v):
    if not isinstance(v, str):
        return False
    s = v.strip()
    if s.lower() in PLACEHOLDERS:
        return False
    if s.startswith("<") and s.endswith(">"):
        return False
    return len(s) > 0


def _luminance(hex_color):
    channels = [int(hex_color[i:i + 2], 16) / 255.0 for i in (1, 3, 5)]
    linear = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in channels]
    return 0.2126 * linear[0] + 0.7152 * linear[1] + 0.0722 * linear[2]


def contrast_ratio(foreground, background):
    lf, lb = _luminance(foreground), _luminance(background)
    hi, lo = max(lf, lb), min(lf, lb)
    return (hi + 0.05) / (lo + 0.05)


def _safe_label(value):
    """Never echo a secret-looking identifier or field name in output."""
    if isinstance(value, str) and SECRET_RE.search(value):
        return None
    return value


def _scan_secrets(value, path, violations, receipt_id):
    if isinstance(value, str):
        if SECRET_RE.search(value):
            violations.append({"code": "SECRET_LITERAL", "receipt_id": _safe_label(receipt_id), "field": path if not SECRET_RE.search(path) else "[redacted]"})
    elif isinstance(value, dict):
        for k, v in value.items():
            if isinstance(k, str) and SECRET_RE.search(k):
                violations.append({"code": "SECRET_LITERAL", "receipt_id": _safe_label(receipt_id), "field": "[redacted]"})
            _scan_secrets(v, f"{path}.{k}", violations, receipt_id)
    elif isinstance(value, list):
        for i, v in enumerate(value):
            _scan_secrets(v, f"{path}[{i}]", violations, receipt_id)


def validate(data):
    """Return (checked_count, violations list). Raises ValueError for
    structurally invalid input that is not a receipt file at all."""
    if not isinstance(data, dict):
        raise ValueError("top level must be an object")
    violations = []
    for key in data:
        if key not in TOP_FIELDS:
            violations.append({"code": "UNKNOWN_FIELD", "receipt_id": None, "field": _safe_label(key) or "[redacted]"})
    receipts = data.get("receipts")
    if not isinstance(receipts, list) or not receipts:
        raise ValueError("receipts must be a non-empty list")

    seen_ids = set()
    seen_elements = set()
    seen_focus = set()

    for idx, r in enumerate(receipts):
        if not isinstance(r, dict):
            violations.append({"code": "RECEIPT_NOT_OBJECT", "receipt_id": None, "field": f"receipts[{idx}]"})
            continue
        rid = _safe_label(r.get("id")) if is_real_text(r.get("id")) else None
        _scan_secrets(r, f"receipts[{idx}]", violations, rid)

        for key in r:
            if key not in RECEIPT_FIELDS:
                violations.append({"code": "UNKNOWN_FIELD", "receipt_id": rid, "field": _safe_label(key) or "[redacted]"})
        for field in sorted(RECEIPT_FIELDS):
            if field not in r:
                violations.append({"code": "MISSING_FIELD", "receipt_id": rid, "field": field})

        # Identity: real, trimmed-unique ids.
        if "id" in r:
            if not is_real_text(r["id"]):
                violations.append({"code": "ID_PLACEHOLDER", "receipt_id": None, "field": "id"})
            elif r["id"].strip() in seen_ids:
                violations.append({"code": "ID_DUPLICATE", "receipt_id": rid, "field": "id"})
            else:
                seen_ids.add(r["id"].strip())
        surface = r.get("surface")
        element = r.get("element_id")
        if "surface" in r and not is_real_text(surface):
            violations.append({"code": "SURFACE_PLACEHOLDER", "receipt_id": rid, "field": "surface"})
        if "element_id" in r and not is_real_text(element):
            violations.append({"code": "ELEMENT_PLACEHOLDER", "receipt_id": rid, "field": "element_id"})
        if is_real_text(surface) and is_real_text(element):
            key = (surface.strip(), element.strip())
            if key in seen_elements:
                violations.append({"code": "ELEMENT_DUPLICATE", "receipt_id": rid, "field": "element_id"})
            else:
                seen_elements.add(key)

        # Text alternative.
        alt = r.get("text_alternative")
        if isinstance(alt, str):
            alt = {"kind": "label", "value": alt}
        if "text_alternative" in r:
            if not isinstance(alt, dict):
                violations.append({"code": "TEXT_ALTERNATIVE_INVALID", "receipt_id": rid, "field": "text_alternative"})
            else:
                for key in alt:
                    if key not in ALT_FIELDS:
                        violations.append({"code": "UNKNOWN_FIELD", "receipt_id": rid, "field": f"text_alternative.{_safe_label(key) or '[redacted]'}"})
                if alt.get("kind") not in ALT_KINDS:
                    violations.append({"code": "TEXT_ALTERNATIVE_KIND_INVALID", "receipt_id": rid, "field": "text_alternative.kind"})
                if not is_real_text(alt.get("value")):
                    violations.append({"code": "TEXT_ALTERNATIVE_PLACEHOLDER", "receipt_id": rid, "field": "text_alternative.value"})
                elif is_real_text(element) and alt["value"].strip().casefold() == element.strip().casefold():
                    violations.append({"code": "TEXT_ALTERNATIVE_EQUALS_ELEMENT_ID", "receipt_id": rid, "field": "text_alternative.value"})

        # Contrast: declared ratio must match the WCAG ratio of the two
        # declared colours and clear the threshold for its text size.
        con = r.get("contrast")
        if "contrast" in r:
            if not isinstance(con, dict):
                violations.append({"code": "CONTRAST_INVALID", "receipt_id": rid, "field": "contrast"})
            else:
                for key in con:
                    if key not in CONTRAST_FIELDS:
                        violations.append({"code": "UNKNOWN_FIELD", "receipt_id": rid, "field": f"contrast.{_safe_label(key) or '[redacted]'}"})
                fg, bg = con.get("foreground"), con.get("background")
                ratio = con.get("ratio")
                if "large_text" not in con:
                    violations.append({"code": "MISSING_FIELD", "receipt_id": rid, "field": "contrast.large_text"})
                large = con.get("large_text", False)
                if "large_text" in con and not isinstance(large, bool):
                    violations.append({"code": "CONTRAST_LARGE_TEXT_INVALID", "receipt_id": rid, "field": "contrast.large_text"})
                    large = False
                fg_ok = isinstance(fg, str) and bool(HEX_RE.match(fg))
                bg_ok = isinstance(bg, str) and bool(HEX_RE.match(bg))
                if not fg_ok:
                    violations.append({"code": "CONTRAST_FOREGROUND_INVALID", "receipt_id": rid, "field": "contrast.foreground"})
                if not bg_ok:
                    violations.append({"code": "CONTRAST_BACKGROUND_INVALID", "receipt_id": rid, "field": "contrast.background"})
                if fg_ok and bg_ok and fg.lower() == bg.lower():
                    violations.append({"code": "CONTRAST_SAME_COLOUR", "receipt_id": rid, "field": "contrast"})
                if not is_number(ratio):
                    violations.append({"code": "CONTRAST_RATIO_INVALID", "receipt_id": rid, "field": "contrast.ratio"})
                else:
                    threshold = MIN_CONTRAST_LARGE if large else MIN_CONTRAST_NORMAL
                    if ratio < threshold:
                        violations.append({"code": "CONTRAST_BELOW_THRESHOLD", "receipt_id": rid, "field": "contrast.ratio"})
                    if fg_ok and bg_ok:
                        computed = contrast_ratio(fg, bg)
                        if computed < threshold and ratio >= threshold:
                            violations.append({"code": "CONTRAST_BELOW_THRESHOLD", "receipt_id": rid, "field": "contrast.ratio"})
                        if abs(computed - ratio) > RATIO_TOLERANCE:
                            violations.append({"code": "CONTRAST_RATIO_MISMATCH", "receipt_id": rid, "field": "contrast.ratio"})

        # Touch target.
        touch = r.get("touch_target")
        if "touch_target" in r:
            if not isinstance(touch, dict):
                violations.append({"code": "TOUCH_TARGET_INVALID", "receipt_id": rid, "field": "touch_target"})
            else:
                for key in touch:
                    if key not in TOUCH_FIELDS:
                        violations.append({"code": "UNKNOWN_FIELD", "receipt_id": rid, "field": f"touch_target.{_safe_label(key) or '[redacted]'}"})
                for dim in ("width_dp", "height_dp"):
                    v = touch.get(dim)
                    if not is_number(v):
                        violations.append({"code": "TOUCH_TARGET_INVALID", "receipt_id": rid, "field": f"touch_target.{dim}"})
                    elif v < MIN_TOUCH_DP:
                        violations.append({"code": "TOUCH_TARGET_TOO_SMALL", "receipt_id": rid, "field": f"touch_target.{dim}"})

        # Focus order: positive int, unique per surface, visible focus.
        if "focus_order" in r:
            fo = r["focus_order"]
            if not isinstance(fo, int) or isinstance(fo, bool) or fo < 1:
                violations.append({"code": "FOCUS_ORDER_INVALID", "receipt_id": rid, "field": "focus_order"})
            elif is_real_text(surface):
                key = (surface.strip(), fo)
                if key in seen_focus:
                    violations.append({"code": "FOCUS_ORDER_DUPLICATE", "receipt_id": rid, "field": "focus_order"})
                else:
                    seen_focus.add(key)
        if "focus_visible" in r and r["focus_visible"] is not True:
            violations.append({"code": "FOCUS_NOT_VISIBLE", "receipt_id": rid, "field": "focus_visible"})

    violations.sort(key=lambda v: (v["code"], str(v["receipt_id"]), v["field"]))
    return len(receipts), violations


def main(argv):
    if len(argv) != 2:
        print(json.dumps({"ok": False, "code": "USAGE", "checked": 0, "violations": []}))
        return 2
    try:
        with open(argv[1], "rb") as fh:
            raw = fh.read()
        if not raw.strip():
            raise ValueError("empty")
        data = json.loads(raw.decode("utf-8"), object_pairs_hook=_object_no_duplicates)
        checked, violations = validate(data)
    except DuplicateKeyError:
        print(json.dumps({"ok": False, "code": "DUPLICATE_JSON_KEY", "checked": 0, "violations": []}))
        return 2
    except (OSError, UnicodeDecodeError, json.JSONDecodeError, ValueError):
        print(json.dumps({"ok": False, "code": "INPUT_UNREADABLE", "checked": 0, "violations": []}))
        return 2
    ok = not violations
    print(json.dumps({"ok": ok, "checked": checked, "violations": violations}, ensure_ascii=False))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
