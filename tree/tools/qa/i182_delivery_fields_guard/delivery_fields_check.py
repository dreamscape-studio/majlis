"""Check that a Majlis delivery report carries its required fields.

A complete report names its task (I-<number>), the delivered package
file, the package size in bytes, the package SHA-256, the test
results, and an explicit NOT TESTED statement. This module reads
report text supplied by its caller and lists every missing or
malformed field; it performs no network access.

Result codes from the command line: 0 complete, 1 fields missing,
2 an input could not be read.
"""

import re
from pathlib import Path

TASK_ID = re.compile(r"\bI-\d+\b")
PACKAGE_NAME = re.compile(r"[\w][\w.-]*\.zip\b")
BYTE_SIZE = re.compile(r"\b\d[\d,]*\s*(?:bytes|بايت)\b")
SHA256 = re.compile(r"\b[0-9a-fA-F]{64}\b")
# A bare fraction is not a test result: delivery reports are full of
# dates such as 12/28. Require test context and an explicit outcome.
TEST_RESULT = re.compile(
    r"(\btests?\b[^\n]{0,60}\b(?:OK|PASS|passed)\b|"
    r"\b\d+\s*/\s*\d+\b[^\n]{0,20}\btests?\b[^\n]{0,20}"
    r"\b(?:OK|PASS|passed)\b|"
    r"(?:اختبارات|اختبار)[^\n]{0,60}(?:OK|PASS|ناجح))",
    re.IGNORECASE)
NOT_TESTED = re.compile(r"NOT TESTED")


def missing_fields(text):
    """Return the list of required fields absent from report text."""
    checks = [
        ("task-id", TASK_ID),
        ("package-name", PACKAGE_NAME),
        ("package-size-bytes", BYTE_SIZE),
        ("package-sha256", SHA256),
        ("test-results", TEST_RESULT),
        ("not-tested", NOT_TESTED),
    ]
    return [name for name, pattern in checks
            if pattern.search(text) is None]


def check_documents(documents):
    """Return problem strings for {label: text} delivery reports."""
    problems = []
    for label, text in documents.items():
        for field in missing_fields(text):
            problems.append("MISSING " + label + ": " + field)
    return problems


def run(arguments):
    if not arguments:
        print("usage: delivery_fields_check.py report.md ...")
        return 2
    try:
        documents = {}
        for path in arguments:
            documents[path] = Path(path).read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as error:
        print("could not read: " + str(error))
        return 2
    problems = check_documents(documents)
    for problem in problems:
        print(problem)
    if problems:
        print("incomplete fields: " + str(len(problems)))
        return 1
    print("delivery fields complete in "
          + str(len(documents)) + " report(s)")
    return 0


if __name__ == "__main__":
    import sys
    sys.exit(run(sys.argv[1:]))
