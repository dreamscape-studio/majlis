#!/usr/bin/env python3
"""Static evidence checker for I-07 slice 1 (R1-R5) + slice 2 adapter + slice 3 detail + slice 3 R1 retry-after-notFound + slice 4 pagination/stale-cache + slice 5 return-state/detail-stale.
No Flutter SDK on this machine: verifies markers in source and the
drawn previews; does NOT compile or run Dart."""
import hashlib, pathlib, re, struct, sys
root = pathlib.Path(__file__).resolve().parent.parent
lib = root / 'app/lib/features/knowledge'
src = {p.name: p.read_text(encoding='utf-8') for p in sorted(lib.glob('*.dart'))}
all_src = '\n'.join(src.values())
tests_src = '\n'.join(
    p.read_text(encoding='utf-8')
    for p in sorted((root / 'app/test/features/knowledge').glob('*_test.dart')))
checks = []
def check(name, ok, detail=''):
    checks.append((name, bool(ok), detail))

# Catalog keys counted automatically (R2: total may change with I-03).
# 63 listed keys vs 62 interface members: formatSize reads 3 size keys
# and rawBytes reuses sizeBytes, so overrides track members, not keys.
keys = re.findall(r"'knowledge\.[A-Za-z]+'", src['knowledge_strings.dart'])
check('string_keys_unique', len(keys) == len(set(keys)) and len(keys) > 39,
      f'{len(keys)} keys')
iface = src['knowledge_strings.dart'].split(
    'abstract class KnowledgeStrings {')[1].split('\n}')[0]
members = re.findall(r'(?m)^  String (?:get )?(\w+)', iface)
check('interface_members_counted', len(members) == 62,
      f'{len(members)} members')
# Q26 first slice: bundled ar/en fallback retired from production lib
# to test fixtures; lib must not reference the fixture classes and the
# catalog adapter must not carry a fallback delegate.
check('no_bundled_fallback_in_lib',
      'ArabicKnowledgeStrings' not in all_src
      and 'EnglishKnowledgeStrings' not in all_src
      and 'fallback' not in src['knowledge_strings_l10n.dart'].split(
          'class AppLocalizationsKnowledgeStrings')[1],
      'lib clean, adapter fallback-free')
fixtures = (root / 'app/test/features/knowledge'
            / 'knowledge_strings_fixtures.dart').read_text(encoding='utf-8')
for cls in ('ArabicKnowledgeStrings', 'EnglishKnowledgeStrings'):
    body = fixtures.split(f'class {cls}')[1]
    body = body.split('\nclass ')[0]
    check(f'{cls}_fixture_implements_all_members',
          body.count('@override') == len(members),
          f"{body.count('@override')}/{len(members)} overrides")

states = ['loading', 'empty', 'noResults', 'filterEmpty', 'networkError',
          'offline', 'uploading', 'uploadFailed', 'tooLargeToPreview',
          'noPermission']
check('ten_spec_states', all(s in src['knowledge_models.dart'] for s in states),
      '10 states')
forbidden = ['Icons.delete', 'deleteItem', 'archiveItem', 'renameItem',
             'Icons.upload', 'startUpload', 'replaceItem']
check('no_delete_archive_rename_upload_start',
      not any(f in all_src for f in forbidden), 'none present')
check('touch_target_48', 'minTouchTarget = 48.0' in all_src)
check('exact_before_folded', 'matchTier' in src['knowledge_search.dart']
      and 'normalizeFolded' in src['knowledge_search.dart'])
check('new_from_addedAt', 'isNew' in src['knowledge_models.dart']
      and 'difference(addedAt)' in src['knowledge_models.dart'])
check('pro_copy_id_inside_pro',
      src['knowledge_detail_screen.dart'].index('ExpansionTile')
      < src['knowledge_detail_screen.dart'].index('s.copyId'))
check('external_host_announced', 'openExternal(url.host)' in src['knowledge_detail_screen.dart'])
check('updates_banner_no_silent_reorder', '_updatesWaiting' in src['knowledge_list_screen.dart'])

# R1 task-number search: explicit field + hyphen normalisation + test.
check('r1_task_number_field', 'final String? taskNumber' in src['knowledge_models.dart']
      and 'effectiveTaskNumber' in src['knowledge_models.dart'])
check('r1_hyphen_normalisation', 'normalizeTaskRef' in src['knowledge_search.dart']
      and 'effectiveTaskNumber' in src['knowledge_search.dart'])
check('r1_test_I_14_and_M_785', "'I-14'" in tests_src and "'M-785'" in tests_src)

# R2 correct action labels.
detail, lst = src['knowledge_detail_screen.dart'], src['knowledge_list_screen.dart']
check('r2_external_cancel_label', 'Text(s.cancel)' in detail
      and 's.clearSearch' not in detail)
banner = lst.split('if (_updatesWaiting)')[1].split('Padding(')[0]
check('r2_updates_banner_view_label', 'Text(s.view)' in banner
      and 's.showAll' not in banner)
check('r2_empty_state_refresh_label', 's.empty, s.refresh' in lst)
check('r2_new_keys_present', all(
    f"'knowledge.{k}'" in src['knowledge_strings.dart']
    for k in ('cancel', 'view', 'refresh', 'cachedError')))

# R3 public notification channel + cached-copy error banner.
check('r3_public_updates_controller',
      'class KnowledgeUpdatesController extends ChangeNotifier' in lst
      and 'void notifyBackgroundChange()' in lst
      and 'this.updatesController' in lst
      and 'Stream<void>? backgroundChanges' in lst
      and 'addListener(_onBackgroundChange)' in lst)
check('r3_cached_error_banner', 's.cachedError(' in lst
      and '_error!.message' in lst and '_snapshot!.fetchedAt' in lst)
check('r3_controller_and_cached_tests',
      'notifyBackgroundChange()' in tests_src and 'نسخة محفوظة' in tests_src)

# R4 single merged semantics label, relative time, highlight,
# middle truncation, bidi isolation.
check('r4_single_semantics_label', 'excludeSemantics: true' in lst
      and "parts.join(', ')" in lst)
check('r4_label_relative_and_replaced',
      'formatRelativeTime(s, item.changedAt, _now)' in lst
      and 'if (item.isReplaced) s.replaced' in lst)
check('r4_relative_time_visible_in_row', '• $relative' in lst)
check('r4_match_highlight', 'matchSpan(display, _query)' in lst
      and 'backgroundColor' in lst and 'MatchSpan? matchSpan' in src['knowledge_search.dart'])
check('r4_middle_truncation_keeps_extension',
      'middleTruncate(item.name, 42)' in lst
      and 'String middleTruncate' in src['knowledge_search.dart'])
check('r4_bidi_isolation', 'bidiIsolate(display)' in lst
      and '\\u2066' in src['knowledge_search.dart'])

# Non-blocking notes addressed.
check('detail_formatted_date_and_type', 'formatMediumDate' in detail
      and 's.fileType' in detail and 'addedAt.toLocal())' in detail
      and "'${item.addedAt.toLocal()}'" not in detail)
check('disabled_reason_and_image_fallback', 's.unavailableHere' in detail
      and 'errorBuilder' in detail and 's.previewUnavailable' in detail)

# Slice 2: repository adapter interface + fake + controller + UI wiring.
adapter = src.get('knowledge_repository_adapter.dart', '')
check('s2_adapter_interface_list_detail_search',
      'abstract class KnowledgeRepositoryAdapter' in adapter
      and 'Future<KnowledgeSnapshot> listItems()' in adapter
      and 'Future<KnowledgeItem?> itemDetail(String itemId)' in adapter
      and 'Future<List<KnowledgeItem>> searchItems(' in adapter)
check('s2_fake_adapter_contract',
      'class FakeKnowledgeRepositoryAdapter' in adapter
      and 'implements KnowledgeRepositoryAdapter, KnowledgeRepository' in adapter
      and 'nextFailure' in adapter and 'applyQuery(snapshot.items' in adapter)
check('s2_locked_detail_stripped',
      'canOpen: false' in adapter and 'previewText' not in adapter.split('canOpen: false')[0].split('return KnowledgeItem(')[-1])
check('s2_controller_phases_and_stale_guard',
      'enum KnowledgeAdapterPhase { idle, loading, ready, empty, error }' in adapter
      and 'class KnowledgeAdapterController extends ChangeNotifier' in adapter
      and 'if (token != _token) return false;' in adapter
      and 'Future<bool> retry()' in adapter)
check('s2_ui_wiring_loading_empty_error',
      'final KnowledgeRepositoryAdapter? adapter;' in lst
      and 'KnowledgeAdapterController(widget.adapter!)' in lst
      and 'LinearProgressIndicator' in lst
      and '_adapterSearch()' in lst
      and 'adapter: widget.adapter' in lst)
check('s2_adapter_exported',
      "export 'knowledge_repository_adapter.dart';" in src['knowledge.dart'])
check('s2_tests_present',
      'FakeKnowledgeRepositoryAdapter' in tests_src
      and 'controller drops stale' in tests_src
      and 'adapter: search error banners' in tests_src)

# Slice-2 review repairs R1-R3 (Muse 5 verdict seq 8426).
check('s2r1_cached_items_derived',
      'void _publishError(KnowledgeLoadException e)' in adapter
      and 'items = applyQuery(cached.items, query: query, filter: filter, sort: sort);' in adapter
      and adapter.count('_publishError(e);') == 2
      and 'controller R1: failed first load derives items from cached' in tests_src
      and 'controller R1: search error derives cached items for the query' in tests_src)
check('s2r2_announce_only_newest_success',
      'Future<bool> search(' in adapter
      and 'if (token != _token) return false;' in adapter
      and 'if (!mounted || !published) return;' in lst
      and 'controller R2: search reports published only on newest success' in tests_src)
check('s2r3_adapter_swap_reloads',
      'if (oldWidget.adapter != widget.adapter)' in lst
      and '_adapterController?.dispose();' in lst.split('oldWidget.adapter')[1].split('void dispose')[0]
      and 'adapter R3: swapping adapter reloads, null falls back' in tests_src)

# Slice 3: detail-screen adapter wiring + _snapshot fix + state tests.
check('s3_detail_controller_phases',
      'enum KnowledgeDetailPhase { idle, loading, ready, notFound, error }' in adapter
      and 'class KnowledgeDetailController extends ChangeNotifier' in adapter
      and 'applyNewerVersion()' in adapter
      and 'detail controller: seed, ready, notFound, error keeps seed' in tests_src
      and 'detail controller: newer copy waits for applyNewerVersion' in tests_src)
check('s3_detail_screen_wiring',
      'final KnowledgeRepositoryAdapter? adapter;' in detail
      and 'KnowledgeDetailController(adapter, seed: widget.item)' in detail
      and 's.detailNotFound' in detail
      and 'controller?.error != null' in detail
      and 'detail adapter: seed, fetched preview, not-found, retry' in tests_src
      and 'detail adapter: error banners over seed, retry recovers' in tests_src)
check('s3_snapshot_no_legacy_fallback',
      '_adapterController != null' in lst
      and '_adapterController?.snapshot ?? _legacySnapshot' not in lst
      and '_legacySnapshot = null;' in lst
      and 'legacy then adapter: no stale legacy items while loading' in tests_src)
check('s3_search_filter_state_tests',
      'search/filter state: load keeps filter+sort, retry keeps query' in tests_src
      and 'search state: filter change keeps the active query' in tests_src)
check('s3_detail_not_found_key',
      "'knowledge.detailNotFound'" in src['knowledge_strings.dart'])
check('s3r1_retry_after_notfound',
      'final String itemId;' in src['knowledge_repository_adapter.dart']
      and 'itemId = seed.id' in src['knowledge_repository_adapter.dart']
      and 'adapter.itemDetail(itemId)' in src['knowledge_repository_adapter.dart']
      and 'final id = item?.id;' not in src['knowledge_repository_adapter.dart']
      and 'detail controller: retry after notFound reaches ready' in tests_src)

# Slice 4: pagination/virtualization guard + stale cached-version handling.
pagination = src.get('knowledge_pagination.dart', '')
cache_policy = src.get('knowledge_cache_policy.dart', '')
check('s4_pagination_guard',
      'class KnowledgePaginationGuard' in pagination
      and 'static const int defaultPageSize = 50;' in pagination
      and 'bool get hasMore => visibleCount < _total;' in pagination
      and 'bool loadMore()' in pagination
      and '_limit = next < _total ? next : _total;' in pagination
      and 'void reset({int? total})' in pagination
      and 'void updateTotal(int total)' in pagination
      and 'List<T> visibleSlice<T>(List<T> items)' in pagination)
check('s4_pagination_and_policy_exported',
      "export 'knowledge_pagination.dart';" in src['knowledge.dart']
      and "export 'knowledge_cache_policy.dart';" in src['knowledge.dart'])
check('s4_list_builds_only_visible_slice_with_footer',
      '_pagination.updateTotal(items.length);' in lst
      and 'final visible = _pagination.visibleSlice(items);' in lst
      and 'itemCount: visible.length + (_pagination.hasMore ? 1 : 0)' in lst
      and 'Widget _loadMoreFooter()' in lst
      and "label: '${s.loadMore}, $showing'" in lst
      and 'Size.fromHeight(KnowledgeTokens.minTouchTarget)' in lst
      and 'void _loadMore()' in lst)
check('s4_reset_on_query_filter_sort_snapshot',
      lst.count('_pagination.reset();') >= 7
      and 'pagination: search change resets to the first page' in tests_src)
check('s4_honest_showing_announcements',
      'void _announceResultCount(int total)' in lst
      and 's.showingCount(_pagination.visibleCount, total)' in lst
      and '_announceResultCount(controller.items.length);' in lst
      and '_announceResultCount(_visible.length);' in lst)
check('s4_stale_policy_boundary_and_skew',
      'class KnowledgeCachePolicy' in cache_policy
      and 'static const Duration defaultStaleAfter = Duration(minutes: 15);' in cache_policy
      and 'if (!snapshot.fromCache) return false;' in cache_policy
      and 'if (age.isNegative) return false;' in cache_policy
      and 'return age > staleAfter;' in cache_policy
      and 'final DateTime Function()? clock;' in cache_policy)
check('s4_stale_banner_refresh_no_duplicate',
      'widget.cachePolicy.isStale(_snapshot!, now: widget.now)' in lst
      and 's.staleCache(_formatTime(_snapshot!.fetchedAt))' in lst
      and 'TextButton(onPressed: _refresh, child: Text(s.refresh))' in lst
      and lst.index('s.cachedError(') < lst.index('s.offline(') < lst.index('s.staleCache('))
check('s4_new_string_keys',
      all(f"'knowledge.{k}'" in src['knowledge_strings.dart']
          for k in ('loadMore', 'showingCount', 'staleCache')))
check('s4_tests_present',
      'pagination: loadMore grows by a page and caps at total' in tests_src
      and 'pagination: shrinking total clamps the window' in tests_src
      and 'stale: exactly at the threshold is not stale yet' in tests_src
      and 'stale: future fetchedAt (clock skew) is not stale' in tests_src
      and 'pagination adapter: large list shows first page + footer' in tests_src
      and 'pagination legacy: tap load more reveals next page' in tests_src
      and 'stale cache: banner with cached time, refresh reloads' in tests_src
      and 'stale cache: fresh cached copy shows no stale banner' in tests_src)

# Slice 5: return-state preservation + detail stale-cache banner.
list_state = src.get('knowledge_list_state.dart', '')
check('s5_list_view_state_value_object',
      'class KnowledgeListViewState' in list_state
      and all(f'final {f}' in list_state for f in
              ('String query', 'KnowledgeFilter filter',
               'KnowledgeSort sort', 'int visibleCount',
               'double scrollOffset'))
      and "export 'knowledge_list_state.dart';" in src['knowledge.dart'])
check('s5_capture_and_restore_on_return_no_reload',
      'final saved = KnowledgeListViewState(' in lst
      and '_pagination.restoreVisibleCount(saved.visibleCount);' in lst
      and '_searchController.text = saved.query;' in lst
      and '_scrollController.jumpTo(target);' in lst
      and 'void restoreVisibleCount(int count)' in pagination)
check('s5_detail_stale_banner_shared_policy',
      'final KnowledgeSnapshot? snapshot;' in detail
      and 'widget.cachePolicy.isStale(snapshot, now: widget.now)' in detail
      and 's.staleCache(_formatTime(_snapshot!.fetchedAt))' in detail
      and 'snapshot: _snapshot,' in lst
      and 'cachePolicy: widget.cachePolicy,' in lst)
check('s5_detail_stale_precedence_and_refresh',
      'if (_controller?.error != null || _newerVersion) return false;' in detail
      and 'KnowledgeDetailPhase.ready' in detail
      and 'Future<void> _refreshStale()' in detail
      and 'widget.repository.refresh()' in detail
      and detail.index('if (_newerVersion)') < detail.index('else if (_staleCache)'))
check('s5_detail_imports_present',
      detail.startswith("import 'package:flutter/material.dart';")
      and "import 'knowledge_cache_policy.dart';" in detail)
check('s5_tests_present',
      'pagination: restoreVisibleCount reopens the revealed window' in tests_src
      and 'list view state: value equality over all five fields' in tests_src
      and 'return from detail: pagination, search kept, no reload (slice 5)' in tests_src
      and 'detail stale cache: banner with cached time (slice 5)' in tests_src
      and 'detail stale cache: refresh reloads and clears (slice 5)' in tests_src
      and 'detail stale cache: newer-version banner wins, no duplicate' in tests_src)
check('s5_preview_in_generator',
      'return_detail_stale_ar' in (root / 'evidence/make_previews.py').read_text(encoding='utf-8'))

test_count = len(re.findall(r"\b(?:test|testWidgets)\('", tests_src))
check('dart_tests_present', test_count >= 15,
      f'{test_count} tests (NOT_RUN: no Dart SDK)')

# R5 + slice-3/4/5 previews: 9 files, all 390x844, states split across two sheets,
# generator uses script-matched fonts (no missing-glyph boxes).
expected = ['i07-list-ar-390.png', 'i07-list-en-390.png',
            'i07-detail-ar-390.png', 'i07-states-a-ar-390.png',
            'i07-states-b-ar-390.png', 'i07-detail-states-ar-390.png',
            'i07-search-filter-ar-390.png',
            'i07-pagination-stale-ar-390.png',
            'i07-return-detail-stale-ar-390.png']
shots = [root / 'evidence/screenshots' / name for name in expected]
def png_size(p):
    d = p.read_bytes()[:24]
    return struct.unpack('>II', d[16:24]) if d[:8] == b'\x89PNG\r\n\x1a\n' else (0, 0)
check('r5_previews_390x844', all(p.exists() and png_size(p) == (390, 844)
      for p in shots), f'{[png_size(p) for p in shots if p.exists()]}')
gen = (root / 'evidence/make_previews.py').read_text(encoding='utf-8')
check('r5_preview_generator_fonts', 'NotoSansArabic' in gen
      and 'NotoSans-%s' in gen and '□' not in gen)
check('r5_states_coverage_in_generator', all(
    marker in gen for marker in
    ('التحميل', 'فارغ', 'لا نتائج بحث', 'مرشح فارغ', 'خطأ الشبكة',
     'غير متصل', 'الرفع جارٍ', 'فشل الرفع', 'ضخم لا يُعاين', 'لا صلاحية')))
check('s4_preview_pagination_stale_in_generator',
      'pagination_stale_ar' in gen and 'عرض المزيد' in gen
      and 'نسخة محفوظة قديمة' in gen)

manifest = root / 'evidence' / 'MANIFEST.sha256'
if manifest.exists():
    bad = []
    for line in manifest.read_text().splitlines():
        if not line.strip():
            continue
        digest, rel = line.split('  ', 1)
        p = root / rel
        if not p.exists() or hashlib.sha256(p.read_bytes()).hexdigest() != digest:
            bad.append(rel)
    check('manifest_hashes', not bad, f'bad={bad}')
else:
    check('manifest_hashes', False, 'MANIFEST.sha256 missing')

failed = 0
for name, ok, detail in checks:
    print(f"{'PASS' if ok else 'FAIL'} {name} {detail}")
    failed += 0 if ok else 1
print(f"TOTAL {len(checks)-failed}/{len(checks)} PASS, {failed} FAIL")
print('NOT_RUN flutter analyze / flutter test (no Flutter/Dart SDK here)')
sys.exit(1 if failed else 0)
