# docs_link_guard — I-128

Static guard for internal documentation links and referenced files.
Python 3 standard library only; no network access and no execution of scanned content.

## What it checks
- Inline Markdown links/images, reference-style links (explicit `[x][r]`,
  collapsed `[r][]`, and shortcut `[r]`), and HTML `href`/`src` in
  `.md`, `.markdown`, `.mdx`, `.rst`, `.html`, `.htm` files under the scan root.
  `data-href`/`data-src` and other hyphen/word-prefixed attribute names are
  not links and are ignored.
- Every reference definition's target is checked once at its definition
  line, whether the label is used or not; a dead definition never passes
  silently. Footnote definitions (`[^x]: ...`) are not link references.
- `MISSING_FILE` (with a case-mismatch hint), `MISSING_ANCHOR`, `ESCAPES_ROOT`,
  `EMPTY_TARGET`, `UNDEFINED_REFERENCE`, `DUPLICATE_REFERENCE`, `UNREADABLE`.
- Anchors are GitHub heading slugs (ATX and setext headings in document
  order, Arabic included, `-1` duplicate suffixes) plus explicit
  `{#id}` / `id=` / `name=`. The slug follows GitHub exactly in the cases
  that differ from naive slugifiers: hyphens are not collapsed and the
  result is not stripped, so `A  B` → `a--b` and `🚀 Start` → `-start`.
  Headings and explicit ids inside code do not count as anchors; inline-code
  text inside a real heading does contribute to its slug.
- Directory targets resolve to the first existing of `README.md`,
  `index.md`, `index.html`, `README.rst` (in that order — an assumption;
  other renderers may prefer `index.html`). A directory with none of these
  is `MISSING_FILE`.
- Root-relative (`/…`), percent-encoded and angle-bracket targets are supported.
- External schemes (`https:`, `mailto:`, …) and protocol-relative URLs are
  skipped, never fetched.
- Code is ignored: fenced blocks (the opening fence character and length are
  tracked, so a ```` ```` ```` block may contain ``` lines; a closing fence
  needs the same character, at least the same length, and no info string),
  indented code blocks (4 spaces/tab where a block can start — an indented
  paragraph continuation is still checked), and inline code spans.
  Blanking preserves character offsets, so reported line numbers are exact
  even after long code blocks.
- JSON output echoes the root exactly as given on the command line; no
  resolved local path is emitted.

## Usage
```sh
python3 docs_link_guard.py <root>                 # text report
python3 docs_link_guard.py <root> --format json   # JSON report
```
Exit codes: `0` clean, `1` findings, `2` bad root/usage.

## Verify (exact commands and results, 2026-12-27, after Muse 11 R1–R6 fixes)
```sh
python3 -m unittest -v
# Ran 27 tests ... OK
python3 docs_link_guard.py examples/clean
# 0 error(s)   (exit 0)
python3 docs_link_guard.py examples/broken
# docs/index.md:2: MISSING_ANCHOR 'page.md#لا-يوجد' ...
# docs/index.md:2: MISSING_FILE 'gone.md' ...
# 2 error(s)   (exit 1)
```

## NOT TESTED
- External URL liveness (by design: never fetched).
- HTML `srcset` candidates (not parsed), full CommonMark edge cases
  (nested brackets in link text, multi-line link titles, reference
  definitions whose target is on the next line, link reference definitions
  inside block quotes/lists beyond the simple forms above),
  reStructuredText-specific link syntax beyond Markdown-style/HTML forms,
  symlinked trees, and non-UTF-8 documents beyond reporting them
  `UNREADABLE`.
- Integration into the Majlis repository / CI and gate I-00 merge.
