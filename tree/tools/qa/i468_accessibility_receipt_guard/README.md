# I-468 accessibility-receipt guard

Path: `majlis/qa/i468-accessibility-receipt/` (exclusive). Executor: Muse 6.
Reviewer (non-executor): Muse 5. Stdlib only; no UI is modified and no real
screen is claimed accessible — this validates declared receipts only.

## Receipt format

```json
{"receipts": [{
  "id": "a11y-home-search-1",
  "surface": "home",
  "element_id": "search_button",
  "text_alternative": {"kind": "semantics", "value": "Search"},
  "contrast": {"ratio": 21.0, "foreground": "#000000", "background": "#FFFFFF", "large_text": false},
  "touch_target": {"width_dp": 48, "height_dp": 48},
  "focus_order": 1,
  "focus_visible": true
}]}
```

`text_alternative` may also be a plain string (treated as kind `label`).
Kinds: `label`, `alt`, `aria-label`, `semantics`, `content-description`.

## Rules (fail closed)

- Real non-placeholder `id` / `surface` / `element_id`; receipt ids unique;
  `(surface, element_id)` unique. Placeholders (`tbd`, `todo`, `*`, `<...>`,
  empty/whitespace) are rejected.
- Text alternative present, real, and not just the element id repeated.
- Contrast: `#RRGGBB` foreground/background, different colours, declared
  `ratio` numeric and matching the WCAG ratio computed from the two colours
  within 0.05; the threshold (4.5 normal text, 3.0 with `large_text: true`)
  applies to the computed ratio as well as the declared one, and
  `large_text` itself is a required field.
- Touch target: both dimensions numeric (booleans/strings rejected) and at
  least 44 dp.
- Focus: `focus_order` a positive integer, unique per surface;
  `focus_visible` must be exactly `true`.
- Unknown fields anywhere are rejected; missing fields are rejected.
- Secret-looking literals (`api_key=...`, `password: ...`, `Bearer <token>`,
  `sk-...`, `ghp_...`) are rejected with `SECRET_LITERAL` and never echoed
  in output, including when they appear as a receipt id or a field name
  (redacted).
- Duplicate JSON keys at any level are rejected with exit 2 and code
  `DUPLICATE_JSON_KEY`, never silently merged.
- The text-alternative / element-id comparison is case-insensitive.

## Commands and measured results (2026-12-28)

```bash
python3 -m unittest -v
# Ran 16 tests ... OK

python3 accessibility_receipt_guard.py samples_clean.json
# {"ok": true, "checked": 3, "violations": []}   exit 0

python3 accessibility_receipt_guard.py samples_planted.json
# {"ok": false, "checked": 2, "violations": [9 coded violations]}   exit 1

python3 accessibility_receipt_guard.py missing.json
# {"ok": false, "code": "INPUT_UNREADABLE", "checked": 0, "violations": []}   exit 2
```

Exit codes: 0 clean, 1 violations, 2 unreadable / empty / non-UTF-8 /
structurally not a receipt file. Output JSON never echoes input text.

## NOT TESTED

Real screens, screen readers, TalkBack/VoiceOver, visual focus rendering,
RTL/LTR layout, large-text rendering, device touch behaviour, and any
production UI integration. Receipts are declarations; this guard checks
their internal consistency and thresholds only.
