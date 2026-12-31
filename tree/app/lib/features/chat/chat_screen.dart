// Majlis chat screen: compose/list over ChatController, which seals
// to the peer, enqueues on the relay, polls and opens. Navy-gold,
// Simple surface by default; Pro mode adds envelope diagnostics
// under each bubble. All UI text via AppLocalizations (chat* keys).
// Q07: the message count is a MajlisOdometerCounter fed only by
// controller.messages.length (real opened messages on this device,
// never a seeded/invented number); it rolls when send/poll changes
// that length and snaps under reduced motion (component contract).
// The loopback notice is always visible in the shipped self-chat so
// nobody mistakes it for a paired peer conversation, and nothing here
// claims a verified sender (envelope v1 has no sender authentication
// until Nero's signing decision).
import 'package:flutter/material.dart';

import '../../l10n/generated/app_localizations.dart';
import '../design/liquid_glass.dart';
import '../design/odometer_counter.dart';
import 'chat_controller.dart';

class ChatScreen extends StatefulWidget {
  const ChatScreen({
    super.key,
    required this.controller,
    this.proMode = false,
    this.showLoopbackNotice = true,
  });

  final ChatController controller;

  /// Pro diagnostics: relay sequence + sealed-envelope size per bubble,
  /// and the failed-to-open count. Simple mode hides all of it.
  final bool proMode;
  final bool showLoopbackNotice;

  @override
  State<ChatScreen> createState() => _ChatScreenState();
}

class _ChatScreenState extends State<ChatScreen> {
  final _compose = TextEditingController();
  bool _busy = false;
  bool _sendFailed = false;

  @override
  void initState() {
    super.initState();
    _refresh();
  }

  @override
  void dispose() {
    _compose.dispose();
    super.dispose();
  }

  Future<void> _refresh() async {
    await widget.controller.poll();
    if (mounted) setState(() {});
  }

  Future<void> _send() async {
    final text = _compose.text.trim();
    if (text.isEmpty || _busy) return;
    setState(() {
      _busy = true;
      _sendFailed = false;
    });
    try {
      await widget.controller.send(text);
      _compose.clear();
      // Fetch back whatever the relay now holds for us (in the shipped
      // self-loopback this is the just-sealed envelope, opened here).
      await widget.controller.poll();
    } catch (_) {
      _sendFailed = true;
    }
    if (mounted) {
      setState(() => _busy = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    final strings = AppLocalizations.of(context);
    final messages = widget.controller.messages;
    return Scaffold(
      appBar: AppBar(
        title: Text(strings.chatTitle),
        actions: [
          IconButton(
            icon: const Icon(Icons.refresh),
            tooltip: strings.chatRefresh,
            onPressed: _busy ? null : _refresh,
          ),
        ],
      ),
      body: GlassBackground(child: Column(
        children: [
          if (widget.showLoopbackNotice)
            Padding(
              padding: const EdgeInsets.fromLTRB(34, 12, 34, 2),
              child: GlassSurface(
              radius: 999,
              padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 9),
              child: Row(
                children: [
                  const Icon(
                    Icons.lock_outline,
                    size: 16,
                    color: Color(0xFFD4AF37),
                  ),
                  const SizedBox(width: 8),
                  Expanded(
                      child: Text(strings.chatLoopbackNotice,
                          style: const TextStyle(
                              fontSize: 13, color: Color(0xFFFFE9A8)))),
                ],
              ),
              ),
            ),
          // Q07 odometer: real count only — messages actually opened
          // into controller.messages. Gold digits on navy glass;
          // reduced-motion snap + RTL LTR-island live in the widget.
          Padding(
            padding: const EdgeInsets.fromLTRB(16, 10, 16, 2),
            child: Align(
              alignment: AlignmentDirectional.centerStart,
              child: GlassSurface(
                radius: 24,
                padding:
                    const EdgeInsets.symmetric(horizontal: 18, vertical: 10),
                child: MajlisOdometerCounter(
                  value: messages.length,
                  label: strings.chatMessages,
                  style: const TextStyle(fontSize: 22),
                ),
              ),
            ),
          ),
          if (_sendFailed)
            Container(
              width: double.infinity,
              color: const Color(0xFF3F1220),
              padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 8),
              child: Semantics(
                liveRegion: true,
                child: Text(strings.chatSendFailed),
              ),
            ),
          Expanded(
            child: messages.isEmpty
                ? Center(child: Text(strings.chatEmpty))
                : ListView.builder(
                    padding: const EdgeInsets.all(16),
                    itemCount: messages.length,
                    itemBuilder: (context, index) =>
                        _bubble(context, messages[index]),
                  ),
          ),
          if (widget.proMode && widget.controller.failedToOpen > 0)
            Padding(
              padding: const EdgeInsets.symmetric(horizontal: 16),
              child: Align(
                alignment: AlignmentDirectional.centerStart,
                child: Text(
                  '${strings.chatFailedToOpen}: ${widget.controller.failedToOpen}',
                ),
              ),
            ),
          SafeArea(
            child: Padding(
              padding: const EdgeInsets.fromLTRB(16, 8, 16, 16),
              child: Row(
                children: [
                  Expanded(
                    child: GlassSurface(
                      radius: 999,
                      padding:
                          const EdgeInsets.symmetric(horizontal: 20),
                      child: TextField(
                        controller: _compose,
                        decoration: InputDecoration(
                          hintText: strings.chatComposeHint,
                          border: InputBorder.none,
                          hintStyle: const TextStyle(
                              color: MajlisGlassPremium.textMuted),
                        ),
                        textInputAction: TextInputAction.send,
                        onSubmitted: (_) => _send(),
                      ),
                    ),
                  ),
                  const SizedBox(width: 10),
                  DecoratedBox(
                    decoration: BoxDecoration(
                      shape: BoxShape.circle,
                      gradient: const LinearGradient(colors: [
                        MajlisGlassPremium.goldLight,
                        MajlisGlass.gold,
                        MajlisGlassPremium.goldDeep,
                      ]),
                      boxShadow: [
                        BoxShadow(
                          color: MajlisGlass.gold.withValues(alpha: 0.45),
                          blurRadius: 24,
                          offset: const Offset(0, 12),
                        ),
                      ],
                    ),
                    child: IconButton(
                      onPressed: _busy ? null : _send,
                      icon: const Icon(Icons.send,
                          color: MajlisGlassPremium.ink),
                      tooltip: strings.chatSend,
                      padding: const EdgeInsets.all(16),
                    ),
                  ),
                ],
              ),
            ),
          ),
        ],
      )),
    );
  }

  Widget _bubble(BuildContext context, ChatMessage message) {
    final strings = AppLocalizations.of(context);
    final outgoing = message.direction == ChatDirection.outgoing;
    return Align(
      alignment: outgoing
          ? AlignmentDirectional.centerEnd
          : AlignmentDirectional.centerStart,
      child: ConstrainedBox(
        constraints: const BoxConstraints(maxWidth: 420),
        child: GlassSurface(
        margin: const EdgeInsets.only(bottom: 8),
        padding: const EdgeInsets.symmetric(horizontal: 14, vertical: 10),
        radius: 24,
        fill: outgoing ? MajlisGlass.fillGold : MajlisGlass.fillStrong,
        edge: outgoing ? MajlisGlass.edgeGold : MajlisGlass.edge,
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          mainAxisSize: MainAxisSize.min,
          children: [
            Text(
              message.text,
              style: TextStyle(
                color: Colors.white,
              ),
            ),
            if (widget.proMode)
              Padding(
                padding: const EdgeInsets.only(top: 4),
                child: Text(
                  '${strings.chatProEnvelope}: '
                  '#${message.relaySeq ?? '-'} · '
                  '${message.envelopeBytes ?? '-'} B · ${message.id}',
                  style: TextStyle(
                    fontSize: 11,
                    color: outgoing
                        ? const Color(0xFF0A1628)
                        : const Color(0xFF4FC3F7),
                  ),
                ),
              ),
          ],
        ),
        ),
      ),
    );
  }
}
