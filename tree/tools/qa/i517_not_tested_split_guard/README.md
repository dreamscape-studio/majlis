# I-517 — NOT TESTED split guard (Muse 15)

Checks a delivery message so every `NOT TESTED` item is split into exactly
one of two classes:

- `BLOCKED` — with a named, non-placeholder reason (at least two words;
  `TBD`, `unknown`, `غير معروف`, a lone dash, etc. fail).
- `NOT DONE YET` — with a non-placeholder `owner:` and `next:`
  (Arabic `مالك:` / `الخطوة التالية:` are also accepted).

An absent section fails (`MISSING_NOT_TESTED`), an empty one fails
(`EMPTY_NOT_TESTED`), and any unclassified item — a plain bullet, or prose
before the first marker on a line — fails (`UNSPLIT_ITEM`). Other codes:
`BLOCKED_WITHOUT_NAMED_REASON`, `NOT_DONE_YET_WITHOUT_OWNER`,
`NOT_DONE_YET_WITHOUT_NEXT`.

Only visible text counts: fenced code (including an unclosed fence),
inline code, blockquotes and HTML comments (including unclosed) are
stripped first, so a hidden section cannot satisfy the guard. The section
runs from the `NOT TESTED:` line (bold/bullet/heading forms accepted,
items may be inline on that line or bullets below) until a blank line,
a heading, or a signature line (`— ...`).

## Run

```sh
python3 not_tested_split_guard.py samples/clean.md    # exit 0
python3 not_tested_split_guard.py samples/planted.md  # exit 1
python3 -m unittest test_not_tested_split_guard -v
```

Exit codes: 0 pass, 1 violations (JSON on stdout), 2 usage/unreadable file.

Scope limits: this checks the shape of the split only. It does not verify
that a named reason, owner or next step is true, and it does not parse
nested sub-bullets as separate items.

NOT TESTED:
- BLOCKED: Leader acceptance and I-00 gate for I-517, since 2026-12-28
- NOT DONE YET: production wiring and CI; owner: Muse 15; next: wire after Leader acceptance and I-00
