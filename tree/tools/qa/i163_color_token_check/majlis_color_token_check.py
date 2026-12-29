"""Check Majlis navy and gold declarations in Dart and CSS text.

The seven approved values live in majlis_palette_tokens.json, taken
from the colours section of M005-DESIGN-SYSTEM.md. This module reads
declaration text supplied by its caller, compares every navy or gold
entry with the approved palette, and reports each mismatch as a
plain string. It performs no network access.

Result codes from the command line: 0 clean, 1 mismatches found,
2 the palette file or an input could not be read.
"""

import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
PALETTE_FILE = HERE / "majlis_palette_tokens.json"
# A Dart assignment (or arrow getter) whose right-hand side runs to the
# terminating semicolon. Whitespace, including newlines, is tolerated
# everywhere inside the Color forms below.
DART_ASSIGN = re.compile(
    r"(?<![A-Za-z0-9_=<>!])([A-Za-z][A-Za-z0-9_]*)\s*(?:=>|=(?!=))\s*([^;]+?);",
    re.DOTALL)
DART_COLOR = re.compile(
    r"(?:const\s+)?Color\s*\(\s*0[xX]([0-9A-Fa-f]{8})\s*\)$")
DART_ARGB = re.compile(
    r"(?:const\s+)?Color\s*\.\s*fromARGB\s*\(\s*(\d+)\s*,\s*(\d+)\s*,"
    r"\s*(\d+)\s*,\s*(\d+)\s*\)$")
# A CSS custom-property declaration; the final declaration in a block
# may omit its semicolon, so "}" or end of text also terminates it.
CSS_ENTRY = re.compile(
    r"--([A-Za-z][A-Za-z0-9_-]*)\s*:\s*([^;}]+?)(?:;|\}|$)")
HEX_VALUE = re.compile(r"#([0-9A-Fa-f]{3}|[0-9A-Fa-f]{6})$")
RGB_VALUE = re.compile(
    r"rgba?\s*\(\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)\s*"
    r"(?:,\s*([0-9]*\.?[0-9]+)\s*)?\)$")


def _pairs_without_repeats(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("repeated key in palette file: " + key)
        result[key] = value
    return result


def read_palette(text):
    """Parse and validate palette JSON text; return {name: '#RRGGBB'}."""
    document = json.loads(text, object_pairs_hook=_pairs_without_repeats)
    if not isinstance(document, dict):
        raise ValueError("palette file must hold a JSON object")
    extra = sorted(set(document) - {"origin", "palette"})
    if extra:
        raise ValueError("unexpected palette fields: " + ", ".join(extra))
    palette = document.get("palette")
    if not isinstance(palette, dict) or not palette:
        raise ValueError("palette file needs a non-empty palette object")
    approved = {}
    for name, value in palette.items():
        if re.fullmatch(r"(navy|gold)-\d+", name) is None:
            raise ValueError("unexpected palette entry name: " + name)
        if not isinstance(value, str) or re.fullmatch(
                r"#[0-9A-Fa-f]{6}", value) is None:
            raise ValueError("palette entry " + name + " is not #RRGGBB")
        approved[name] = value.upper()
    return approved


def canonical_name(identifier):
    """Return 'navy-950' style names, or None for unrelated identifiers."""
    cleaned = identifier.strip().lstrip("-")
    cleaned = re.sub(r"^(majlis|palette|colour|color)[-_ ]?", "",
                     cleaned, flags=re.IGNORECASE)
    match = re.fullmatch(r"(navy|gold)[-_ ]?(\d+)", cleaned,
                         flags=re.IGNORECASE)
    if match is None:
        return None
    return match.group(1).lower() + "-" + match.group(2)


def _expand_hex(digits):
    digits = digits.upper()
    if len(digits) == 3:
        digits = "".join(ch * 2 for ch in digits)
    return "#" + digits


def _dart_entries(text, label):
    found = []
    for name, raw in DART_ASSIGN.findall(text):
        token = canonical_name(name)
        if token is None:
            continue
        value = raw.strip()
        colour = DART_COLOR.match(value)
        if colour:
            argb = colour.group(1)
            if argb[:2].upper() != "FF":
                found.append((token, None,
                              "NOT_OPAQUE " + label + ": " + token))
            else:
                found.append((token, "#" + argb[2:].upper(), None))
            continue
        argb_match = DART_ARGB.match(value)
        if argb_match:
            channels = [int(argb_match.group(i)) for i in range(1, 5)]
            if any(v > 255 for v in channels):
                found.append((token, None,
                              "BAD_CHANNEL " + label + ": " + token))
            elif channels[0] != 255:
                found.append((token, None,
                              "NOT_OPAQUE " + label + ": " + token))
            else:
                found.append((token,
                              "#%02X%02X%02X" % tuple(channels[1:]), None))
            continue
        # A known navy/gold token declared in a form this checker does
        # not understand must fail closed, never pass silently.
        found.append((token, None,
                      "BAD_VALUE " + label + ": " + token + "=" + value))
    return found


def _css_entries(text, label):
    found = []
    for name, raw in CSS_ENTRY.findall(text):
        token = canonical_name(name)
        if token is None:
            continue
        value = raw.strip()
        hex_match = HEX_VALUE.match(value)
        if hex_match:
            found.append((token, _expand_hex(hex_match.group(1)), None))
            continue
        rgb_match = RGB_VALUE.match(value)
        if rgb_match:
            channels = [int(rgb_match.group(i)) for i in (1, 2, 3)]
            opacity = rgb_match.group(4)
            if any(v > 255 for v in channels):
                found.append((token, None,
                              "BAD_CHANNEL " + label + ": " + token))
            elif opacity is not None and float(opacity) != 1.0:
                found.append((token, None,
                              "NOT_OPAQUE " + label + ": " + token))
            else:
                found.append((token, "#%02X%02X%02X" % tuple(channels),
                              None))
            continue
        found.append((token, None,
                      "BAD_VALUE " + label + ": " + token + "=" + value))
    return found


def entries_for(label, text):
    if label.endswith(".css"):
        return _css_entries(text, label)
    if label.endswith(".dart"):
        return _dart_entries(text, label)
    raise ValueError("only .dart and .css inputs are supported: " + label)


def compare(documents, approved, need_every_token=False):
    """Compare {label: text} documents with the approved palette."""
    problems = []
    confirmed = set()
    for label, text in documents.items():
        seen_here = set()
        for token, value, problem in entries_for(label, text):
            if problem is not None:
                problems.append(problem)
                continue
            if token in seen_here:
                problems.append("REPEATED " + label + ": " + token)
                continue
            seen_here.add(token)
            if token not in approved:
                problems.append("NOT_IN_PALETTE " + label + ": "
                                + token + "=" + value)
            elif value != approved[token]:
                problems.append("DRIFT " + label + ": " + token + "="
                                + value + " approved " + approved[token])
            else:
                confirmed.add(token)
    if need_every_token:
        for token in sorted(approved):
            if token not in confirmed:
                problems.append("ABSENT " + token + " (" + approved[token]
                                + ") declared nowhere")
    return problems


def run(arguments):
    need_every_token = "--require-all" in arguments
    paths = [a for a in arguments if a != "--require-all"]
    if not paths:
        print("usage: majlis_color_token_check.py [--require-all] "
              "file.dart|file.css ...")
        return 2
    try:
        approved = read_palette(PALETTE_FILE.read_text(encoding="utf-8"))
        documents = {}
        for path in paths:
            documents[path] = Path(path).read_text(encoding="utf-8")
        problems = compare(documents, approved, need_every_token)
    except (OSError, ValueError) as error:
        print("could not check: " + str(error))
        return 2
    for problem in problems:
        print(problem)
    if problems:
        print("mismatches: " + str(len(problems)))
        return 1
    print("palette matches in " + str(len(documents)) + " document(s)")
    return 0


if __name__ == "__main__":
    import sys
    sys.exit(run(sys.argv[1:]))
