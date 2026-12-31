/// I-379 boundary tests for route_guard.dart.
///
/// Plain asserts, no test framework: run with
/// `dart route_guard_test.dart` on any host with a Dart SDK. Exits by
/// throwing on the first failure and prints the check count on success.
/// NOT_RUN in the delivery lane (no Dart/Flutter SDK there).
import 'route_guard.dart';

int _checks = 0;

void check(bool condition, String label) {
  _checks++;
  if (!condition) {
    throw StateError('FAIL: $label');
  }
}

void expectDecision(
    GuardDecision d, GuardOutcome outcome, String reason, String label) {
  check(d.outcome == outcome && d.reason == reason,
      '$label (got ${d.outcome}/${d.reason})');
}

void expectConfigError(void Function() build, String label) {
  var threw = false;
  try {
    build();
  } on ArgumentError {
    threw = true;
  }
  check(threw, label);
}

void main() {
  final guard = RouteGuard(routes: const [
    RouteSpec('/sign-in', RouteRequirement.publicAccess),
    RouteSpec('/verify', RouteRequirement.signedIn),
    RouteSpec('/locked', RouteRequirement.publicAccess),
    RouteSpec('/about', RouteRequirement.publicAccess),
    RouteSpec('/home', RouteRequirement.signedIn),
    RouteSpec('/settings', RouteRequirement.verified),
    RouteSpec('/admin', RouteRequirement.verified, requiredRole: 'admin'),
  ]);

  const signedOut = SessionSnapshot();
  const unverified = SessionSnapshot(signedIn: true);
  const verified = SessionSnapshot(signedIn: true, verified: true);
  const admin = SessionSnapshot(
      signedIn: true, verified: true, roles: {'admin'});
  const locked = SessionSnapshot(signedIn: true, verified: true, locked: true);
  const inconsistent = SessionSnapshot(verified: true);

  // Public routes.
  expectDecision(guard.decide('/about', signedOut), GuardOutcome.allow,
      'allowed', 'public route signed out');
  expectDecision(guard.decide('/sign-in', signedOut), GuardOutcome.allow,
      'allowed', 'sign-in signed out');
  final already = guard.decide('/sign-in', verified);
  expectDecision(already, GuardOutcome.redirect, 'already_signed_in',
      'sign-in while signed in');
  check(already.redirectTo == '/home', 'already_signed_in goes home');

  // Authentication gate, with a validated returnTo.
  final auth = guard.decide('/home', signedOut);
  expectDecision(auth, GuardOutcome.redirect, 'authentication_required',
      'signedIn route signed out');
  check(auth.redirectTo == '/sign-in' && auth.returnTo == '/home',
      'auth redirect carries returnTo');
  expectDecision(guard.decide('/settings', inconsistent),
      GuardOutcome.redirect, 'authentication_required',
      'verified without signedIn fails closed');
  expectDecision(guard.decide('/home', unverified), GuardOutcome.allow,
      'allowed', 'signedIn route unverified');

  // Verification gate; the verify route itself stays reachable.
  final ver = guard.decide('/settings', unverified);
  expectDecision(ver, GuardOutcome.redirect, 'verification_required',
      'verified route unverified');
  check(ver.redirectTo == '/verify' && ver.returnTo == '/settings',
      'verification redirect carries returnTo');
  expectDecision(guard.decide('/verify', unverified), GuardOutcome.allow,
      'allowed', 'verify route reachable while unverified');
  expectDecision(guard.decide('/settings', verified), GuardOutcome.allow,
      'allowed', 'verified route verified');

  // Role gate denies (never redirects, so no loop).
  expectDecision(guard.decide('/admin', verified), GuardOutcome.deny,
      'insufficient_role', 'admin route without role');
  expectDecision(guard.decide('/admin', admin), GuardOutcome.allow,
      'allowed', 'admin route with role');
  expectDecision(
      guard.decide(
          '/admin',
          const SessionSnapshot(
              signedIn: true, roles: {'admin'})),
      GuardOutcome.redirect,
      'verification_required',
      'role does not bypass verification');

  // Locked session: only the locked route is reachable.
  expectDecision(guard.decide('/locked', locked), GuardOutcome.allow,
      'allowed', 'locked route while locked');
  final lock = guard.decide('/home', locked);
  expectDecision(lock, GuardOutcome.redirect, 'session_locked',
      'home while locked');
  check(lock.redirectTo == '/locked' && lock.returnTo == '/home',
      'locked redirect carries returnTo');
  expectDecision(guard.decide('/about', locked), GuardOutcome.redirect,
      'session_locked', 'public route while locked');
  expectDecision(
      guard.decide('/home', const SessionSnapshot(locked: true)),
      GuardOutcome.redirect,
      'session_locked',
      'locked wins over signed out');

  // Malformed and unknown paths fail closed.
  for (final bad in [
    '',
    'home',
    ' /home',
    '/home ',
    '/ho\\me',
    '/home?next=/admin',
    '/home#frag',
    'https://evil.example/home',
    '//home',
    '/./home',
    '/../home',
    '/%2fhome',
    '/%5Chome',
  ]) {
    expectDecision(guard.decide(bad, admin), GuardOutcome.deny,
        'invalid_path', 'invalid path rejected: "$bad"');
  }
  expectDecision(guard.decide('/nope', admin), GuardOutcome.deny,
      'unknown_route', 'unknown route denied even for admin');
  expectDecision(guard.decide('/home/', verified), GuardOutcome.allow,
      'allowed', 'single trailing slash normalized');
  expectDecision(guard.decide('/HOME', verified), GuardOutcome.deny,
      'unknown_route', 'paths are case-sensitive');

  // Configuration errors throw at construction, never guard silently.
  expectConfigError(
      () => RouteGuard(routes: const []), 'empty table rejected');
  expectConfigError(
      () => RouteGuard(routes: const [
            RouteSpec('/sign-in', RouteRequirement.publicAccess),
            RouteSpec('/sign-in/', RouteRequirement.publicAccess),
            RouteSpec('/verify', RouteRequirement.signedIn),
            RouteSpec('/locked', RouteRequirement.publicAccess),
            RouteSpec('/home', RouteRequirement.signedIn),
          ]),
      'duplicate normalized path rejected');
  expectConfigError(
      () => RouteGuard(routes: const [
            RouteSpec('/sign-in', RouteRequirement.signedIn),
            RouteSpec('/verify', RouteRequirement.signedIn),
            RouteSpec('/locked', RouteRequirement.publicAccess),
            RouteSpec('/home', RouteRequirement.signedIn),
          ]),
      'sign-in route must be public');
  expectConfigError(
      () => RouteGuard(routes: const [
            RouteSpec('/sign-in', RouteRequirement.publicAccess),
            RouteSpec('/verify', RouteRequirement.verified),
            RouteSpec('/locked', RouteRequirement.publicAccess),
            RouteSpec('/home', RouteRequirement.signedIn),
          ]),
      'verify route must not require verification (loop)');
  expectConfigError(
      () => RouteGuard(routes: const [
            RouteSpec('/sign-in', RouteRequirement.publicAccess),
            RouteSpec('/verify', RouteRequirement.signedIn),
            RouteSpec('/locked', RouteRequirement.publicAccess),
            RouteSpec('/home', RouteRequirement.signedIn),
            RouteSpec('/open', RouteRequirement.publicAccess,
                requiredRole: 'admin'),
          ]),
      'public route with role rejected');
  expectConfigError(
      () => RouteGuard(routes: const [
            RouteSpec('/sign-in', RouteRequirement.publicAccess),
            RouteSpec('/verify', RouteRequirement.signedIn),
            RouteSpec('/locked', RouteRequirement.publicAccess),
          ]),
      'missing home route rejected');
  // R1: homePath must differ from every guard path, or already_signed_in
  // self-redirects (sign-in) / lands on the wrong screen (verify/locked).
  for (final clash in ['/sign-in', '/verify', '/locked']) {
    expectConfigError(
        () => RouteGuard(routes: const [
              RouteSpec('/sign-in', RouteRequirement.publicAccess),
              RouteSpec('/verify', RouteRequirement.signedIn),
              RouteSpec('/locked', RouteRequirement.publicAccess),
              RouteSpec('/home', RouteRequirement.signedIn),
            ], homePath: clash),
        'homePath equal to guard path rejected: $clash');
  }

  print('route_guard_test: $_checks checks passed');
}
