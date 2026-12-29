/// I-234 integration tests at the wiring boundary, with a fake source.
/// Plain-main Dart (no package:test dependency): run with
///   dart e2ee_session_state_test.dart
/// Exits non-zero on the first failed check.
library;

import 'dart:async';
import 'dart:io';

import 'e2ee_session_state.dart';

class FakeSource implements SessionStateSource {
  FakeSource(this.result);
  final Future<SessionSnapshot> Function(String) result;
  int calls = 0;

  @override
  Future<SessionSnapshot> fetch(String conversationId) {
    calls++;
    return result(conversationId);
  }
}

final _now = DateTime.utc(2026, 12, 28, 4);

SessionSnapshot snap({
  String conversationId = 'conv-1',
  bool hasSession = true,
  bool isLocked = false,
  bool keyChanged = false,
  bool claimedVerified = false,
  String? fingerprint,
  DateTime? issuedAt,
  DateTime? expiresAt,
}) =>
    SessionSnapshot(
      conversationId: conversationId,
      hasSession: hasSession,
      isLocked: isLocked,
      keyChanged: keyChanged,
      claimedVerified: claimedVerified,
      fingerprint: fingerprint,
      issuedAt: issuedAt,
      expiresAt: expiresAt,
    );

SessionUiOutcome map(SessionSnapshot s) =>
    mapSessionSnapshot(s, expectedConversationId: 'conv-1', now: _now);

int _checks = 0;
void check(bool condition, String name) {
  _checks++;
  if (!condition) {
    stderr.writeln('FAIL: $name');
    exit(1);
  }
  stdout.writeln('ok: $name');
}

Future<void> main() async {
  // Plain session present: unverified only, never a trust action.
  var o = map(snap());
  check(o.state == SessionUiState.unverified &&
      o.reasonCode == SessionReason.sessionUnverified &&
      !o.allowsTrustAction, 'session present is unverified only');
  check(o.labelAr.isNotEmpty && o.semanticsLabelAr.contains(o.labelAr),
      'state carried by text label');

  // Claimed verification is downgraded, never asserted.
  o = map(snap(claimedVerified: true));
  check(o.state == SessionUiState.unverified &&
      o.reasonCode == SessionReason.verificationNotAsserted &&
      o.claimedVerifiedIgnored, 'claimed verified downgraded');

  // Locked paths.
  check(map(snap(hasSession: false)).reasonCode == SessionReason.noSession,
      'no session locks');
  check(map(snap(isLocked: true)).reasonCode == SessionReason.sessionLocked,
      'locked session locks');
  check(map(snap(conversationId: 'other')).reasonCode ==
      SessionReason.invalidSnapshot, 'conversation mismatch locks');
  check(map(snap(expiresAt: _now)).reasonCode ==
      SessionReason.sessionExpired, 'expired session locks');
  check(
      map(snap(issuedAt: _now.add(const Duration(hours: 1)))).reasonCode ==
          SessionReason.clockSkew,
      'future issuedAt locks as clock skew');
  check(map(snap(fingerprint: 'not-hex!')).reasonCode ==
      SessionReason.fingerprintMalformed, 'malformed fingerprint locks');

  // Key change: unverified, needs the user, fingerprint shown truncated.
  o = map(snap(
      keyChanged: true,
      fingerprint: '0123 4567 89ab cdef 0123 4567 89ab cdef'));
  check(o.state == SessionUiState.unverified &&
      o.reasonCode == SessionReason.keyChanged &&
      o.requiresUserAction &&
      o.fingerprintShort == '01234567…89ABCDEF',
      'key changed unverified with short fingerprint');

  // Locked outcomes never display a fingerprint.
  o = map(snap(
      isLocked: true,
      fingerprint: '0123456789abcdef0123456789abcdef'));
  check(o.isLocked && o.fingerprintShort == null,
      'locked hides fingerprint');

  // Wiring: source error and timeout lock; empty id never calls source.
  var wiring = E2eeSessionStateWiring(
    source: FakeSource((_) async => throw StateError('boom')),
    clock: () => _now,
  );
  o = await wiring.resolve('conv-1');
  check(o.reasonCode == SessionReason.sourceError, 'source throw locks');

  wiring = E2eeSessionStateWiring(
    source: FakeSource((_) => Completer<SessionSnapshot>().future),
    fetchTimeout: const Duration(milliseconds: 20),
    clock: () => _now,
  );
  o = await wiring.resolve('conv-1');
  check(o.reasonCode == SessionReason.sourceTimeout, 'source timeout locks');

  final untouched = FakeSource((_) async => snap());
  wiring = E2eeSessionStateWiring(source: untouched, clock: () => _now);
  o = await wiring.resolve('  ');
  check(o.reasonCode == SessionReason.invalidSnapshot && untouched.calls == 0,
      'blank conversation id locks, source untouched');

  // A throwing UI callback must not change the outcome.
  wiring = E2eeSessionStateWiring(
    source: FakeSource((_) async => snap()),
    clock: () => _now,
    onState: (_, __) => throw StateError('ui boom'),
  );
  o = await wiring.resolve('conv-1');
  check(o.state == SessionUiState.unverified, 'callback throw keeps outcome');

  // Non-positive timeout is rejected at construction.
  var rejected = false;
  try {
    E2eeSessionStateWiring(
        source: untouched, fetchTimeout: Duration.zero);
  } on ArgumentError {
    rejected = true;
  }
  check(rejected, 'zero timeout rejected');

  stdout.writeln('PASS: $_checks checks');
}
