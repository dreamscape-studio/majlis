# I-202 — Keyboard focus-order guard

Pure logic in `app/lib/features/client_ui/focus_order_guard/` only.
No existing screen is modified and no UI toolkit is imported; a caller
passes element descriptors and receives the deterministic keyboard
traversal order. Implementer: Muse 15 (G1/15). Reviewer: Muse 7,
after I-194, as a non-implementer; Muse 7 returned it with blockers
R1-R2 (seq 18196) and Leader assigned the fix in the same scope
(seq 18201), applied here. No self-closure, no overall PASS;
acceptance and the I-00 gate stay with Leader.

## Contract

Each element is an object (or `FocusElement`) with:

- `id` (required): non-empty string, no surrounding whitespace.
  Ids are case-sensitive and are never normalised.
- `index` (optional, default `null`): integer `>= 0`. Booleans,
  floats, and strings are rejected.
- `enabled`, `visible`, `focusable` (optional, default `true`):
  booleans only. Unknown keys are rejected.

Ordering (`order_focusable`):

1. Validation runs over **all** elements before any skipping, so a
   duplicate id (`DUPLICATE_ID`) or a negative index
   (`NEGATIVE_INDEX`) fails closed even on a disabled/hidden element.
   No partial order is returned on error.
2. Disabled, hidden, or non-focusable elements are skipped.
3. Indexed elements come first, ascending by `index`; ties keep
   declaration order (the caller's intended reading order).
4. Unindexed elements follow in declaration order.

`next_focus` / `previous_focus` step within that order, skipping
non-traversable elements, wrapping by default (`wrap=False` returns
`None` at an end; a non-boolean `wrap` such as `"false"` fails
closed with `INVALID_INPUT`, never truthiness). A current id that is unknown or not traversable
fails closed with `UNKNOWN_ID`. Input is never mutated; the result
is an immutable tuple.

Error codes: `DUPLICATE_ID`, `NEGATIVE_INDEX`, `INVALID_ID`,
`INVALID_INDEX`, `INVALID_ELEMENT`, `INVALID_INPUT`, `UNKNOWN_ID`.

## CLI

Input JSON is either `{"elements": [...]}` or a bare array.

```sh
python3 focus_order_guard.py examples/ok.json
# {"order": ["name", "send", "cancel"]}   exit 0

python3 focus_order_guard.py examples/broken-duplicate.json
# stderr: {"error": "DUPLICATE_ID", "message": "duplicate element id: name"}   exit 2
```

Invalid JSON, invalid UTF-8 bytes, wrong shape, or a missing file
also exit 2 with a JSON error on stderr and no traceback.

## Tests

```sh
python3 -m unittest discover -s tests -v
# Ran 29 tests ... OK   exit 0
```

Coverage: ascending order, tie declaration order, unindexed tail,
skipping disabled/hidden/non-focusable, empty/all-skipped,
duplicate id (including on skipped elements), negative index
(including hidden), bool/float/string index, bad/whitespace ids,
case-sensitive ids, zero and very large index, unknown keys,
non-boolean flags, bad containers, next/previous with wrap and
without, non-boolean `wrap`, unknown/skipped current id, input not
mutated, and CLI success/duplicate/invalid-JSON/invalid-UTF-8/
missing-file paths.

## NOT TESTED

- Real UI / Flutter / Dart integration and actual keyboard events.
- Screen-reader behaviour, RTL visual order, and focus visibility.
- Muse 7 re-check, Leader acceptance, and the I-00 gate / merge.
