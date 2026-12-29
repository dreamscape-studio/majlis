/// I-242 — Shell home / chat-list screen (Flutter wiring).
///
/// Renders the [ChatListState] from chat_list_contract.dart inside
/// the I-241 shell home tab. Colours come only from
/// `Theme.of(context)` (the I-240 navy-gold tokens at the root);
/// spacing/radius/touch-target come from the I-240 token file.
/// No hex literal appears in this lane. Tapping a row hands the
/// validated chat id to [ShellHomeScreen.onOpenChat]; the caller
/// navigates with the I-241 contract (`chatListPath`). An
/// unroutable id never navigates: it shows an error instead
/// (fail closed). Arabic-first: all labels are Arabic and layout
/// uses directional padding, so RTL mirrors automatically.
/// NOT TESTED: Dart/Flutter compilation and device behaviour
/// (no SDK in this lane); see README.
library;

import 'package:flutter/material.dart';

import '../theme/majlis_theme_tokens.dart';
import 'chat_list_contract.dart';

class ShellHomeScreen extends StatefulWidget {
  const ShellHomeScreen({
    super.key,
    required this.state,
    required this.onOpenChat,
    this.onRetry,
    this.onRefresh,
    this.now,
  });

  final ChatListState state;

  /// Called with a validated chat id only.
  final ValueChanged<String> onOpenChat;

  /// Shown on the error state when non-null.
  final VoidCallback? onRetry;

  /// Enables pull-to-refresh on the ready state when non-null.
  final Future<void> Function()? onRefresh;

  /// Injected clock for relative-time labels (tests); defaults
  /// to the wall clock at build time.
  final DateTime? now;

  @override
  State<ShellHomeScreen> createState() => _ShellHomeScreenState();
}

class _ShellHomeScreenState extends State<ShellHomeScreen> {
  String _query = '';

  void _open(ChatListItem item) {
    if (!isRoutableChatId(item.id)) {
      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(content: Text('تعذر فتح هذه المحادثة')),
      );
      return;
    }
    widget.onOpenChat(item.id);
  }

  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);
    return Column(
      children: <Widget>[
        Padding(
          padding: const EdgeInsetsDirectional.fromSTEB(
            MajlisSpacing.md,
            MajlisSpacing.md,
            MajlisSpacing.md,
            MajlisSpacing.sm,
          ),
          child: SearchBar(
            hintText: 'ابحث في المحادثات',
            leading: const Icon(Icons.search),
            onChanged: (value) => setState(() => _query = value),
          ),
        ),
        Expanded(child: _body(theme)),
      ],
    );
  }

  Widget _body(ThemeData theme) {
    return switch (widget.state) {
      ChatListLoading() => const Center(
          child: CircularProgressIndicator(
            semanticsLabel: 'جارٍ تحميل المحادثات',
          ),
        ),
      ChatListEmpty() => const _StateMessage(
          icon: Icons.chat_bubble_outline,
          text: 'لا محادثات بعد',
        ),
      ChatListError(:final retryable) => _StateMessage(
          icon: Icons.error_outline,
          text: 'تعذر تحميل المحادثات',
          actionLabel: retryable && widget.onRetry != null
              ? 'إعادة المحاولة'
              : null,
          onAction: widget.onRetry,
        ),
      ChatListReady(:final items) => _list(theme, items),
    };
  }

  Widget _list(ThemeData theme, List<ChatListItem> items) {
    final visible = filterChatList(items, _query);
    if (visible.isEmpty) {
      return const _StateMessage(
        icon: Icons.search_off,
        text: 'لا نتائج مطابقة',
      );
    }
    final now = widget.now ?? DateTime.now();
    final list = ListView.separated(
      itemCount: visible.length,
      separatorBuilder: (context, index) => Divider(
        height: 1,
        indent: MajlisSpacing.md,
        endIndent: MajlisSpacing.md,
        color: theme.colorScheme.outline,
      ),
      itemBuilder: (context, index) =>
          _ChatRow(item: visible[index], now: now, onTap: _open),
    );
    final onRefresh = widget.onRefresh;
    return onRefresh == null
        ? list
        : RefreshIndicator(onRefresh: onRefresh, child: list);
  }
}

class _ChatRow extends StatelessWidget {
  const _ChatRow({required this.item, required this.now, required this.onTap});

  final ChatListItem item;
  final DateTime now;
  final ValueChanged<ChatListItem> onTap;

  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);
    final scheme = theme.colorScheme;
    final badge = unreadBadgeLabel(item.unreadCount);
    return Semantics(
      button: true,
      label: chatRowSemanticsLabel(item),
      onTap: () => onTap(item),
      child: ExcludeSemantics(
        child: InkWell(
        onTap: () => onTap(item),
        child: ConstrainedBox(
          constraints: const BoxConstraints(minHeight: majlisMinTouchTarget),
          child: Padding(
            padding: const EdgeInsetsDirectional.symmetric(
              horizontal: MajlisSpacing.md,
              vertical: MajlisSpacing.sm,
            ),
            child: Row(
              children: <Widget>[
                CircleAvatar(
                  backgroundColor: scheme.surface,
                  foregroundColor: scheme.primary,
                  child: Text(item.displayTitle.characters.first),
                ),
                const SizedBox(width: MajlisSpacing.md),
                Expanded(
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: <Widget>[
                      Row(
                        children: <Widget>[
                          Expanded(
                            child: Text(
                              item.displayTitle,
                              maxLines: 1,
                              overflow: TextOverflow.ellipsis,
                              style: theme.textTheme.titleMedium,
                            ),
                          ),
                          if (item.pinned)
                            Icon(
                              Icons.push_pin,
                              size: MajlisSpacing.md,
                              color: scheme.primary,
                              semanticLabel: 'مثبتة',
                            ),
                          if (item.muted)
                            Icon(
                              Icons.volume_off,
                              size: MajlisSpacing.md,
                              color: scheme.onSurfaceVariant,
                              semanticLabel: 'مكتومة',
                            ),
                          const SizedBox(width: MajlisSpacing.sm),
                          Text(
                            relativeTimeLabel(item.updatedAt, now),
                            style: theme.textTheme.bodySmall,
                          ),
                        ],
                      ),
                      const SizedBox(height: MajlisSpacing.xs),
                      Row(
                        children: <Widget>[
                          Expanded(
                            child: Text(
                              item.preview,
                              maxLines: 1,
                              overflow: TextOverflow.ellipsis,
                              style: theme.textTheme.bodyMedium?.copyWith(
                                color: scheme.onSurfaceVariant,
                              ),
                            ),
                          ),
                          if (badge != null)
                            Container(
                              padding: const EdgeInsetsDirectional.symmetric(
                                horizontal: MajlisSpacing.sm,
                                vertical: MajlisSpacing.xs / 2,
                              ),
                              decoration: BoxDecoration(
                                color: scheme.primary,
                                borderRadius:
                                    BorderRadius.circular(MajlisRadius.pill),
                              ),
                              child: Text(
                                badge,
                                style: theme.textTheme.labelSmall?.copyWith(
                                  color: scheme.onPrimary,
                                  fontWeight: FontWeight.w700,
                                ),
                              ),
                            ),
                        ],
                      ),
                    ],
                  ),
                ),
              ],
            ),
          ),
        ),
        ),
      ),
    );
  }
}

class _StateMessage extends StatelessWidget {
  const _StateMessage({
    required this.icon,
    required this.text,
    this.actionLabel,
    this.onAction,
  });

  final IconData icon;
  final String text;
  final String? actionLabel;
  final VoidCallback? onAction;

  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);
    return Center(
      child: Padding(
        padding: const EdgeInsetsDirectional.all(MajlisSpacing.lg),
        child: Column(
          mainAxisSize: MainAxisSize.min,
          children: <Widget>[
            Icon(icon, size: MajlisSpacing.xl, color: theme.colorScheme.primary),
            const SizedBox(height: MajlisSpacing.md),
            Text(text, style: theme.textTheme.bodyLarge),
            if (actionLabel != null) ...<Widget>[
              const SizedBox(height: MajlisSpacing.md),
              FilledButton(onPressed: onAction, child: Text(actionLabel!)),
            ],
          ],
        ),
      ),
    );
  }
}
