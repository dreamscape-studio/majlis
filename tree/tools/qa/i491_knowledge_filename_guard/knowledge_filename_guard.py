#!/usr/bin/env python3
"""I-491: Knowledge filename claims guard for delivery reports.

Read-only, stdlib only.  Scans one or more UTF-8 report files for
claimed Knowledge filenames and fails closed when a claim is unsafe
or self-contradictory:

- a claimed filename whose final extension is not on the allowlist
  (``KNOWLEDGE_FILENAME_DISALLOWED_EXTENSION``) -- double extensions
  are judged by the final one, so ``report.md.exe`` fails;
- an absolute path claim (``KNOWLEDGE_FILENAME_ABSOLUTE_PATH``):
  POSIX ``/x/y.md``, home ``~/y.md``, Windows drive ``C:\\y.md``,
  drive-relative ``C:y.md``, root ``\\y.md`` (single backslash) or
  UNC ``\\\\host\\share\\y.md``;
- a traversal claim (``KNOWLEDGE_FILENAME_TRAVERSAL``): any ``..``
  path component, backslash ``..\\`` included, and percent-encoded
  forms such as ``%2e%2e%2f`` / ``..%2f``;
- the same filename claimed with contradictory sizes
  (``KNOWLEDGE_FILENAME_DUPLICATE_SIZE_CONFLICT``).  Sizes are read
  when they sit immediately beside the name (``NAME.md 1234 بايت``,
  ``NAME.md (1,234 bytes)``, ``"name": "NAME.md", "size": 1234``),
  in Western, Arabic-Indic or Eastern Arabic digits; byte claims
  must match exactly, KB/MB claims get a half-unit rounding
  tolerance.  Names are compared case-insensitively;
- a wildcard or placeholder claim instead of a concrete name
  (``KNOWLEDGE_FILENAME_PLACEHOLDER``) in ANY path component:
  ``I491__*.md``, ``TODO.md``, ``*/report.md``, ``TODO/report.md``,
  ``dir?/report.md``;
- no filename claim at all in the report(s)
  (``KNOWLEDGE_FILENAME_CLAIMS_MISSING``) -- a delivery report that
  names no file fails explicitly instead of passing empty.

Relative paths without ``..`` (``tree/tools/qa/x/guard.py``) and
Arabic filenames are legitimate claims.  URLs, e-mail addresses,
bare domains and version numbers are not filename claims and are
ignored.  Output is a JSON list of codes only (no claimed values).
Exit 0 clean, 1 violations, 2 ``INPUT_UNREADABLE`` (missing file,
corrupt UTF-8, no input path) with no traceback.
"""
import json
import re
import sys
import unicodedata

ALLOWED_EXTENSIONS = {
    "md", "markdown", "txt", "py", "json", "zip", "sha256",
    "png", "jpg", "jpeg", "gif", "webp", "pdf", "csv",
    "toml", "yaml", "yml",
}
# Bare ``word.tld`` tokens are domains, not filename claims.
_TLDS = {"ai", "com", "org", "net", "io", "co", "eg", "dev", "app",
         "me", "info", "edu", "gov", "xyz", "site", "online"}
_PLACEHOLDER_STEMS = {"tbd", "todo", "xxx", "placeholder", "filename",
                      "your-file", "your_file", "example-file"}

# A candidate claim: optional absolute/traversal prefix, optional
# relative directory components, then a basename with an extension.
# ``\w`` is Unicode-aware, so Arabic filenames match.  ``*``/``?``
# are allowed inside so wildcard claims are caught, not skipped.
_CANDIDATE_RE = re.compile(
    r"(?<![\w@.\-/\\%])"
    r"(?P<claim>"
    r"(?:[A-Za-z]:(?:[\\/])?|\\\\|\\|~/|/|\.\.?[\\/])?"
    r"(?:[\w.*%?+\-]+[\\/])*"
    r"[\w.*%?+\-]*\.[A-Za-z][A-Za-z0-9]{1,9}"
    r")"
    r"(?![\w\-])"
)
_ENCODED_TRAVERSAL_RE = re.compile(
    r"(?i)(?:%2e%2e|\.\.)(?:%2f|%5c|/|\\)|(?:%2f|%5c)%2e%2e")

_DIGITS = {}
for _i in range(10):
    _DIGITS[chr(0x660 + _i)] = str(_i)   # Arabic-Indic ٠-٩
    _DIGITS[chr(0x6F0 + _i)] = str(_i)   # Eastern Arabic ۰-۹
_NUM = r"[0-9٠-٩۰-۹][0-9٠-٩۰-۹,٬]*(?:\.[0-9٠-٩۰-۹]+)?"
_UNIT = (r"(?:بايت|كيلوبايت|ميغابايت|bytes?|KiB|MiB|KB|MB|B)")
_SIZE_AFTER_RE = re.compile(
    r"^[\s‏‎`'\"()\[\]{}|:=،,\-–—]{0,6}?"
    r"(?:(?:size|bytes|حجم|الحجم)\s*[:=]?\s*)?"
    r"(?P<num>" + _NUM + r")\s*(?P<unit>" + _UNIT + r")\b",
    re.IGNORECASE)
_SIZE_AFTER_JSON_RE = re.compile(
    r"^[\s\"',]{0,4}(?:size|bytes|حجم)\"?\s*[:=]\s*"
    r"(?P<num>" + _NUM + r")\b",
    re.IGNORECASE)
# ``NAME.md: 1234`` and table rows ``| NAME.md | 1234 |`` carry an
# explicit separator, so a bare number there is a byte-size claim.
_SIZE_AFTER_BARE_RE = re.compile(
    r"^(?:\s*[:=]\s*|\s*\|\s*)(?P<num>" + _NUM + r")(?=\s*(?:\||$|\n))")
_SIZE_BEFORE_RE = re.compile(
    r"(?P<num>" + _NUM + r")\s*(?P<unit>" + _UNIT + r")"
    r"[\s‏‎`'\"()\[\]{}|:=،,\-–—]{0,6}$",
    re.IGNORECASE)
_SIZE_BEFORE_JSON_RE = re.compile(
    r"(?:size|bytes|حجم)\"?\s*[:=]\s*(?P<num>" + _NUM + r")"
    r"[\s\"',]{0,24}$",
    re.IGNORECASE)

_UNIT_SCALE = {"b": 1, "byte": 1, "bytes": 1, "بايت": 1,
               "kb": 1000, "كيلوبايت": 1000, "kib": 1024,
               "mb": 1000 ** 2, "ميغابايت": 1000 ** 2, "mib": 1024 ** 2}


def _to_number(text):
    text = "".join(_DIGITS.get(c, c) for c in text)
    return float(text.replace(",", "").replace("٬", ""))


def _size_near(text, start, end):
    """(bytes, tolerance) for a size claimed beside a name, or None."""
    after = text[end:end + 48]
    m = _SIZE_AFTER_RE.match(after) or _SIZE_AFTER_JSON_RE.match(after) \
        or _SIZE_AFTER_BARE_RE.match(after)
    if m:
        unit = m.groupdict().get("unit") or "B"
        scale = _UNIT_SCALE[unit.lower()] if unit.isascii() else \
            _UNIT_SCALE[unit]
        return _to_number(m.group("num")) * scale, scale / 2
    before = text[max(0, start - 48):start]
    m = _SIZE_BEFORE_RE.search(before) or \
        _SIZE_BEFORE_JSON_RE.search(before)
    if m:
        unit = m.groupdict().get("unit") or "B"
        scale = _UNIT_SCALE[unit.lower()] if unit.isascii() else \
            _UNIT_SCALE[unit]
        return _to_number(m.group("num")) * scale, scale / 2
    return None


def check_report(text):
    """Return the sorted list of violation codes for one report text
    combined with any others already folded into ``text``."""
    text = unicodedata.normalize("NFC", text)
    codes = set()
    sizes = {}          # casefolded basename -> [(bytes, tolerance)]
    claims = 0
    for m in _CANDIDATE_RE.finditer(text):
        claim = m.group("claim")
        # URLs and e-mail addresses are not filename claims.
        window = text[max(0, m.start() - 8):m.start()]
        if "://" in window or window.endswith("@"):
            continue
        basename = re.split(r"[\\/]", claim)[-1]
        stem, _, ext = basename.rpartition(".")
        ext = ext.lower()
        # Bare domain (single dot, known TLD, no path/size) is prose.
        if "/" not in claim and "\\" not in claim and ext in _TLDS \
                and _size_near(text, m.start(), m.end()) is None:
            continue
        claims += 1
        if claim.startswith(("/", "~/", "\\")) or \
                re.match(r"^[A-Za-z]:", claim):
            codes.add("KNOWLEDGE_FILENAME_ABSOLUTE_PATH")
        components = re.split(r"[\\/]", claim)
        if ".." in components or _ENCODED_TRAVERSAL_RE.search(claim):
            codes.add("KNOWLEDGE_FILENAME_TRAVERSAL")
        if any("*" in comp or "?" in comp or
               comp.rpartition(".")[0].casefold() in _PLACEHOLDER_STEMS
               or comp.casefold() in _PLACEHOLDER_STEMS
               for comp in components if comp):
            codes.add("KNOWLEDGE_FILENAME_PLACEHOLDER")
        if ext not in ALLOWED_EXTENSIONS:
            codes.add("KNOWLEDGE_FILENAME_DISALLOWED_EXTENSION")
        size = _size_near(text, m.start(), m.end())
        if size is not None:
            sizes.setdefault(basename.casefold(), []).append(size)
    if claims == 0:
        codes.add("KNOWLEDGE_FILENAME_CLAIMS_MISSING")
    for entries in sizes.values():
        for i in range(len(entries)):
            for j in range(i + 1, len(entries)):
                (a, tol_a), (b, tol_b) = entries[i], entries[j]
                if abs(a - b) > max(tol_a, tol_b) and \
                        not (tol_a <= 0.5 and tol_b <= 0.5 and a == b):
                    # Byte-exact claims (tolerance 0.5) must be equal.
                    if tol_a > 0.5 or tol_b > 0.5 or a != b:
                        codes.add(
                            "KNOWLEDGE_FILENAME_DUPLICATE_SIZE_CONFLICT")
    return sorted(codes)


def main(argv):
    paths = argv[1:]
    if not paths:
        print(json.dumps(["INPUT_UNREADABLE"]))
        return 2
    texts = []
    for path in paths:
        try:
            with open(path, "rb") as fh:
                texts.append(fh.read().decode("utf-8"))
        except (OSError, UnicodeDecodeError):
            print(json.dumps(["INPUT_UNREADABLE"]))
            return 2
    codes = check_report("\n".join(texts))
    print(json.dumps(codes))
    return 1 if codes else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
