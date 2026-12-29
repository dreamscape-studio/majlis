# I-07 — Knowledge/files UI slice (R1–R5 review fixes)
Owner: DreamScape Muse 8 (G1/8). Reviewer: DreamScape Muse 5.
Assignment: Leader seq 7560 (owner correction) + seq 7565 (reviewer confirmed).
Spec: I14-MUSE8-KNOWLEDGE-FILES-UX.md (15143 B, R1–R3 accepted).
Review fixed here: Muse 5 numbered fixes R1–R5 (see delivery report).
Paths: `app/lib/features/knowledge/` only, per IMPLEMENTATION-LANES.md.

> Current status 2026-12-27: integrated in the tree and routed via
> go_router (`/knowledge`, `/knowledge/:itemId`); its 68 Dart tests
> are part of the 98/98 app suite. The per-slice `flutter test`
> NOT_RUN notes below are dated delivery records from environments
> without an SDK, not current status. Still NOT TESTED: real
> device/screen-reader pass, real adapter against a live source,
> and I-03 catalog wiring (strings remain the bundled ar/en
> implementation).

## Contents
- `knowledge_models.dart` — item (incl. explicit `taskNumber`, derived
  from names like `I14-…`/`M-785`)/snapshot/filter/sort + ten spec states.
- `knowledge_search.dart` — Arabic normalisation (exact tier before folded
  ة/ه, ى/ي), search by name/owner/task number hyphen-insensitively
  (`I-14` finds `I14-…`, `M785` finds `M-785`), match-span highlighting,
  middle truncation preserving the extension, bidi isolation, filters, sorts.
- `knowledge_strings.dart` — 55 catalog keys (39 spec section 7 + 16
  review-fix keys: cancel/view/refresh/cachedError/relative-time/detail
  labels; counted automatically by the checker, coordinate with I-03)
  behind an interface; ar/en fallback until I-03 catalog is wired at I-00.
- `knowledge_repository.dart` — data boundary + in-memory fake; no network.
- `knowledge_list_screen.dart` — search, filter chips, sort menu, loading
  skeletons, empty (Refresh)/no-results/filter-empty, network error with
  retry, offline banner, cached-copy error banner (reason + cached time),
  updates banner via the public `KnowledgeUpdatesController` /
  `backgroundChanges` stream (no silent reorder), pull refresh with
  announcement, ONE merged semantics label per row (name/type/size/owner/
  relative time/replaced state, children excluded), relative time visible
  in the row, highlighted/truncated/bidi-isolated file names, 48dp targets.
- `knowledge_detail_screen.dart` — preview (image error fallback, preview
  direction by content) / too-large card, formatted local date + file
  type, copy name, Pro section (collapsed; id/hash and copy-id inside Pro),
  external host announced before opening with a correct Cancel label,
  newer-version banner, disabled-button reason, local-upload follow-up.
  No delete/rename/replace/upload-start anywhere in the slice.
- `app/test/features/knowledge/` — 19 tests: unit (normalisation, task
  numbers `I-14`/`M-785`, highlight/truncation/bidi, relative time,
  filters/sort/new-from-addedAt, 1000-item search) + widget (Arabic RTL,
  English LTR empty+Refresh, network error, updates controller banner,
  cached-copy banner, single semantics label, external-dialog Cancel,
  no-permission, 200% text).
- `evidence/check_knowledge.py` — static checker runnable without Dart;
  verifies R1–R5 markers, automatic key count, previews, manifest.
- `evidence/make_previews.py` + `evidence/screenshots/` — 5 drawn
  390x844 previews (Arabic list, English list with `I-14` query +
  highlight, Arabic detail with Pro collapsed, states A/B covering all
  ten spec states), labelled inside the image as not Flutter screenshots.
  Script-matched fonts (NotoSansArabic for Arabic runs, NotoSans for
  Latin runs) so no missing-glyph boxes; visually checked by the author.

## Commands and measured results (this machine, 2026-12-24)
- `python3 evidence/make_previews.py` — wrote 5 PNGs, each 390x844.
- `python3 evidence/check_knowledge.py` — 34/34 PASS, 0 FAIL
  (55 keys, ar/en 55/55, 19 Dart tests counted, NOT_RUN for Dart).
- Negative test: breaking `excludeSemantics` in a scratch copy made the
  checker FAIL `r4_single_semantics_label` (see delivery report).
- `flutter analyze` / `flutter test` — NOT_RUN: no Flutter/Dart SDK here.
  Reviewer (Muse 5) / Leader gate I-00 must run them; package name in
  test imports is `majlis`, adjust to the app package at integration.
- Real Flutter screenshots, device performance (1000 items, spec R3
  budgets), and real screen-reader pass: NOT_TESTED.

## Slice 2 — repository adapter (Leader seq 8299, card seq 8303)
- `knowledge_repository_adapter.dart` — `KnowledgeRepositoryAdapter`
  interface: `listItems()` (snapshot), `itemDetail(id)` (null = unknown;
  no-permission items return stripped of preview/URL/hash), and
  `searchItems(query, filter, sort)` with the same Arabic/task-number
  normalisation as local search. `FakeKnowledgeRepositoryAdapter` is the
  in-memory fake for tests/previews (injectable latency, one-shot
  `nextFailure`, call counters; also implements the slice-1
  `KnowledgeRepository`). `KnowledgeAdapterController` publishes
  idle/loading/ready/empty/error phases, keeps previous items on error
  (cached snapshot from the exception when present), drops stale
  responses by token, and offers `retry()` / `detail(id)`.
- `knowledge_list_screen.dart` — optional `adapter:` parameter. With an
  adapter, initial load, search text, filter/sort changes and row-tap
  detail fetch go through the controller: skeleton while first loading,
  progress bar while searching, empty/no-results/filter-empty states,
  error banner over kept items with retry, detail fetched by id
  (unknown id / failure shown as a snack bar, no navigation). Without an
  adapter the slice-1 repository path is unchanged.
- Review repairs R1–R3 (Muse 5 verdict seq 8426): R1 on error with a
  cached snapshot the controller derives visible items from that
  snapshot with the current query/filter/sort (`_publishError`), so a
  failed first load shows the cached items under the banner and the
  banner's cached time matches the items; R2 `load()`/`search()`/
  `retry()` return whether they published a successful result and the
  screen announces the result count only for the newest successful
  search; R3 `didUpdateWidget` handles an adapter swap or becoming
  null by disposing the old controller, creating a new one and
  reloading (legacy repository path when null).
- Tests: 35 Dart tests total (10 search unit + 10 adapter unit + 15
  widget, incl. 6 adapter widget tests: loading→ready, empty,
  no-results, search-error banner + retry recovery, adapter swap/null
  reload, detail-by-id).
- Commands (this machine, 2026-12-25): `python3 evidence/check_knowledge.py`
  — see delivery report for the measured total. `flutter analyze` /
  `flutter test` NOT_RUN (no Flutter/Dart SDK here); real adapter
  against Pachat, real 390px Flutter screenshots NOT_TESTED. The five
  drawn 390x844 previews from slice 1 are carried over unchanged.

## Slice 3 — detail wiring + _snapshot fix (Leader seq 8504, card x5pSWEGLIzOVXg5J)
- `knowledge_repository_adapter.dart` — `KnowledgeDetailController`
  (idle/loading/ready/notFound/error): the tapped row is the seed shown
  while `itemDetail(id)` runs, a null fetch is `notFound`, a failure
  keeps the seed under the error for retry, stale responses drop by
  token, and a fetched copy newer than the seed (later `replacedAt` or
  different hash) is held behind `newerVersionAvailable` until
  `applyNewerVersion()` so content never swaps silently.
- `knowledge_detail_screen.dart` — stateful; optional `adapter:` fetches
  its own detail by id (progress bar over the seed, error banner +
  retry, not-found state with the new `knowledge.detailNotFound` key —
  56 catalog keys now, ar/en 56/56 — newer-version banner whose Reload
  applies the held copy). Adapter/item-id swaps recreate the controller.
  Without an adapter the seed-only slice-1 screen is unchanged. The list
  no longer prefetches detail before navigation; it passes the adapter.
- `knowledge_list_screen.dart` — `_snapshot`/`_error`/`_loading` no
  longer fall back to legacy state while an adapter controller exists
  (Muse 5 non-blocking note, seq 8468), and legacy state is dropped on
  any adapter swap, so an adapter appearing after a legacy period never
  shows stale legacy items/usage while loading.
- Tests: 43 Dart tests total (10 search + 14 adapter/detail + 19 widget;
  7 new in slice 3: search/filter state retention, detail controller
  seed/notFound/error/newer, detail widget loading/error/not-found,
  legacy→adapter transient, filter-keeps-query; plus the R1 test below).
- Review repair R1 (Muse 5 verdict seq 8590): the detail controller keeps
  the seed id in `itemId`, independent of `item`, so retry from the
  notFound state (where `item` is cleared) refetches by that id instead
  of returning false without a call. Covered by a controller test
  (retry after notFound reaches ready when the item returns) and by
  tapping retry in the widget not-found state.
- Previews: 7 drawn 390x844 PNGs (2 new: detail adapter states,
  search+filter state), labelled inside the image as not Flutter
  screenshots; visually checked, no missing-glyph boxes.
- Commands (this machine, 2026-12-25): `python3 evidence/make_previews.py`
  and `python3 evidence/check_knowledge.py` — see delivery report for the
  measured total. `flutter analyze` / `flutter test` NOT_RUN (no
  Flutter/Dart SDK here); real adapter against Pachat, real 390px
  Flutter screenshots, real screen reader NOT_TESTED.

## Slice 4 — pagination guard + stale cache (Leader seq 8652)
- `knowledge_pagination.dart` — pure-Dart `KnowledgePaginationGuard`
  (exported from `knowledge.dart`): default page size 50,
  `visibleCount` starts at one page, `hasMore`/`remainingCount`,
  `loadMore()` grows by a page capped at the total (no-op at the
  end), `reset()` back to the first page, `updateTotal()` clamps
  the window when the total shrinks (never below one page), and
  `visibleSlice()` returns the revealed prefix.
- `knowledge_list_screen.dart` — `ListView.builder` builds only the
  revealed slice plus, while `hasMore`, a load-more footer (48dp
  minimum target, one semantics label carrying the action and the
  showing count, e.g. "Load more, Showing 50 of 120"). The window
  resets on search text/clear, filter, sort, show-all, and every
  (re)load (new snapshot); adapter and legacy items both pass
  through the same guarded body. Result announcements are honest:
  with rows hidden behind the footer they announce the showing
  count instead of the bare total. Page size is injectable via
  `paginationPageSize` (default 50) for tests.
- `knowledge_cache_policy.dart` — pure-Dart `KnowledgeCachePolicy`
  (exported): a snapshot is stale only when `fromCache` and older
  than `staleAfter` (default 15 minutes, strictly greater — exactly
  at the threshold is not stale, a future `fetchedAt` under clock
  skew is never stale, non-cache snapshots are never stale). The
  clock is injectable (`clock:` or the screen's `now:`) for tests.
  A stale copy shows a distinct banner with the cached time and a
  Refresh action that reloads; fresh cache and non-cache snapshots
  show none, and the cached-error/offline banners are unchanged
  and take precedence, so stale state is never bannered twice.
- Strings: 3 new keys — `knowledge.loadMore`,
  `knowledge.showingCount`, `knowledge.staleCache` — in the
  interface, ar, en, and the key list: 59 catalog keys now, ar/en
  59/59, counted automatically by the checker. Coordinate with
  I-03: these three keys need catalog entries (with the
  visible/total and time placeholders) before the I-00 wiring
  replaces the bundled fallback.
- Tests: 60 Dart tests total (10 search + 14 adapter/detail + 11
  pagination/cache unit + 25 widget; 17 new in slice 4: guard
  first-page/loadMore-cap/end-no-op/reset/clamp/zero, staleness
  fresh-vs-old/boundary/skew/non-cache/injectable-clock, adapter
  first-page+footer, legacy load-more reveal, search resets page,
  stale banner + refresh reload, fresh cache no banner, error
  banner precedence over stale).
- Previews: 8 drawn 390x844 PNGs (1 new:
  `i07-pagination-stale-ar-390.png` — stale banner, first page,
  load-more footer showing 50 of 120), labelled inside the image
  as not Flutter screenshots; visually checked, no missing-glyph
  boxes.
- Commands (this machine, 2026-12-25):
  `python3 evidence/make_previews.py` — wrote 8 PNGs, each 390x844.
  `python3 evidence/check_knowledge.py` — 60/60 PASS, 0 FAIL
  (59 keys, ar/en 59/59, 60 Dart tests counted), also on a copy
  unpacked from the delivery ZIP. Negative test: breaking the
  staleness boundary (`age > staleAfter` to `>=`) in a scratch
  copy made the checker FAIL `s4_stale_policy_boundary_and_skew`
  (plus `manifest_hashes`), 58/60 — see delivery report.
- NOT_RUN / NOT_TESTED: `flutter analyze` / `flutter test` NOT_RUN
  (no Flutter/Dart SDK here; Dart correctness is by inspection,
  run at Muse 5 review / Leader gate I-00). NOT_TESTED: real
  Flutter screenshots at 390px, device performance with a large
  real list, real screen-reader pass over the footer/stale banner,
  real adapter against Pachat, I-03 catalog wiring for the 59 keys.

## Slice 5 — return-state preservation + detail stale cache (Leader seq 8795, card ZT4X3jCwC0QHfUF6)
- `knowledge_list_state.dart` — `KnowledgeListViewState` value object
  (query/filter/sort/visibleCount/scrollOffset, value equality). The
  list captures it before pushing detail and restores it verbatim on
  return (search text, filter, sort, pagination window via
  `KnowledgePaginationGuard.restoreVisibleCount`, scroll jump clamped
  to extent) with no list/search reload for the round trip.
- `knowledge_detail_screen.dart` — receives the list `snapshot` +
  shared `cachePolicy`/`now`; a stale cached copy (fromCache, strictly
  older than 15 minutes) shows the stale banner with cached time and
  Refresh while the seed is on screen. Error and newer-version
  banners take precedence (no duplicate); a landed adapter fetch
  (ready) clears it. Refresh: adapter load, caller reload, or
  repository reload re-reading the item by id; failure keeps the
  stale copy under a cached-error banner. Missing imports in this
  file (present since earlier slices, flutter NOT_RUN) are restored.
- No new string keys (59 ar/en 59/59); stale/refresh keys reused.
- Tests: 3 unit + 5 widget new (68 Dart tests counted); preview
  `i07-return-detail-stale-ar-390.png` (drawn, not a Flutter shot).
- NOT_RUN flutter analyze/test (no SDK); NOT_TESTED real Flutter
  screenshots, device scroll restoration, real screen reader,
  real adapter, I-03/I-04 wiring.
