"""Reject bidirectional control characters in Majlis source text.

The embedding and override controls U+202A through U+202E and the
isolate controls U+2066 through U+2069 can reorder displayed text
away from its logical order, so they are not allowed in checked
.dart, .arb, or .md documents. This module reads document text
supplied by its caller and names the file, line, column, and code
point of every occurrence; it performs no network access.

Result codes from the command line: 0 clean, 1 controls found,
2 an input could not be read or has an unsupported type.
"""

from pathlib import Path

ALLOWED_SUFFIXES = (".dart", ".arb", ".md")
CONTROL_RANGES = ((0x202A, 0x202E), (0x2066, 0x2069))
CONTROL_NAMES = {
    0x202A: "LEFT-TO-RIGHT EMBEDDING",
    0x202B: "RIGHT-TO-LEFT EMBEDDING",
    0x202C: "POP DIRECTIONAL FORMATTING",
    0x202D: "LEFT-TO-RIGHT OVERRIDE",
    0x202E: "RIGHT-TO-LEFT OVERRIDE",
    0x2066: "LEFT-TO-RIGHT ISOLATE",
    0x2067: "RIGHT-TO-LEFT ISOLATE",
    0x2068: "FIRST STRONG ISOLATE",
    0x2069: "POP DIRECTIONAL ISOLATE",
}


def is_control(character):
    code = ord(character)
    return any(low <= code <= high for low, high in CONTROL_RANGES)


def scan_text(label, text):
    """Return one problem string per control character in text."""
    problems = []
    for line_number, line in enumerate(text.splitlines(), start=1):
        for column, character in enumerate(line, start=1):
            if is_control(character):
                code = ord(character)
                problems.append(
                    "BIDI_CONTROL " + label + ":" + str(line_number)
                    + ":" + str(column) + " U+%04X " % code
                    + CONTROL_NAMES[code])
    return problems


def scan_documents(documents):
    """Scan {label: text}; labels must end .dart, .arb, or .md."""
    problems = []
    for label, text in documents.items():
        if not label.endswith(ALLOWED_SUFFIXES):
            raise ValueError("unsupported document type: " + label
                             + " (want .dart, .arb, or .md)")
        problems.extend(scan_text(label, text))
    return problems


def run(arguments):
    if not arguments:
        print("usage: bidi_control_check.py file.dart|file.arb|file.md ...")
        return 2
    try:
        documents = {}
        for path in arguments:
            documents[path] = Path(path).read_text(encoding="utf-8")
        problems = scan_documents(documents)
    except (OSError, UnicodeDecodeError, ValueError) as error:
        print("could not check: " + str(error))
        return 2
    for problem in problems:
        print(problem)
    if problems:
        print("control characters: " + str(len(problems)))
        return 1
    print("no bidi controls in " + str(len(documents)) + " document(s)")
    return 0


if __name__ == "__main__":
    import sys
    sys.exit(run(sys.argv[1:]))
