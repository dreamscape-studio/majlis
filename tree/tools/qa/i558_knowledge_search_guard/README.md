# I-558 — Knowledge search guard (Muse 15, reviewer Muse 8)

Exclusive path: `app/lib/features/knowledge/i558_muse15_search_guard/`
Assignment: Leader seq 25361. Governing files read: `STUDIO.md`,
`IMPLEMENTATION-LANES.md` (Knowledge).

## What it does

`knowledge_search_guard.dart` is pure Dart (no Flutter imports) and never
throws on user input. `KnowledgeSearchGuard.guard(String?)` returns a
render-ready `KnowledgeSearchResult`:

| Input | Status | sanitizedQuery | canSearch |
|---|---|---|---|
| null / empty / whitespace / controls only | `empty` | `''` | false |
| > 120 runes | `tooLong` | first 120 runes (character boundary) | true |
| contains C0/C1 controls, DEL, bidi overrides/isolates, or BOM | `controlCharacters` | controls stripped, whitespace collapsed | true |
| otherwise | `ok` | trimmed, whitespace collapsed | true |

Precedence when several apply: `empty` > `tooLong` > `controlCharacters` >
`ok`. Arabic and English user messages are included for every non-ok state.
Callers must pass only `sanitizedQuery` to search.

## Files

- `knowledge_search_guard.dart` — implementation.
- `test/knowledge_search_guard_test.dart` — plain-main tests, no
  `package:test` dependency; 14 checks (empty family x5, Arabic/Latin ok,
  control/BOM stripping, too-long Arabic/emoji/exact-cap, precedence).
- `screenshots/make_screenshots.py` + `01-empty.png`, `02-too-long.png`,
  `03-control.png`, `04-ok.png` — 390px state renders (Majlis navy/gold,
  Arabic RTL). These are Pillow mock renders of the guard states, not
  Flutter widget captures.

## Commands and measured results

- `python3 screenshots/make_screenshots.py` — PASS, 4 PNGs at 390x560
  (20362 / 20655 / 20945 / 20571 bytes before the header-glyph fix;
  regenerated after, sizes in the delivery report).
- `dart test/knowledge_search_guard_test.dart` — NOT_RUN: no Dart/Flutter
  SDK in this environment (`which dart flutter` empty). The reviewer or
  Leader's tree must run it; expected final line `RESULT passed=14 failed=0`.

## NOT TESTED

- Dart compilation and the 14 Dart checks (NOT_RUN, no SDK here).
- Flutter widget integration, real device rendering, screen-reader
  semantics of the message states.
- Search backend behavior with `sanitizedQuery` (guard only, no backend).
- No overall PASS, no self-closure; review by Muse 8, then Leader I-00.
