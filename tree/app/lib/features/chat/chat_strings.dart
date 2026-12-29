// Chat UI text. ar/en bundled like KnowledgeStrings; the same keys are
// in lib/l10n/arb/app_ar.arb and app_en.arb (chat*) and translated in
// the other 12 catalogues so key parity holds. Until the I-03 catalog
// is wired at integration, locales other than ar/en fall back to the
// English strings class here — noted, not hidden.
abstract class ChatStrings {
  String get title;
  String get loopbackNotice;
  String get empty;
  String get composeHint;
  String get send;
  String get refresh;
  String get sendFailed;
  String get failedToOpen;
  String get proEnvelope;
}

class ArabicChatStrings implements ChatStrings {
  const ArabicChatStrings();
  @override
  String get title => 'المحادثة';
  @override
  String get loopbackNotice =>
      'محادثة محلية تجريبية: الرسالة تُختم وتُفتح على هذا الجهاز عبر المرحّل المحلي';
  @override
  String get empty => 'لا رسائل بعد — اكتب أول رسالة';
  @override
  String get composeHint => 'اكتب رسالة…';
  @override
  String get send => 'إرسال';
  @override
  String get refresh => 'تحديث';
  @override
  String get sendFailed => 'تعذر الإرسال';
  @override
  String get failedToOpen => 'رسائل تعذر فتحها';
  @override
  String get proEnvelope => 'المغلّف المختوم';
}

class EnglishChatStrings implements ChatStrings {
  const EnglishChatStrings();
  @override
  String get title => 'Chat';
  @override
  String get loopbackNotice =>
      'Local loopback chat: messages are sealed and opened on this device via the local relay';
  @override
  String get empty => 'No messages yet — write the first one';
  @override
  String get composeHint => 'Write a message…';
  @override
  String get send => 'Send';
  @override
  String get refresh => 'Refresh';
  @override
  String get sendFailed => 'Could not send';
  @override
  String get failedToOpen => 'Messages that could not be opened';
  @override
  String get proEnvelope => 'Sealed envelope';
}

/// ar serves Arabic, everything else falls back to English until the
/// I-03 catalog wiring lands (the ARB catalogues already carry keys).
ChatStrings chatStringsFor(String languageCode) => languageCode == 'ar'
    ? const ArabicChatStrings()
    : const EnglishChatStrings();
