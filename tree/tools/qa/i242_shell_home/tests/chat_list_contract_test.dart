/// I-242 boundary tests for the chat-list contract, with a fake
/// source. NOT_RUN in this lane (no Dart SDK); run with
/// `dart test` once the package exists. The structural mirror in
/// test_shell_home.py pins the same rules meanwhile.
library;

import 'package:test/test.dart';

import '../chat_list_contract.dart';

ChatListItem item(
  String id, {
  int unread = 0,
  bool pinned = false,
  DateTime? at,
}) =>
    ChatListItem(
      id: id,
      title: 'عنوان $id',
      preview: 'معاينة',
      updatedAt: at ?? DateTime.utc(2026, 12, 28),
      unreadCount: unread,
      pinned: pinned,
    );

void main() {
  test('pinned first, then newest, then id', () {
    final state = resolveChatList(<ChatListItem>[
      item('b', at: DateTime.utc(2026, 12, 28, 2)),
      item('a', at: DateTime.utc(2026, 12, 28, 2)),
      item('z', pinned: true, at: DateTime.utc(2026, 12, 27)),
    ]);
    expect(state, isA<ChatListReady>());
    expect(
      (state as ChatListReady).items.map((e) => e.id),
      <String>['z', 'a', 'b'],
    );
  });

  test('unroutable, duplicate and negative unread fail closed', () {
    expect(resolveChatList(<ChatListItem>[item('a/b')]),
        isA<ChatListError>());
    expect(resolveChatList(<ChatListItem>[item('a'), item('a')]),
        isA<ChatListError>());
    expect(resolveChatList(<ChatListItem>[item('a', unread: -1)]),
        isA<ChatListError>());
    expect(resolveChatList(const <ChatListItem>[]), isA<ChatListEmpty>());
  });

  test('unicode whitespace and invisible marks fail closed (R1)', () {
    // One boundary case per class: NBSP, ideographic space,
    // ZWNJ, ZWJ, word joiner, soft hyphen.
    for (final bad in <String>[
      'a\u00A0b',
      'a\u3000b',
      'a\u200Cb',
      'a\u200Db',
      'a\u2060b',
      'a\u00ADb',
    ]) {
      expect(isRoutableChatId(bad), isFalse, reason: bad.codeUnits.join(','));
      expect(resolveChatList(<ChatListItem>[item(bad)]),
          isA<ChatListError>());
    }
  });

  test('row path goes through the I-241 contract', () {
    expect(chatListPath(item('room-1')), '/chat/room-1');
    expect(() => chatListPath(item('a?b')), throwsArgumentError);
  });

  test('fake source throw becomes a retryable error state', () async {
    final state = await loadChatList(() async => throw StateError('x'));
    expect(state, isA<ChatListError>());
    expect((state as ChatListError).retryable, isTrue);
  });

  test('badge, semantics and relative time', () {
    expect(unreadBadgeLabel(0), isNull);
    expect(unreadBadgeLabel(100), '99+');
    expect(chatRowSemanticsLabel(item('a', unread: 2)), contains('2'));
    final now = DateTime.utc(2026, 12, 28, 12);
    expect(relativeTimeLabel(now.add(const Duration(hours: 1)), now),
        'الآن');
    expect(
      relativeTimeLabel(now.subtract(const Duration(minutes: 5)), now),
      'قبل 5 دقيقة',
    );
  });
}
