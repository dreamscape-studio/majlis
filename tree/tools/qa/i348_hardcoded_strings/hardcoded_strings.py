#!/usr/bin/env python3
"""Scan Dart sources for hardcoded string literals (Majlis l10n QA, I-348).

Stdlib only. Lexes Dart strings (single/double, triple-quoted, raw r'...',
escapes, interpolation markers) while skipping // and nested /* */ comments
and import/export/part directive URIs. Adjacent string literals are reported
separately (each literal is a finding candidate).

Default mode reports *candidates*: literals containing a letter that do not
look like identifiers/keys, paths, URLs, MIME types or asset references.
--all reports every string literal. Generated files (*.g.dart,
*.freezed.dart) are skipped unless --include-generated.

Output: JSON {"files_scanned": n, "count": m, "findings": [
  {"file", "line", "column", "text", "raw", "interpolated"}]} on stdout.
Exit: 0 = no findings, 1 = findings, 2 = bad input (fail-closed).
"""
import argparse
import json
import re
import sys
from pathlib import Path

GENERATED_SUFFIXES = (".g.dart", ".freezed.dart", ".gr.dart")
_IDENT_RE = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")
_SNAKE_RE = re.compile(r"^[a-z][a-z0-9]*(_[a-z0-9]+)+$")
_PATH_RE = re.compile(r"^[\w.\-]+(/[\w.\-]+)+$")
_URL_RE = re.compile(r"^[a-z][a-z0-9+.\-]*://", re.I)
_MIME_RE = re.compile(r"^[a-z]+/[a-z0-9.+\-]+$", re.I)
_ASSET_EXT_RE = re.compile(
    r"\.(png|jpe?g|gif|svg|webp|json|arb|ttf|otf|mp3|mp4|wav|pdf|md|txt|dart)$", re.I)


def is_candidate(text):
    """Heuristic: user-visible text rather than a key/path/identifier."""
    if not any(ch.isalpha() for ch in text):
        return False
    stripped = text.strip()
    if not stripped:
        return False
    if _URL_RE.match(stripped) or _MIME_RE.match(stripped):
        return False
    if _SNAKE_RE.match(stripped) or _IDENT_RE.match(stripped):
        # A bare word with no space could still be UI text ("Save"), but in
        # l10n audits single ASCII identifiers are overwhelmingly keys/enums.
        # Non-ASCII single words (e.g. Arabic) are kept as candidates.
        return any(ord(ch) > 127 for ch in stripped)
    if _PATH_RE.match(stripped) or _ASSET_EXT_RE.search(stripped):
        return False
    return True


def _consume_nested_string(source, j):
    """Return index just past a string literal starting at j (quote or r')."""
    n=len(source); raw=False
    if source[j]=="r" and j+1<n and source[j+1] in "'\"":
        raw=True; j+=1
    quote=source[j]; delim=quote*3 if source.startswith(quote*3,j) else quote
    j+=len(delim)
    while j<n:
        c=source[j]
        if not raw and c=="\\" and j+1<n:
            j+=2; continue
        if not raw and c=="$" and j+1<n and source[j+1]=="{":
            j=_consume_interpolation(source,j); continue
        if source.startswith(delim,j):
            return j+len(delim)
        if len(delim)==1 and c=="\n":
            return j
        j+=1
    return j

def _consume_interpolation(source, j):
    """j at '$' of '${...}'; return index past matching '}', nesting-aware.

    Nested strings (incl. their own interpolation), nested braces and
    comments inside the expression never terminate the outer literal.
    """
    n=len(source); depth=0; j+=1  # at '{'
    while j<n:
        c=source[j]
        if source.startswith("//",j):
            k=source.find("\n",j); j=n if k==-1 else k; continue
        if source.startswith("/*",j):
            d=1; j+=2
            while j<n and d:
                if source.startswith("/*",j): d+=1; j+=2
                elif source.startswith("*/",j): d-=1; j+=2
                else: j+=1
            continue
        if c in "'\"" or (c=="r" and j+1<n and source[j+1] in "'\""):
            j=_consume_nested_string(source,j); continue
        if c=="{": depth+=1
        elif c=="}":
            depth-=1
            if depth==0: return j+1
        j+=1
    return j


def lex_strings(source):
    """Yield dicts {line, column, text, raw, interpolated} for each literal.

    text is the literal's inner content with simple escapes resolved;
    interpolation is kept verbatim (${...} / $name) and flagged.
    Directive URIs (import/export/part) are not yielded.
    """
    i, n = 0, len(source)
    line = 1
    line_start = 0
    # Track whether the current statement began with a directive keyword.
    stmt_prefix = []

    def advance_to(j):
        nonlocal i, line, line_start
        while i < j:
            if source[i] == "\n":
                line += 1
                line_start = i + 1
            i += 1

    while i < n:
        ch = source[i]
        # Comments
        if source.startswith("//", i):
            j = source.find("\n", i)
            advance_to(n if j == -1 else j)
            continue
        if source.startswith("/*", i):
            depth, j = 1, i + 2
            while j < n and depth:
                if source.startswith("/*", j):
                    depth += 1
                    j += 2
                elif source.startswith("*/", j):
                    depth -= 1
                    j += 2
                else:
                    j += 1
            advance_to(j)
            continue
        # String literal (optionally raw)
        raw = False
        start = i
        if ch == "r" and i + 1 < n and source[i + 1] in "'\"":
            raw = True
            i += 1
            ch = source[i]
        if ch in "'\"":
            quote = ch
            triple = source.startswith(quote * 3, i)
            delim = quote * 3 if triple else quote
            s_line, s_col = line, start - line_start + 1
            j = i + len(delim)
            buf = []
            interpolated = False
            closed = False
            while j < n:
                c = source[j]
                if not raw and c == "\\" and j + 1 < n:
                    esc = source[j + 1]
                    if esc == "u":
                        m = re.match(r"\\u\{([0-9a-fA-F]+)\}|\\u([0-9a-fA-F]{4})", source[j:])
                        if m:
                            buf.append(chr(int(m.group(1) or m.group(2), 16)))
                            j += m.end()
                            continue
                    buf.append({"n": "\n", "t": "\t", "r": "\r"}.get(esc, esc))
                    j += 2
                    continue
                if not raw and c == "$":
                    interpolated = True
                    if j + 1 < n and source[j + 1] == "{":
                        end = _consume_interpolation(source, j)
                        buf.append(source[j:end])
                        j = end
                    else:
                        buf.append(c)
                        j += 1
                    continue
                if source.startswith(delim, j):
                    closed = True
                    j += len(delim)
                    break
                if not triple and c == "\n":
                    break  # unterminated single-line string: stop at EOL
                buf.append(c)
                j += 1
            text = "".join(buf)
            advance_to(j)
            prefix = " ".join(stmt_prefix)
            if not re.match(r"^(import|export|part)\b", prefix):
                yield {"line": s_line, "column": s_col, "text": text,
                       "raw": raw, "interpolated": interpolated,
                       "terminated": closed}
            stmt_prefix.append("STRING")
            continue
        if ch == ";":
            stmt_prefix = []
            advance_to(i + 1)
            continue
        if ch.isalpha() or ch == "_":
            j = i
            while j < n and (source[j].isalnum() or source[j] == "_"):
                j += 1
            if len(stmt_prefix) < 4:
                stmt_prefix.append(source[i:j])
            advance_to(j)
            continue
        advance_to(i + 1)


def scan_file(path, include_all=False):
    source = path.read_text(encoding="utf-8")
    findings = []
    for lit in lex_strings(source):
        if include_all or is_candidate(lit["text"]):
            findings.append({"file": str(path), "line": lit["line"],
                             "column": lit["column"], "text": lit["text"],
                             "raw": lit["raw"],
                             "interpolated": lit["interpolated"]})
    return findings


def collect(paths, include_generated=False):
    files = []
    for p in paths:
        p = Path(p)
        if not p.exists():
            raise FileNotFoundError(str(p))
        if p.is_dir():
            files.extend(sorted(p.rglob("*.dart")))
        elif p.suffix == ".dart":
            files.append(p)
        else:
            raise ValueError(f"not a .dart file or directory: {p}")
    if not include_generated:
        files = [f for f in files
                 if not f.name.endswith(GENERATED_SUFFIXES)]
    if not files:
        raise ValueError("no .dart files to scan (empty or all generated): "
                         + ", ".join(str(p) for p in paths))
    return files


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("paths", nargs="+", help=".dart files or directories")
    ap.add_argument("--all", action="store_true",
                    help="report every string literal, not only candidates")
    ap.add_argument("--include-generated", action="store_true",
                    help="also scan *.g.dart / *.freezed.dart / *.gr.dart")
    args = ap.parse_args(argv)
    try:
        files = collect(args.paths, args.include_generated)
        findings = []
        for f in files:
            findings.extend(scan_file(f, args.all))
    except (FileNotFoundError, ValueError, UnicodeDecodeError, OSError) as e:
        print(json.dumps({"error": str(e)}, ensure_ascii=False))
        return 2
    print(json.dumps({"files_scanned": len(files), "count": len(findings),
                      "findings": findings}, ensure_ascii=False, indent=2))
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main())
