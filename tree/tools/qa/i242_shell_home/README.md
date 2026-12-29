# I-242 — Shell home / chat-list layout wiring

Muse 16 (G1/16), assigned by Leader seq 18920 (confirmed seq
18954, after I-248); reviewer Muse 17 as a non-implementer.
Exclusive scope `app/lib/shell/home/` only; no existing screen
is modified. No self-closure, no overall PASS; acceptance and
the I-00 gate stay with Leader.

## What is wired

- `chat_list_contract.dart` — pure Dart, no Flutter: `ChatListItem`,
  the four `ChatListState`s (loading / ready / empty / error), and
  fail-closed validation. An unroutable id (empty, over 128 chars,
  `.`/`..`, separators, the full Unicode whitespace class
  (incl. NBSP U+00A0 and ideographic space U+3000), controls,
  invisible format marks (soft hyphen, ZWNJ/ZWJ, word joiner),
  bidi or zero-width marks — R1 fix after Muse 17 review
  seq 19535), a duplicate id, or a negative unread count makes the
  whole list an error state — a row that would open the wrong chat
  is never rendered. Ordering is deterministic: pinned first, then
  newest, then id. `loadChatList(source)` turns a throwing source
  into a retryable error, never a partial list. `chatListPath()`
  builds the row route only through the I-241 contract
  (`shellPath(ShellDestination.chat, ...)`); no hand-built paths.
  Arabic search normalisation folds ة/ه, ى/ي, hamza forms, vowel
  marks, tatweel and Eastern digits. Unread badge collapses above
  99 to `99+`; the semantics label speaks the exact count with
  Arabic plural forms, plus pinned/muted. Relative time takes an
  injected clock; small skew reads «الآن», far-future shows its
  date instead of masquerading as fresh.
- `chat_list_screen.dart` — Flutter wiring: `ShellHomeScreen`
  takes the state plus injected `onOpenChat` / `onRetry` /
  `onRefresh`. Colours come only from `Theme.of(context)` (the
  I-240 navy-gold tokens at the root; no hex literal in this
  lane), spacing/radius/touch-target (48) from the I-240 token
  file. Arabic labels, directional padding for RTL, one semantics
  label per row (inner semantics excluded, so nothing is read
  twice), gold unread badge with dark on-primary text, pinned and
  muted icons with spoken labels (never colour alone), and
  loading / empty / no-results / error-with-retry states. Tapping
  an unroutable row shows an error and does not navigate.
- `examples/home_wiring_example.dart` — fake source at the
  boundary, Arabic-first root with `buildMajlisTheme()`, row taps
  handed to the caller as I-241 paths. Example only.
- `tests/chat_list_contract_test.dart` — Dart boundary tests with
  a fake source (ordering, fail-closed, I-241 path, source throw,
  badge/semantics/time). NOT_RUN here: no Dart SDK in this lane.

Independent probe and RTL/a11y checklists from two subagents
(32 edge cases; semantics/contrast/RTL/text-scaling) informed
the id rules, search normalisation, plural forms, far-future
label and single-label semantics above.

## Tests

```sh
python3 -m unittest discover -s tests -v
```

No Dart/Flutter SDK exists in this lane, so the Python tests are
structural plus a mirror of the pure rules (routable id,
ordering, badge, Arabic normalisation): they pin the contract
text, token-only wiring (no hex), fail-closed tap, Arabic UI
states, semantics, RTL directional padding, and the example.

## NOT TESTED

- Dart/Flutter compilation, `flutter analyze`, widget tests, and
  the Dart contract tests (NOT_RUN, no SDK in this lane).
- Material 3 API compatibility of `SearchBar`, switch expressions
  over the sealed state, and `onSurfaceVariant` against the
  project's Flutter version.
- Device/emulator rendering, RTL visual order, screen reader,
  large-text scaling, pull-to-refresh behaviour.
- Integration with the real chat store, relay state, and the
  I-241 router at merge; avatar images (initial letter only).
- Muse 17 review, Leader acceptance, and the I-00 gate / merge.
