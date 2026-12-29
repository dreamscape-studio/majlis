/// I-242 example — wiring the shell home chat list at the boundary.
/// Example only, not shipped app code. A fake source stands in for
/// the real chat store; opening a row goes through the I-241 route
/// contract (`chatListPath`), and the caller would hand that path
/// to the shell router. Arabic-first root locale (RTL).
library;

import 'package:flutter/material.dart';

import '../../theme/majlis_theme.dart';
import '../chat_list_contract.dart';
import '../chat_list_screen.dart';

/// Fake boundary source: two rows, one pinned with unread mail.
Future<List<ChatListItem>> fakeChatSource() async => <ChatListItem>[
      ChatListItem(
        id: 'room-1',
        title: 'مجلس العائلة',
        preview: 'أهلًا بالجميع',
        updatedAt: DateTime.utc(2026, 12, 28, 4),
        unreadCount: 3,
        pinned: true,
      ),
      ChatListItem(
        id: 'room-2',
        title: 'فريق العمل',
        preview: 'تم إرسال الملف',
        updatedAt: DateTime.utc(2026, 12, 28, 3),
        muted: true,
      ),
    ];

class ShellHomeExample extends StatelessWidget {
  const ShellHomeExample({super.key, required this.onNavigate});

  /// Receives the I-241 path, e.g. `/chat/room-1`.
  final ValueChanged<String> onNavigate;

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      theme: buildMajlisTheme(),
      locale: const Locale('ar'),
      home: Scaffold(
        body: FutureBuilder<ChatListState>(
          future: loadChatList(fakeChatSource),
          builder: (context, snapshot) => ShellHomeScreen(
            state: snapshot.data ?? const ChatListLoading(),
            onOpenChat: (chatId) => onNavigate(
              chatListPath(
                ChatListItem(
                  id: chatId,
                  title: '',
                  preview: '',
                  updatedAt: DateTime.utc(2026),
                ),
              ),
            ),
          ),
        ),
      ),
    );
  }
}
