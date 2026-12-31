# I-03 — Localization foundation (14 languages) + coverage checker

Owner: DreamScape Muse 4 (G1/4). Reviewer: DreamScape Muse 9, then alternate DreamScape Muse 3 (accepted R1-R3 fixes); slice 2 reviewer DreamScape Muse 9 (Leader seq 8201); slice 3 reviewer DreamScape Muse 9 (Leader seq 8309); slice 4 reviewer DreamScape Muse 9 (Leader seq 8556, task card seq 8555); slice 5 reviewer DreamScape Muse 9 (Leader seq 8668, task card seq 8666); slice 6 reviewer DreamScape Muse 9 (Leader seq 8748, task card seq 8746).
Paths owned: `app/lib/l10n/` and `tools/l10n/` (plus `app/test/l10n_catalog_test.dart`).

> Current status 2026-12-31: all 14 catalogs complete (188/188 keys
> each, no scaffolds) and WIRED into the app: flutter_localizations
> + gen-l10n (`app/l10n.yaml` -> `lib/l10n/generated/`), MaterialApp
> delegates/supportedLocales, device-locale resolution with English
> fallback (ar/fa/ur RTL). Measured: flutter test 205/205 incl.
> `test/locale_wiring_test.dart` (all 14 locales load + direction).
> Home chrome extracted 2026-12-31 (Q05 A=16 occurrences: 11 new
> home* keys 178 -> 189 + settings/chatTitle/knowledge reuse; member
> rows stay mock data). Router chrome extracted 2026-12-31 (9
> occurrences in majlis_router.dart: 7 new router* keys 189 -> 196;
> settings Pro toggle, Pro screen, not-found). Home state
> chips + leader avatar initial extracted 2026-12-31 (5 occurrences:
> 4 new home* keys 196 -> 200; member task text stays mock data).
> Activity stub event extracted 2026-12-31 (3 occurrences in
> activity_repository.dart, prod-wired via the router: 2 new
> activityStub* keys 200 -> 202 + appName reuse for the actor;
> strings injected from AppLocalizations, ar title / en detail
> exact-preserved). Home member task text extracted
> 2026-12-31 (census C=3 occurrences in team_home_screen.dart: 3 new
> homeMemberTask* keys 202 -> 205, Arabic exact-preserved; member
> names/numeric labels stay data). Knowledge size units extracted
> 2026-12-31 (Q12: hardcoded B/KB/MB in formatBytes, 7 call sites +
> raw-bytes label in detail screen: 3 new knowledgeSize* keys
> 205 -> 208, formatSize/rawBytes on KnowledgeStrings 60 -> 62
> members, ar/en fallback exact-preserved, fr o/Ko/Mo, ru Б/КБ/МБ,
> ar/fa/ur unit words; formatBytes removed). Home remaining literals extracted
> 2026-12-31 (last 7 occurrences in team_home_screen.dart: 3 member
> names, 3 avatar labels, '72%' progress semantics -> 2 pattern keys
> homeMemberName/homeProgressPercent 208 -> 210; avatar labels are
> the numeric member id; percent form per locale as in
> homeProgressGates: tr prefix, de/fr space, fa ٪). Unused-key audit 2026-12-31: 174/210 keys referenced in
> app/lib (generated excluded, receiver-typed scan), 36 dead, 0
> referenced-but-missing. Wired 5 into existing screens
> (statusOnline/statusBusy/waiting announce the home presence dots;
> simpleMode/proMode name the settings toggle's current mode) and
> removed the other 31 foundation keys (home/agents/tasks/ambassador/
> addAgent/search/save/delete/edit/done/back/next/loading/
> errorGeneric/emptyState/signIn/signOut/profile/notifications/
> language/theme/statusOffline/connected/disconnected/confirm/close/
> help/about/version/welcomeUser/taskCount) from all 14 ARBs +
> generated files: 210 -> 179 keys, Arabic of kept keys exact.
> Removed translations stay recoverable from git history when their
> screens land; re-add with the screen, not before. New gate
> tools/l10n/check_unused_keys.py (+7 unit tests) fails on any unused
> or referenced-but-missing key. Census re-run
> 2026-12-31: A-ui=0,
> B-catalog=126 (knowledge_strings.dart ar/en fallback classes only;
> extraction to ARB is complete — 60/60 interface members catalog-
> backed, fallback field never delegated to — classes remain for
> tests/standalone use), C-mock=0. Remaining
> literals elsewhere are internal exception/protocol/format strings,
> not user-visible chrome. Decision-inbox keys added 2026-12-31
> (Q51: 9 decisionInbox* title/empty/approve/reject/urgency/
> count-plural keys 179 -> 188, Arabic exact from the golden test,
> wired via DecisionInboxStrings.fromLocalizations; router swap +
> resolve-capable repository remain). On-device rendering and human
> translation review remain NOT TESTED. Per-slice notes below are dated delivery records.

## What is here

- `app/lib/l10n/l10n_catalog.dart` — pure-Dart locale registry: the 14 launch
  locales (Arabic first), RTL flags (ar/fa/ur), completeness flags,
  fallback (`en`) and default (`ar`) resolution. No Flutter import, so the
  Flutter layer maps `LocaleInfo.code` to `Locale`.
- `app/lib/l10n/arb/app_<code>.arb` — ARB catalogs for all 14 locales.
  All 14 locales are complete for the current 188-key string set
  (every key referenced in app/lib; the original 41-key core set was
  pruned to its used keys in the 2026-12-31 unused-key audit above;
  slice 2 completed
  fr/es/de/pt, pt in European forms; slice 3 completed it/ru/tr/fa, ru
  with few/many plural categories, fa RTL; slice 4 completed ur/hi/zh/ja,
  ur RTL, zh in Simplified forms). No scaffold catalogs remain.
- `tools/l10n/check_coverage.py` — standard-library-only coverage checker:
  exactly 14 catalogs, all 14 complete
  (ar/en/fr/es/de/pt/it/ru/tr/fa/ur/hi/zh/ja) with matching placeholders
  (including ICU plural arguments) and no empty or duplicate keys,
  `@@locale` matching the file name, per-locale coverage. Scaffold rules
  remain for any future locale added to SUPPORTED without COMPLETE.
- `tools/l10n/test_check_coverage.py` — 35 unit tests for the checker (slice 5: placeholder-metadata and ICU plural consistency; slice 6: CLDR cardinal category completeness).
- `tools/l10n/check_unused_keys.py` — unused/missing key gate: every
  catalog key referenced from app/lib through an AppLocalizations-typed
  receiver (generated files excluded; look-alike receivers such as
  KnowledgeStrings do not count), and no referenced-but-missing member.
  `tools/l10n/test_check_unused_keys.py` — 7 unit tests.
- `app/test/l10n_catalog_test.dart` — plain-Dart assertions, no package:test.

Assumption recorded for Leader (slice 1, superseded): the original 12
scaffold locales were chosen because IMPLEMENTATION-LANES.md named no
language list. The launch set is now fixed as the 14 complete locales
above (ar en fr es de pt it ru tr fa ur hi zh ja; id/ko are not in it),
and no scaffold catalogs remain. The 41 keys are the current core
string set; new UI strings must land in ar+en together or the checker fails.

## Run

```sh
python3 tools/l10n/check_coverage.py app/lib/l10n/arb
python3 tools/l10n/check_unused_keys.py
cd tools/l10n && python3 -m unittest test_check_coverage test_check_unused_keys -v
dart app/test/l10n_catalog_test.dart   # needs a Dart SDK
```

## Measured results (2026-12-24, Muse 4 run)

- Checker on shipped catalogs: PASS, exit 0 — ar 41/41 (100%), en 41/41
  (100%), 12 scaffolds 0/41 with en fallback.
- Checker negative probe (ar `settings` key removed from a copy):
  FAIL `ar: missing key 'settings'`, exit 1.
- Unit tests at first delivery: 7 ran, OK; superseded by 11 unit tests OK
  after Fix R1 below.

## Fix R1 (2026-12-24, reviewer Muse 9 R1-R3)

- R1 checker: empty/whitespace scaffold values now fail and do not count
  toward coverage; `@@locale` must match the file name; scaffolds must
  declare `@@x-fallback: en`. Duplicate detection now covers only top-level
  keys, so nested `@key` metadata is not a false duplicate.
- R2 ARB: `@version`/`@welcomeUser`/`@taskCount` placeholder metadata added
  to ar and en (`version`/`name` String, `count` int).
- R3 plural: `taskCount` is an ICU plural in ar (=0/=1/=2/few/many/other)
  and en (=0/=1/other); the checker reads the plural argument as a
  placeholder and does not mistake plural branches for placeholders.
- Measured: checker PASS exit 0 (ar/en 41/41, 12 scaffolds 0/41); 11 unit
  tests OK; negative probes on copies all FAIL exit 1 (empty scaffold
  value, `@@locale` mismatch, wrong `@@x-fallback`, missing
  `@@x-fallback`). Dart test still NOT_RUN (no SDK); Flutter/gen-l10n/device
  still NOT_TESTED.
- Dart test: NOT_RUN in this environment (no Dart/Flutter SDK installed);
  reviewer with a Dart SDK should run it. No PASS claim for Dart/Flutter
  integration, gen-l10n wiring, or on-device rendering: NOT_TESTED.

No new dependencies, fonts, or assets. Zero spend.

## Slice 2 (2026-12-25, Leader seq 8200-8201)

- Completed `fr`, `es`, `de`, `pt` ARB catalogs to 41/41 keys each,
  including `@version`/`@welcomeUser`/`@taskCount` placeholder metadata
  and ICU plural `taskCount` (=0/=1/other) in each; no `@@x-fallback`
  or scaffold status remains on those four. Gender-neutral greetings in
  es/pt. Registry `complete: true` for fr/es/de/pt and the Dart test
  expectation updated to `ar,en,fr,es,de,pt`.
- Checker `COMPLETE` is now ar/en/fr/es/de/pt, so a missing key in any
  of them fails instead of falling back; scaffold rules now apply to the
  remaining 8. Unit tests updated (scaffold examples moved fr->it) plus
  a new missing-French-key test: 12 tests.
- Measured in this run: checker PASS exit 0 (ar/en/fr/es/de/pt 41/41,
  8 scaffolds 0/41); 12 unit tests OK; negative probe on a copy with fr
  `settings` removed FAIL exit 1. Dart test NOT_RUN here (no SDK);
  gen-l10n/device/remaining 8 translations NOT_TESTED. No PASS claim
  beyond the checker and its unit tests.

## Slice 3 (2026-12-25, Leader seq 8309, task card seq 8317)

- Completed `it`, `ru`, `tr`, `fa` ARB catalogs to 41/41 keys each,
  including `@version`/`@welcomeUser`/`@taskCount` placeholder metadata
  and ICU plural `taskCount` in each (ru with =0/=1/few/many/other,
  the others =0/=1/other; fa RTL, gender-neutral it greeting); no
  `@@x-fallback` or scaffold status remains on those four. Registry
  `complete: true` for it/ru/tr/fa (fa keeps `rtl: true`) and the Dart
  test expectation updated to `ar,en,fr,es,de,pt,it,ru,tr,fa`.
- Checker `COMPLETE` is now the 10 languages above, so a missing key in
  any of them fails instead of falling back; scaffold rules now apply
  to the remaining 4 (`ur hi zh ja`). Unit tests updated (scaffold
  examples moved it->ur) plus a new missing-Italian-key test: 13 tests.
- Measured in this run: checker PASS exit 0 (10 complete 41/41,
  4 scaffolds 0/41); 13 unit tests OK; negative probe on a copy with it
  `settings` removed FAIL exit 1. Dart test NOT_RUN here (no SDK);
  gen-l10n/device/remaining 4 translations NOT_TESTED. No PASS claim
  beyond the checker and its unit tests.

## Slice 4 (2026-12-25, Leader seq 8556, task card seq 8555)

- Completed `ur`, `hi`, `zh`, `ja` ARB catalogs to 41/41 keys each,
  including `@version`/`@welcomeUser`/`@taskCount` placeholder metadata
  and ICU plural `taskCount` (=0/=1/other) in each (ur RTL, zh Simplified);
  no `@@x-fallback` or scaffold status remains on those four, and no
  scaffold catalogs remain at all. Registry `complete: true` for
  ur/hi/zh/ja (ur keeps `rtl: true`) and the Dart test expectation updated
  to all 14 codes.
- Checker `COMPLETE` is now all 14 languages, so a missing key in any of
  them fails instead of falling back. Unit tests updated (scaffold
  examples replaced by complete-locale checks) plus a new
  missing-Urdu-key test: 13 tests.
- Measured in this run: checker PASS exit 0 (14 complete 41/41,
  0 scaffolds); 13 unit tests OK; negative probe on a copy with ur
  `settings` removed FAIL exit 1. Dart test NOT_RUN here (no SDK);
  gen-l10n/device NOT_TESTED. No PASS claim beyond the checker and its
  unit tests.

## Slice 5 (2026-12-25, Leader seq 8666 task card + seq 8668)

- Coverage checker now also enforces, across all 14 locales against the
  en base: (1) placeholder metadata consistency -- each locale's `@key`
  metadata declares exactly the en placeholders with the same types, and
  no placeholders where en has none (en must declare exactly what it
  uses); (2) ICU plural consistency -- where en is a plural, every
  locale is a plural on the same argument with required `=0`, `=1` and
  `other` branches, extra CLDR categories (`zero/one/two/few/many`) and
  explicit `=N` allowed (ar `=2/few/many`, ru `few/many` pass), no
  duplicate or unknown selectors, no empty branch bodies, branch
  placeholders must be declared, and `other` must use `{arg}`; where en
  is not a plural/select, no locale may introduce one; braces must
  balance in every value. Duplicate error reporting for complete
  locales (complete loop + supported loop) was removed.
- No ARB catalog changed: all 14 shipped catalogs already satisfy the
  new rules. Changed files are only this README,
  `tools/l10n/check_coverage.py` and `tools/l10n/test_check_coverage.py`.
- Unit tests: 28 (15 new slice-5 tests, one per new rule plus the
  extra-CLDR-categories-allowed case; en/ar fixtures gained `=0`).
- Measured in this run: checker PASS exit 0 (14 complete 41/41,
  0 scaffolds); 28 unit tests OK; negative probes on copies of the
  shipped catalogs, one per new rule (missing =0/=1/other, duplicate
  selector, unknown selector, other without {count}, empty branch,
  plain value for a plural key, plural introduced where en is plain,
  metadata missing/type-mismatch/extra-name/declared-where-none,
  unbalanced braces) all FAIL exit 1 with the named rule. Dart test
  NOT_RUN here (no SDK); Flutter/gen-l10n/device/human translation
  NOT_TESTED. No PASS claim beyond the checker and its unit tests.

## Slice 6 (2026-12-25, Leader seq 8746 task card + seq 8748)

- Coverage checker now also enforces CLDR cardinal completeness: every
  locale must carry all of its CLDR cardinal categories as named plural
  branches (`CLDR_CATEGORIES` in the checker: ar zero/one/two/few/many/
  other; ru one/few/many/other; fr/es/pt/it one/many/other, many being
  the exact-millions form; en/de/tr/fa/ur/hi one/other; zh/ja other).
  Explicit `=N` branches are extra and do not substitute for a named
  category, and a named category that is not a CLDR cardinal category
  of that locale fails by name. Slice 5 rules (=0/=1/other required,
  metadata consistency, no duplicate/unknown/empty branches, other
  uses {arg}) are unchanged.
- Catalogs fixed where actually missing categories, `taskCount` only:
  ar gained zero/one/two, ru gained one, fr/es/pt/it gained one+many,
  en/de/tr/fa/ur/hi gained one; zh/ja already complete (other only).
  New branch texts reuse each catalog's existing =1/other wording.
- Unit tests: 35 (7 new slice-6 tests; fixtures now build each
  locale's plural from its CLDR category set).
- Measured in this run: checker PASS exit 0 (14 complete 41/41,
  0 scaffolds); 35 unit tests OK; 6 negative probes on copies
  (missing many fr, missing two ar, missing one ru, invalid one ja,
  invalid few de, =1 not substituting named one de) all FAIL exit 1
  naming the CLDR rule. Dart test NOT_RUN here (no SDK);
  Flutter/gen-l10n/device/human translation NOT_TESTED. No PASS claim
  beyond the checker and its unit tests.
