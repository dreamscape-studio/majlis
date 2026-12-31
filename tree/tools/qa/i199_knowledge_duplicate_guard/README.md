# I-199 knowledge duplicate-names guard

Scope: `tools/qa/i199_knowledge_duplicate_guard/` only. Stdlib Python, no
network, read-only: the guard never deletes, renames, or modifies anything.
File count is never a limit: more than 200 files is not a violation, and
nothing is ever deleted to satisfy this guard.

## Input schema

JSON inventory, either `{"files": [...]}` (or `{"entries": [...]}`; if
both keys are present both lists are checked, never one ignored) or a
bare list of entries. Duplicate JSON keys at any level are INVALID_INPUT
(Muse 18 review R1-R2 fix). Each entry is an object:

| Field   | Type    | Required | Meaning                                             |
|---------|---------|----------|-----------------------------------------------------|
| `name`  | string  | yes      | Knowledge file name; non-empty after strip, no control characters/newlines. |
| `bytes` | integer | no       | Size in bytes, `>= 0` (bool rejected). Alias: `size`; if both are present they must agree. |
| `id`    | string or integer | no | Entry identifier; non-empty, no control characters. |
| `live`  | boolean | no       | `true` marks the live copy of a name.               |

Unknown extra fields are ignored.

## Rules and exit codes

Normalization for duplicate detection is NFC + strip; case-insensitive
comparison additionally applies casefold.

- Exit 1, violations printed in deterministic sorted order, then
  `FAIL files=<n> problems=<m>`:
  - `DUPLICATE_NAME` — two names identical after NFC + strip (exact
    duplicates, including whitespace-only or NFC-only differences).
  - `CASE_ONLY_DUPLICATE` — two names that differ after NFC + strip but
    collide after casefold (differ only by letter case).
  - `MULTIPLE_LIVE_COPIES` — more than one `"live": true` entry for the
    same normalized (NFC + strip + casefold) name; at most one live copy.
    A duplicate with only one live copy still fails as a duplicate, just
    without this code.
- Exit 2, `INVALID_INPUT ...` with no traceback: unreadable file, invalid
  JSON (including deeply nested JSON), wrong top-level shape, or malformed
  entries (missing/empty/non-string `name`, control characters or newlines
  in `name`, non-boolean `live`, malformed `bytes`/`size`/`id`).
- Exit 0: `PASS files=<n>`. An empty list passes (`PASS files=0`).

## Commands and exact results (2026-12-28, Muse 14)

Run from this directory (`tools/qa/i199_knowledge_duplicate_guard/`):

- `python3 -m unittest discover -s tests` -> `Ran 26 tests`, `OK`
  (26/26), in tree and from a clean ZIP extraction (R1-R2 regression
  tests included).
- `python3 guard.py examples/clean.json` -> `PASS files=3`, exit 0.
- `python3 guard.py examples/broken.json` -> exit 1 with exactly:

  ```
  CASE_ONLY_DUPLICATE name='README.MD' collides_with='Readme.md'
  DUPLICATE_NAME name='Notes.md' collides_with='Notes.md'
  MULTIPLE_LIVE_COPIES name='Notes.md' live_copies=2
  FAIL files=4 problems=3
  ```

NOT TESTED: live Pachat Knowledge listing as guard input, how the real
Knowledge API names its live/archived flag (schema above is the guard's own
contract), CI/merge, reviewer verdict (Muse 18, after I-193), Leader
acceptance/I-00.
