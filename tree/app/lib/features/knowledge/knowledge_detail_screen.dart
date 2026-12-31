import 'package:flutter/material.dart';
import 'package:flutter/scheduler.dart';
import 'package:flutter/semantics.dart';
import 'package:flutter/services.dart';

import 'knowledge_cache_policy.dart';
import 'knowledge_models.dart';
import 'knowledge_repository.dart';
import 'knowledge_repository_adapter.dart';
import 'knowledge_search.dart';
import 'knowledge_strings.dart';
import 'knowledge_theme.dart';

/// Detail: preview, copy name, Pro section (id/hash, copy id inside Pro),
/// external-link destination announced before opening, newer-version
/// banner, local-upload follow-up. No delete/rename/replace (spec 4).
///
/// Slice 5: when the list snapshot this detail came from is a stale
/// cached copy (same [KnowledgeCachePolicy] as the list: fromCache
/// and strictly older than 15 minutes), a stale banner with the
/// cached time and a Refresh action labels the seed copy. The error
/// and newer-version banners take precedence, so the reader never
/// sees two banners for the same copy; once an adapter fetch lands
/// (ready) the fetched copy is current and no stale banner shows.
///
/// Slice 3: with an [adapter], the screen fetches its own detail by id
/// through [KnowledgeDetailController] — [item] is the seed shown while
/// loading, a null fetch lands in the not-found state, a failure keeps
/// the seed under a retry banner, and a newer fetched copy waits behind
/// the newer-version banner until Reload applies it. Without an adapter
/// the seed is shown as-is (slice-1 behaviour).
class KnowledgeDetailScreen extends StatefulWidget {
  const KnowledgeDetailScreen({
    super.key,
    required this.item,
    required this.strings,
    required this.repository,
    this.adapter,
    this.snapshot,
    this.cachePolicy = const KnowledgeCachePolicy(),
    this.now,
    this.newerVersionAvailable = false,
    this.onReload,
    this.onDownload,
    this.onOpenExternal,
    this.previewLimitBytes = 2 * 1024 * 1024,
  });

  /// Seed item (the tapped list row); replaced by the adapter fetch.
  final KnowledgeItem item;
  final KnowledgeStrings strings;
  final KnowledgeRepository repository;

  /// Slice-3 detail adapter; null keeps the seed-only screen.
  final KnowledgeRepositoryAdapter? adapter;

  /// Slice 5: the list snapshot the seed came from, for stale-cache
  /// labelling; null means no stale banner can be shown.
  final KnowledgeSnapshot? snapshot;

  /// Slice 5: stale rule shared with the list (default 15 minutes).
  final KnowledgeCachePolicy cachePolicy;

  /// Slice 5: injectable clock for the stale check (tests).
  final DateTime? now;
  final bool newerVersionAvailable;
  final VoidCallback? onReload;
  final VoidCallback? onDownload;
  final void Function(Uri url)? onOpenExternal;
  final int previewLimitBytes;

  @override
  State<KnowledgeDetailScreen> createState() => _KnowledgeDetailScreenState();
}

class _KnowledgeDetailScreenState extends State<KnowledgeDetailScreen> {
  KnowledgeDetailController? _controller;

  /// Slice 5 legacy refresh result: item/snapshot reloaded through
  /// the repository when there is no adapter to fetch by id.
  KnowledgeItem? _refreshedItem;
  KnowledgeSnapshot? _refreshedSnapshot;
  String? _staleRefreshError;

  KnowledgeStrings get s => widget.strings;
  KnowledgeItem? get _item =>
      _controller?.item ?? _refreshedItem ?? widget.item;
  KnowledgeSnapshot? get _snapshot =>
      _refreshedSnapshot ?? widget.snapshot;

  /// Stale only while the seed copy is what is on screen: no adapter
  /// fetch has landed yet (loading/error keep the seed), the error
  /// and newer-version banners are not already explaining it, and
  /// the shared policy calls the snapshot stale.
  bool get _staleCache {
    final snapshot = _snapshot;
    if (snapshot == null) return false;
    if (_controller?.error != null || _newerVersion) return false;
    final phase = _controller?.phase;
    if (phase == KnowledgeDetailPhase.ready ||
        phase == KnowledgeDetailPhase.notFound) {
      return false;
    }
    return widget.cachePolicy.isStale(snapshot, now: widget.now);
  }

  /// Refresh from the stale banner: adapter fetch when there is
  /// one, the caller's reload when given, otherwise a repository
  /// reload that re-reads this item by id. A failure keeps the
  /// stale copy and says so instead of clearing the banner.
  Future<void> _refreshStale() async {
    final controller = _controller;
    if (controller != null) {
      await controller.load();
      return;
    }
    if (widget.onReload != null) {
      widget.onReload!();
      return;
    }
    try {
      final snap = await widget.repository.refresh();
      if (!mounted) return;
      setState(() {
        _refreshedSnapshot = snap;
        _staleRefreshError = null;
        for (final candidate in snap.items) {
          if (candidate.id == widget.item.id) _refreshedItem = candidate;
        }
      });
    } on KnowledgeLoadException catch (e) {
      if (!mounted) return;
      setState(() {
        _refreshedSnapshot = e.cached ?? _snapshot;
        _staleRefreshError = e.message;
      });
    }
  }
  bool get _newerVersion =>
      widget.newerVersionAvailable ||
      (_controller?.newerVersionAvailable ?? false);

  VoidCallback? get _reload {
    if (widget.onReload != null) return widget.onReload;
    final controller = _controller;
    if (controller == null) return null;
    return () {
      if (controller.newerVersionAvailable) {
        controller.applyNewerVersion();
      } else {
        controller.load();
      }
    };
  }

  void _startController() {
    final adapter = widget.adapter;
    if (adapter == null) return;
    _controller = KnowledgeDetailController(adapter, seed: widget.item)
      ..addListener(_onDetailChange);
    _controller!.load();
  }

  void _onDetailChange() {
    if (!mounted) return;
    if (WidgetsBinding.instance.schedulerPhase == SchedulerPhase.idle) {
      setState(() {});
    } else {
      WidgetsBinding.instance.addPostFrameCallback((_) {
        if (mounted) setState(() {});
      });
    }
  }

  @override
  void initState() {
    super.initState();
    _startController();
  }

  @override
  void didUpdateWidget(KnowledgeDetailScreen oldWidget) {
    super.didUpdateWidget(oldWidget);
    if (oldWidget.adapter != widget.adapter ||
        oldWidget.item.id != widget.item.id) {
      _controller?.removeListener(_onDetailChange);
      _controller?.dispose();
      _controller = null;
      _startController();
    }
  }

  @override
  void dispose() {
    _controller?.removeListener(_onDetailChange);
    _controller?.dispose();
    super.dispose();
  }



  String _formatTime(DateTime time) =>
      TimeOfDay.fromDateTime(time).format(context);

  /// O3 slice2 R12: clipboard write with spoken + visible
  /// confirmation (was silent for TalkBack and sighted alike).
  Future<void> _copy(BuildContext context, String text) async {
    await Clipboard.setData(ClipboardData(text: text));
    if (!context.mounted) return;
    SemanticsService.announce(s.copied, Directionality.of(context));
    ScaffoldMessenger.of(context)
        .showSnackBar(SnackBar(content: Text(s.copied)));
  }

  /// Localised medium date + time, never a raw DateTime dump.
  String _formatDate(BuildContext context, DateTime time) {
    final localizations = MaterialLocalizations.of(context);
    return '${localizations.formatMediumDate(time)} '
        '${localizations.formatTimeOfDay(TimeOfDay.fromDateTime(time))}';
  }

  @override
  Widget build(BuildContext context) {
    // O3-01: light surface over the app's dark theme left body text
    // at 1.17:1 contrast. Wrap every state (main/not-found/no-access)
    // in a full light theme + ink default text; Builder so explicit
    // styles below read the light theme, not the dark app theme.
    return Theme(
      data: ThemeData(
        brightness: Brightness.light,
        useMaterial3: true,
        colorScheme: const ColorScheme.light(
          primary: KnowledgeTokens.navy,
          surface: KnowledgeTokens.surface,
          onSurface: KnowledgeTokens.ink,
        ),
      ),
      child: Builder(
        builder: (context) => DefaultTextStyle.merge(
          style: const TextStyle(color: KnowledgeTokens.ink),
          child: _buildScaffold(context),
        ),
      ),
    );
  }

  Widget _buildScaffold(BuildContext context) {
    final controller = _controller;
    if (controller?.phase == KnowledgeDetailPhase.notFound) {
      return Scaffold(
        appBar: AppBar(title: Text(s.title)),
        body: Center(
          child: Column(
            mainAxisSize: MainAxisSize.min,
            children: [
              const Icon(Icons.search_off, size: 48,
                  color: KnowledgeTokens.navy),
              const SizedBox(height: 12),
              Text(s.detailNotFound),
              const SizedBox(height: 12),
              FilledButton(
                onPressed: () => controller!.retry(),
                child: Text(s.retry),
              ),
            ],
          ),
        ),
      );
    }
    final item = _item ?? widget.item;
    if (!item.canOpen) {
      return Scaffold(
        appBar: AppBar(title: Text(s.title)),
        body: Center(
          child: Column(
            mainAxisSize: MainAxisSize.min,
            children: [
              const Icon(Icons.lock, size: 48, color: KnowledgeTokens.navy),
              const SizedBox(height: 12),
              Text(s.noPermission),
            ],
          ),
        ),
      );
    }
    return Scaffold(
      backgroundColor: KnowledgeTokens.surface,
      appBar: AppBar(
        backgroundColor: KnowledgeTokens.navy,
        foregroundColor: Colors.white,
        title: Text(item.name, maxLines: 1, overflow: TextOverflow.ellipsis),
      ),
      body: ListView(
        padding: const EdgeInsets.all(16),
        children: [
          if (controller?.isLoading ?? false) ...[
            LinearProgressIndicator(minHeight: 2, semanticsLabel: s.loading),
            const SizedBox(height: 12),
          ],
          if (controller?.error != null)
            MaterialBanner(
              // O3 slice2 R6: async error announces itself.
              content: Semantics(
                  liveRegion: true,
                  child: Text(controller!.error!.message)),
              actions: [
                TextButton(
                  onPressed: () => controller.retry(),
                  child: Text(s.retry),
                ),
              ],
            ),
          if (_newerVersion)
            MaterialBanner(
              content: Semantics(
                  liveRegion: true, child: Text(s.newerVersion)),
              actions: [
                Tooltip(
                  message: _reload == null ? s.unavailableHere : s.reload,
                  child: TextButton(onPressed: _reload, child: Text(s.reload)),
                ),
              ],
            )
          else if (_staleCache)
            MaterialBanner(
              // Decorative: no empty TalkBack stop (R11).
              leading: const ExcludeSemantics(child: Icon(Icons.schedule)),
              content: Semantics(
                liveRegion: true,
                child: Text(_staleRefreshError == null
                    ? s.staleCache(_formatTime(_snapshot!.fetchedAt))
                    : s.cachedError(_staleRefreshError!,
                        _formatTime(_snapshot!.fetchedAt))),
              ),
              actions: [
                TextButton(
                    onPressed: _refreshStale, child: Text(s.refresh)),
              ],
            ),
          // O3-06: plain Text, not SelectableText (24dp read-only
          // textfield node, long-press-only copy); the copy-name
          // button below is the one-tap alternative.
          Text(bidiIsolate(item.name),
              style: Theme.of(context).textTheme.titleMedium),
          const SizedBox(height: 8),
          Text('${item.owner} • ${bidiIsolate(s.formatSize(item.sizeBytes))} '
              '(${s.rawBytes(item.sizeBytes)})'),
          if (item.extension.isNotEmpty)
            Text('${s.fileType}: ${bidiIsolate(item.extension.toUpperCase())}'),
          Text('${s.addedOn}: ${_formatDate(context, item.addedAt.toLocal())}'),
          if (item.replacedAt != null)
            Text('${s.replaced}: '
                '${_formatDate(context, item.replacedAt!.toLocal())}'),
          const SizedBox(height: 16),
          _preview(context, item),
          const SizedBox(height: 16),
          Wrap(
            spacing: KnowledgeTokens.actionGap,
            children: [
              Tooltip(
                message: widget.onDownload == null ? s.unavailableHere : s.download,
                child: FilledButton.icon(
                  onPressed: widget.onDownload,
                  icon: const Icon(Icons.download),
                  label: Text(s.download),
                ),
              ),
              OutlinedButton.icon(
                onPressed: () => _copy(context, item.name),
                icon: const Icon(Icons.copy),
                label: Text(s.copyName),
              ),
              if (item.url != null)
                OutlinedButton.icon(
                  onPressed: () => _confirmExternal(context, item.url!),
                  icon: const Icon(Icons.open_in_new),
                  label: Text(s.openExternal(item.url!.host)),
                ),
            ],
          ),
          if (widget.onDownload == null) ...[
            const SizedBox(height: 8),
            Text(s.unavailableHere,
                style: Theme.of(context).textTheme.bodySmall),
          ],
          if (item.uploadState == LocalUploadState.uploading) ...[
            const SizedBox(height: 16),
            LinearProgressIndicator(
              value: item.uploadProgress,
              semanticsLabel:
                  s.uploading((item.uploadProgress * 100).round()),
              // Plain number only: progress-bar semantics reject
              // percent-suffixed/localized values; the label above
              // already speaks the percent.
              semanticsValue: '${(item.uploadProgress * 100).round()}',
            ),
            Text(s.uploading((item.uploadProgress * 100).round())),
            TextButton(
              onPressed: () => widget.repository.cancelLocalUpload(item.id),
              child: Text(s.cancelUpload),
            ),
          ],
          if (item.uploadState == LocalUploadState.failed) ...[
            const SizedBox(height: 16),
            Text('${s.uploadFailed}${item.uploadError == null ? '' : ': ${item.uploadError}'}'),
            Wrap(
              spacing: KnowledgeTokens.actionGap,
              children: [
                FilledButton(
                  onPressed: () => widget.repository.retryLocalUpload(item.id),
                  child: Text(s.retry),
                ),
                OutlinedButton(
                  onPressed: () => widget.repository.removeLocalItem(item.id),
                  child: Text(s.removeLocal),
                ),
              ],
            ),
          ],
          const SizedBox(height: 16),
          ExpansionTile(
            title: Text(s.proSection),
            children: [
              ListTile(title: Text(s.idLabel), subtitle: SelectableText(item.id)),
              if (item.hash != null)
                ListTile(
                    title: Text(s.hashLabel),
                    subtitle: SelectableText(item.hash!)),
              Align(
                alignment: AlignmentDirectional.centerStart,
                child: TextButton.icon(
                  onPressed: () => _copy(context, item.id),
                  icon: const Icon(Icons.copy),
                  label: Text(s.copyId),
                ),
              ),
            ],
          ),
        ],
      ),
    );
  }

  Widget _preview(BuildContext context, KnowledgeItem item) {
    if (item.sizeBytes > widget.previewLimitBytes) {
      return Card(
        child: ListTile(
          leading: const Icon(Icons.insert_drive_file),
          title: Text(s.tooLargeToPreview),
          subtitle: Text(s.formatSize(item.sizeBytes)),
          trailing: IconButton(
            tooltip: s.download,
            icon: const Icon(Icons.download),
            onPressed: widget.onDownload,
          ),
        ),
      );
    }
    if (item.kind == KnowledgeKind.image && item.url != null) {
      return InteractiveViewer(
        child: Image.network(
          item.url.toString(),
          semanticLabel: item.name,
          fit: BoxFit.contain,
          errorBuilder: (context, error, stackTrace) => Card(
            child: ListTile(
              leading: const Icon(Icons.broken_image),
              title: Text(s.previewUnavailable),
              subtitle: Text(bidiIsolate(item.name)),
            ),
          ),
        ),
      );
    }
    if (item.previewText != null) {
      // Direction follows the content's first strong character.
      final arabicFirst =
          RegExp(r'^[\s\d\W]*[\u0600-\u06FF]').hasMatch(item.previewText!);
      return Directionality(
        textDirection: arabicFirst ? TextDirection.rtl : TextDirection.ltr,
        child: SelectableText(item.previewText!),
      );
    }
    return Card(
      child: ListTile(
        leading: const Icon(Icons.insert_drive_file),
        title: Text(item.extension.toUpperCase()),
        subtitle: Text(s.formatSize(item.sizeBytes)),
      ),
    );
  }

  Future<void> _confirmExternal(BuildContext context, Uri url) async {
    final confirmed = await showDialog<bool>(
      context: context,
      builder: (_) => AlertDialog(
        content: Text(s.openExternal(url.host)),
        actions: [
          TextButton(
              onPressed: () => Navigator.pop(context, false),
              child: Text(s.cancel)),
          FilledButton(
              onPressed: () => Navigator.pop(context, true),
              child: Text(s.openExternal(url.host))),
        ],
      ),
    );
    if (confirmed == true) widget.onOpenExternal?.call(url);
  }
}
