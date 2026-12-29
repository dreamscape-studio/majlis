/// I-242 — Majlis shell home / chat-list contract (pure Dart).
///
/// Wires the home tab of the I-241 shell navigation
/// (`ShellDestination.home`, `/`) to a chat list whose rows open
/// `ShellDestination.chat` (`/chat/:chatId`) through the I-241
/// contract, never through a hand-built path. No Flutter dependency
/// here, so every rule can be checked with a fake source; the widget
/// wiring lives in [chat_list_screen.dart] and reads colours from
/// the I-240 theme tokens via `Theme.of(context)`.
///
/// Fail-closed rules: an item whose id cannot be a single path
/// segment, a duplicate id, or a negative unread count makes the
/// whole list an error state instead of rendering a row that would
/// navigate somewhere wrong. Implementer: Muse 16 (G1/16).
/// Reviewer: Muse 17, as a non-implementer. No self-closure, no
/// overall PASS; acceptance and the I-00 gate stay with Leader.
library;

import '../navigation/shell_routes.dart';

/// One chat-list row, as delivered by the (injected) chat source.
class ChatListItem {
  const ChatListItem({
    required this.id,
    required this.title,
    required this.preview,
    required this.updatedAt,
    this.unreadCount = 0,
    this.pinned = false,
    this.muted = false,
  });

  /// Stable chat id; must be one non-empty path segment (I-241).
  final String id;

  /// Display title; blank titles render as a fixed placeholder,
  /// never as an empty tappable row.
  final String title;

  /// Last-message preview; may be empty.
  final String preview;

  /// Last activity, for ordering and the relative-time label.
  final DateTime updatedAt;

  /// Unread messages; negative values are a source error.
  final int unreadCount;

  final bool pinned;
  final bool muted;

  String get displayTitle {
    final trimmed = title.trim();
    return trimmed.isEmpty ? 'محادثة بلا عنوان' : trimmed;
  }
}

/// Why a chat list cannot be shown. Carries no raw source data, so
/// the UI can log/show the kind without leaking message content.
enum ChatListFailure { invalidId, duplicateId, negativeUnread, sourceError }

/// The four states the home screen can be in. Exactly one renders;
/// an error never renders a partial list beside it.
sealed class ChatListState {
  const ChatListState();
}

class ChatListLoading extends ChatListState {
  const ChatListLoading();
}

class ChatListReady extends ChatListState {
  const ChatListReady(this.items);

  /// Validated and ordered (pinned first, then newest, then id).
  final List<ChatListItem> items;
}

class ChatListEmpty extends ChatListState {
  const ChatListEmpty();
}

class ChatListError extends ChatListState {
  const ChatListError(this.failure, {this.retryable = true});

  final ChatListFailure failure;
  final bool retryable;
}

/// A chat id is usable only when I-241 can route to it: one
/// non-empty segment, no separators, no whitespace or controls.
bool isRoutableChatId(String id) {
  if (id.isEmpty || id.length > 128 || id.trim() != id) return false;
  if (id == '.' || id == '..') return false;
  for (final unit in id.codeUnits) {
    if (unit <= 0x20 || unit == 0x7F) return false;
    // Full Unicode whitespace class (White_Space property): NBSP,
    // OGHAM SPACE MARK, EN QUAD..HAIR SPACE, line/paragraph
    // separators, narrow NBSP, medium mathematical space and
    // ideographic space disguise an id just like an ASCII space.
    if (unit == 0x85 ||
        unit == 0xA0 ||
        unit == 0x1680 ||
        (unit >= 0x2000 && unit <= 0x200A) ||
        unit == 0x2028 ||
        unit == 0x2029 ||
        unit == 0x202F ||
        unit == 0x205F ||
        unit == 0x3000) {
      return false;
    }
    // Invisible format marks, bidi controls / isolates and
    // zero-width marks (incl. ZWNJ/ZWJ, word joiner and soft
    // hyphen) can disguise which chat a row opens; reject them.
    if (unit == 0xAD ||
        unit == 0x61C ||
        unit == 0x180E ||
        (unit >= 0x200B && unit <= 0x200F) ||
        (unit >= 0x202A && unit <= 0x202E) ||
        (unit >= 0x2060 && unit <= 0x2064) ||
        (unit >= 0x2066 && unit <= 0x206F) ||
        unit == 0xFEFF ||
        (unit >= 0xFFF9 && unit <= 0xFFFB)) {
      return false;
    }
  }
  return !id.contains('/') &&
      !id.contains('?') &&
      !id.contains('#') &&
      !id.contains('%') &&
      !id.contains('\\');
}

/// Validates and orders [items], or fails closed. Sorting is
/// deterministic: pinned first, then newest [ChatListItem.updatedAt],
/// then id ascending, so equal timestamps never reshuffle rows.
ChatListState resolveChatList(List<ChatListItem> items) {
  final seen = <String>{};
  for (final item in items) {
    if (!isRoutableChatId(item.id)) {
      return const ChatListError(ChatListFailure.invalidId);
    }
    if (!seen.add(item.id)) {
      return const ChatListError(ChatListFailure.duplicateId);
    }
    if (item.unreadCount < 0) {
      return const ChatListError(ChatListFailure.negativeUnread);
    }
  }
  if (items.isEmpty) return const ChatListEmpty();
  final ordered = List<ChatListItem>.of(items)
    ..sort((a, b) {
      if (a.pinned != b.pinned) return a.pinned ? -1 : 1;
      final byTime = b.updatedAt.compareTo(a.updatedAt);
      return byTime != 0 ? byTime : a.id.compareTo(b.id);
    });
  return ChatListReady(List<ChatListItem>.unmodifiable(ordered));
}

/// Boundary adapter: a fake or real source either yields items or
/// throws; a throw becomes a retryable error state, never a crash
/// and never a half-rendered list.
Future<ChatListState> loadChatList(
  Future<List<ChatListItem>> Function() source,
) async {
  try {
    return resolveChatList(await source());
  } catch (_) {
    return const ChatListError(ChatListFailure.sourceError);
  }
}

/// The route a row opens, built only through the I-241 contract.
/// Throws [ArgumentError] for an unroutable id; callers must treat
/// that as "do not navigate" (the screen shows an error instead).
String chatListPath(ChatListItem item) =>
    shellPath(ShellDestination.chat, chatId: item.id);

/// Arabic-aware search normalisation: strips vowel marks and
/// tatweel, folds ة/ه, ى/ي and hamza forms, and maps Eastern
/// Arabic digits to Western digits, so «مدرسة» finds «مدرسه» and
/// «٣» finds «3». Applied to both query and fields.
String normalizeChatSearch(String text) {
  final buffer = StringBuffer();
  for (final unit in text.trim().toLowerCase().codeUnits) {
    if ((unit >= 0x064B && unit <= 0x0652) || unit == 0x0640) continue;
    switch (unit) {
      case 0x0629: // ة -> ه
        buffer.writeCharCode(0x0647);
      case 0x0649: // ى -> ي
        buffer.writeCharCode(0x064A);
      case 0x0622 || 0x0623 || 0x0625: // آ أ إ -> ا
        buffer.writeCharCode(0x0627);
      default:
        if (unit >= 0x0660 && unit <= 0x0669) {
          buffer.writeCharCode(0x30 + unit - 0x0660);
        } else if (unit >= 0x06F0 && unit <= 0x06F9) {
          buffer.writeCharCode(0x30 + unit - 0x06F0);
        } else {
          buffer.writeCharCode(unit);
        }
    }
  }
  return buffer.toString();
}

/// Normalised substring filter over title and preview.
/// A blank query returns [items] unchanged (same order).
List<ChatListItem> filterChatList(List<ChatListItem> items, String query) {
  final needle = normalizeChatSearch(query);
  if (needle.isEmpty) return items;
  return items
      .where(
        (item) =>
            normalizeChatSearch(item.displayTitle).contains(needle) ||
            normalizeChatSearch(item.preview).contains(needle),
      )
      .toList(growable: false);
}

/// Unread badge text, or null when there is nothing unread.
/// Counts above 99 collapse to `99+` so the badge never widens
/// the row; the exact count stays in the semantics label.
String? unreadBadgeLabel(int unreadCount) {
  if (unreadCount <= 0) return null;
  return unreadCount > 99 ? '99+' : '$unreadCount';
}

/// Screen-reader label for a row: title, unread count, pinned and
/// muted are spoken, never carried by colour or icon alone.
String chatRowSemanticsLabel(ChatListItem item) {
  final parts = <String>[item.displayTitle];
  if (item.unreadCount == 1) {
    parts.add('رسالة واحدة غير مقروءة');
  } else if (item.unreadCount == 2) {
    parts.add('رسالتان غير مقروءتين');
  } else if (item.unreadCount >= 3 && item.unreadCount <= 10) {
    parts.add('${item.unreadCount} رسائل غير مقروءة');
  } else if (item.unreadCount > 10) {
    parts.add('${item.unreadCount} رسالة غير مقروءة');
  }
  if (item.pinned) parts.add('مثبتة');
  if (item.muted) parts.add('مكتومة');
  return parts.join('، ');
}

/// Arabic relative-time label with an injected [now] for tests.
/// Small clock skew (under 5 minutes ahead) reads as "now"; a
/// far-future timestamp shows its date instead of masquerading
/// as fresh, and never a negative duration.
String relativeTimeLabel(DateTime updatedAt, DateTime now) {
  final diff = now.difference(updatedAt);
  if (diff.isNegative && diff.inMinutes < -5) {
    final y = updatedAt.year.toString().padLeft(4, '0');
    final m = updatedAt.month.toString().padLeft(2, '0');
    final d = updatedAt.day.toString().padLeft(2, '0');
    return '$y-$m-$d';
  }
  if (diff.isNegative || diff.inMinutes < 1) return 'الآن';
  if (diff.inMinutes < 60) return 'قبل ${diff.inMinutes} دقيقة';
  if (diff.inHours < 24) return 'قبل ${diff.inHours} ساعة';
  if (diff.inDays < 7) return 'قبل ${diff.inDays} يوم';
  final y = updatedAt.year.toString().padLeft(4, '0');
  final m = updatedAt.month.toString().padLeft(2, '0');
  final d = updatedAt.day.toString().padLeft(2, '0');
  return '$y-$m-$d';
}
