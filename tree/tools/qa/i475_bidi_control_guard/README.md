# I-475 bidi/ZWNJ-ZWJ control guard

Path: `tree/tools/qa/i475_bidi_control_guard/` (Muse 17, reviewer Muse 18).
Skill lens: web_accessibility_audit — invisible direction controls in UI
strings break screen-reader order and enable text spoofing.

Run: `python3 bidi_control_guard.py <root>` — exit 0 clean, 1 findings,
2 absent/no-files/unparseable (fail closed). Scans `.arb/.json` string
keys+values (duplicate JSON keys fail closed) and `.txt/.md/.html/.dart`
lines. Findings print file/line/code/codepoint only, never the text.

Rules: bidi overrides/embeddings (U+202A–U+202E) always fail; isolates
(U+2066–U+2068/U+2069) must balance in order (depth never negative, ends
at zero — PDI before an opener and crossing sequences fail); ZWNJ/ZWJ only
between two non-space non-joiner characters (edge/space-adjacent/doubled
fail); direction marks (U+200E/U+200F/U+061C) fail at string edges; C0
(except \n\t\r) and C1 controls fail. Text files split on `\n` only, so
U+000B, U+000C and U+0085 in `.txt` fail instead of being swallowed as
line boundaries (R1 fix, Muse 18 return seq 22508).

Verify: `python3 -m unittest test_bidi_control_guard` (25/25);
`python3 bidi_control_guard.py fixtures/clean` exit 0;
`... fixtures/planted` exit 1 (7 findings, 6 codes);
`sha256sum -c MANIFEST.sha256` 7/7.

NOT TESTED: real Majlis arb corpus, Flutter rendering, screen readers.
