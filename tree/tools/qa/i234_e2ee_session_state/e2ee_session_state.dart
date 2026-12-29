/// I-234 — key/session state UI wiring (Muse 8, G1/8).
///
/// Exclusive path: app/lib/wiring/e2ee_session_state/. Reviewer: Muse 9.
/// Acceptance and merge: Leader only. No self-closure.
///
/// Wiring boundary: the existing E2EE layer is reached only through
/// [SessionStateSource] (implemented by the real key/session code at
/// merge time, by a fake in tests). This wiring maps a session snapshot
/// to exactly two UI states — [SessionUiState.unverified] and
/// [SessionUiState.locked]. It never asserts a verified, secure, or
/// authenticated state and makes no sender-authentication claim: even a
/// snapshot that claims verification is downgraded to unverified here.
/// Fail-closed: missing session, locked session, malformed snapshot or
/// fingerprint, expired session, clock skew, source errors and timeouts
/// all map to locked. State is carried by text label, icon name and a
/// semantics label, never by colour alone.
library;

import 'dart:async';

/// The only two states this UI may show.
enum SessionUiState { unverified, locked }

/// A key/session snapshot as reported by the E2EE layer.
///
/// [claimedVerified] is the E2EE layer's own claim. This wiring records
/// that it was ignored; it never upgrades the UI state because of it.
class SessionSnapshot {
  const SessionSnapshot({
    required this.conversationId,
    required this.hasSession,
    this.isLocked = false,
    this.keyChanged = false,
    this.claimedVerified = false,
    this.fingerprint,
    this.issuedAt,
    this.expiresAt,
  });

  final String conversationId;
  final bool hasSession;
  final bool isLocked;
  final bool keyChanged;
  final bool claimedVerified;

  /// Public-key fingerprint for out-of-band comparison, if any.
  /// Displayed truncated and only in the unverified state.
  final String? fingerprint;
  final DateTime? issuedAt;
  final DateTime? expiresAt;
}

/// The existing E2EE key/session interface this wiring binds to.
abstract interface class SessionStateSource {
  Future<SessionSnapshot> fetch(String conversationId);
}

/// Reason codes (stable, machine-readable; UI maps them to copy).
abstract final class SessionReason {
  static const noSession = 'no_session';
  static const sessionLocked = 'session_locked';
  static const keyChanged = 'key_changed';
  static const sessionUnverified = 'session_unverified';
  static const verificationNotAsserted = 'verification_not_asserted';
  static const invalidSnapshot = 'invalid_snapshot';
  static const fingerprintMalformed = 'fingerprint_malformed';
  static const sessionExpired = 'session_expired';
  static const clockSkew = 'clock_skew';
  static const sourceTimeout = 'source_timeout';
  static const sourceError = 'source_error';
}

/// What the UI shows for a conversation's key/session state.
class SessionUiOutcome {
  const SessionUiOutcome({
    required this.state,
    required this.reasonCode,
    required this.labelAr,
    required this.detailAr,
    required this.iconName,
    required this.requiresUserAction,
    this.fingerprintShort,
    this.claimedVerifiedIgnored = false,
  });

  final SessionUiState state;
  final String reasonCode;

  /// Arabic state label, always shown as text (not colour alone).
  final String labelAr;

  /// Arabic explanation shown under the label.
  final String detailAr;

  /// Icon name for the shell to resolve (lock / gpp_maybe).
  final String iconName;

  final bool requiresUserAction;

  /// Truncated fingerprint, non-null only when unverified and valid.
  final String? fingerprintShort;

  /// True when the snapshot claimed verification and it was downgraded.
  final bool claimedVerifiedIgnored;

  bool get isLocked => state == SessionUiState.locked;

  /// This wiring never authorises a trust action (no verified state).
  bool get allowsTrustAction => false;

  /// Single merged screen-reader label: state plus explanation.
  String get semanticsLabelAr => '$labelAr. $detailAr';
}

const _labelUnverified = 'غير موثّقة';
const _labelLocked = 'مقفلة';
const _noAuthClaimAr = 'هذا لا يعني توثيق هوية المرسل.';

SessionUiOutcome _locked(String reason, String detail,
    {bool requiresUserAction = true, bool claimedIgnored = false}) {
  return SessionUiOutcome(
    state: SessionUiState.locked,
    reasonCode: reason,
    labelAr: _labelLocked,
    detailAr: detail,
    iconName: 'lock',
    requiresUserAction: requiresUserAction,
    claimedVerifiedIgnored: claimedIgnored,
  );
}

SessionUiOutcome _unverified(String reason, String detail,
    {bool requiresUserAction = false,
    String? fingerprintShort,
    bool claimedIgnored = false}) {
  return SessionUiOutcome(
    state: SessionUiState.unverified,
    reasonCode: reason,
    labelAr: _labelUnverified,
    detailAr: '$detail $_noAuthClaimAr',
    iconName: 'gpp_maybe',
    requiresUserAction: requiresUserAction,
    fingerprintShort: fingerprintShort,
    claimedVerifiedIgnored: claimedIgnored,
  );
}

/// Normalises a fingerprint, or returns null when it is malformed.
/// Accepts hex with optional spaces/colons, 32..128 hex characters.
String? _normaliseFingerprint(String raw) {
  final cleaned = raw.replaceAll(RegExp(r'[\s:]'), '').toUpperCase();
  if (cleaned.length < 32 || cleaned.length > 128) return null;
  if (!RegExp(r'^[0-9A-F]+$').hasMatch(cleaned)) return null;
  return cleaned;
}

String _shortFingerprint(String normalised) =>
    '${normalised.substring(0, 8)}…${normalised.substring(normalised.length - 8)}';

/// Pure mapping from a snapshot to the UI outcome. [now] is injected so
/// expiry and clock-skew checks are testable without a real clock.
SessionUiOutcome mapSessionSnapshot(
  SessionSnapshot snapshot, {
  required String expectedConversationId,
  required DateTime now,
}) {
  final claimedIgnored = snapshot.claimedVerified;
  if (expectedConversationId.trim().isEmpty ||
      snapshot.conversationId.trim().isEmpty ||
      snapshot.conversationId != expectedConversationId) {
    return _locked(SessionReason.invalidSnapshot,
        'بيانات الجلسة غير صالحة، فالمحادثة مقفلة.',
        claimedIgnored: claimedIgnored);
  }

  String? fingerprintShort;
  final rawFingerprint = snapshot.fingerprint;
  if (rawFingerprint != null) {
    final normalised = _normaliseFingerprint(rawFingerprint);
    if (normalised == null) {
      return _locked(SessionReason.fingerprintMalformed,
          'بصمة المفتاح غير صالحة، فالمحادثة مقفلة ولا تُعرض البصمة.',
          claimedIgnored: claimedIgnored);
    }
    fingerprintShort = _shortFingerprint(normalised);
  }

  final issuedAt = snapshot.issuedAt;
  if (issuedAt != null &&
      issuedAt.isAfter(now.add(const Duration(minutes: 5)))) {
    return _locked(SessionReason.clockSkew,
        'وقت الجلسة غير متسق مع وقت الجهاز، فالمحادثة مقفلة.',
        claimedIgnored: claimedIgnored);
  }
  final expiresAt = snapshot.expiresAt;
  if (expiresAt != null && !expiresAt.isAfter(now)) {
    return _locked(SessionReason.sessionExpired,
        'انتهت جلسة التشفير، فالمحادثة مقفلة حتى تُنشأ جلسة جديدة.',
        claimedIgnored: claimedIgnored);
  }

  if (!snapshot.hasSession) {
    return _locked(SessionReason.noSession,
        'لا توجد جلسة تشفير لهذه المحادثة بعد.',
        claimedIgnored: claimedIgnored);
  }
  if (snapshot.isLocked) {
    return _locked(SessionReason.sessionLocked,
        'جلسة التشفير مقفلة ولا يمكن استخدامها الآن.',
        claimedIgnored: claimedIgnored);
  }
  if (snapshot.keyChanged) {
    return _unverified(SessionReason.keyChanged,
        'تغيّر مفتاح الطرف الآخر منذ آخر مرة، فتحقق منه قبل المتابعة.',
        requiresUserAction: true,
        fingerprintShort: fingerprintShort,
        claimedIgnored: claimedIgnored);
  }
  if (snapshot.claimedVerified) {
    // Downgrade on purpose: this UI asserts no verification of its own.
    return _unverified(SessionReason.verificationNotAsserted,
        'توجد جلسة تشفير، لكن هذه الواجهة لا تؤكد التوثيق.',
        fingerprintShort: fingerprintShort, claimedIgnored: true);
  }
  return _unverified(SessionReason.sessionUnverified,
      'توجد جلسة تشفير ولم تُوثَّق بعد.',
      fingerprintShort: fingerprintShort);
}

/// Session-state wiring: conversation id in, UI outcome out.
class E2eeSessionStateWiring {
  E2eeSessionStateWiring({
    required SessionStateSource source,
    Duration fetchTimeout = const Duration(seconds: 10),
    DateTime Function()? clock,
    void Function(String conversationId, SessionUiOutcome outcome)? onState,
  })  : _source = source,
        _fetchTimeout = fetchTimeout,
        _clock = clock ?? DateTime.now,
        _onState = onState {
    if (fetchTimeout <= Duration.zero) {
      throw ArgumentError.value(
          fetchTimeout, 'fetchTimeout', 'must be positive');
    }
  }

  final SessionStateSource _source;
  final Duration _fetchTimeout;
  final DateTime Function() _clock;
  final void Function(String, SessionUiOutcome)? _onState;

  Future<SessionUiOutcome> resolve(String conversationId) async {
    final SessionUiOutcome outcome;
    if (conversationId.trim().isEmpty) {
      outcome = _locked(SessionReason.invalidSnapshot,
          'معرّف المحادثة غير صالح، فالمحادثة مقفلة.');
    } else {
      try {
        final snapshot =
            await _source.fetch(conversationId).timeout(_fetchTimeout);
        outcome = mapSessionSnapshot(snapshot,
            expectedConversationId: conversationId, now: _clock());
      } on TimeoutException {
        outcome = _locked(SessionReason.sourceTimeout,
            'تأخرت قراءة حالة الجلسة، فالمحادثة مقفلة مؤقتًا.');
      } catch (_) {
        // Never surface source internals to the UI.
        outcome = _locked(SessionReason.sourceError,
            'تعذّرت قراءة حالة الجلسة، فالمحادثة مقفلة مؤقتًا.');
      }
    }
    try {
      _onState?.call(conversationId, outcome);
    } catch (_) {
      // A UI callback failure must not change the fail-closed outcome.
    }
    return outcome;
  }
}
