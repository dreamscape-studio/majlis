/// I-379 — Pure route guard logic for the Majlis app shell.
///
/// No imports, no UI, no I/O, no clock: the caller supplies the raw path
/// and a session snapshot, and gets back exactly one decision — allow,
/// redirect (with a machine-readable reason), or deny. Every ambiguous
/// or malformed input fails closed (deny), never open.
library;

/// What a route demands from the session before it may be shown.
enum RouteRequirement { publicAccess, signedIn, verified }

/// The three possible guard outcomes.
enum GuardOutcome { allow, redirect, deny }

/// One guard decision. [redirectTo] and [returnTo] are only set for
/// [GuardOutcome.redirect]; [returnTo] is the validated internal path the
/// user originally asked for, so the caller can resume after sign-in or
/// verification without trusting an unvalidated external URL.
class GuardDecision {
  final GuardOutcome outcome;
  final String reason;
  final String? redirectTo;
  final String? returnTo;

  const GuardDecision._(this.outcome, this.reason,
      {this.redirectTo, this.returnTo});

  const GuardDecision.allow()
      : this._(GuardOutcome.allow, 'allowed');

  const GuardDecision.deny(String reason)
      : this._(GuardOutcome.deny, reason);

  const GuardDecision.redirect(String to, String reason, {String? returnTo})
      : this._(GuardOutcome.redirect, reason,
            redirectTo: to, returnTo: returnTo);

  bool get isAllowed => outcome == GuardOutcome.allow;
}

/// Immutable snapshot of the session facts the guard may consult.
/// Inconsistent facts fail closed: [verified] without [signedIn] is
/// treated as signed out, and [locked] overrides everything except the
/// locked route itself.
class SessionSnapshot {
  final bool signedIn;
  final bool verified;
  final bool locked;
  final Set<String> roles;

  const SessionSnapshot({
    this.signedIn = false,
    this.verified = false,
    this.locked = false,
    this.roles = const <String>{},
  });

  bool get effectivelyVerified => signedIn && verified;
}

/// One declared route. [requiredRole] is only meaningful on non-public
/// routes; declaring it on a public route is a configuration error.
class RouteSpec {
  final String path;
  final RouteRequirement requirement;
  final String? requiredRole;

  const RouteSpec(this.path, this.requirement, {this.requiredRole});
}

/// The guard. Construction validates the whole table and throws
/// [ArgumentError] on any inconsistency, so a broken configuration can
/// never silently guard traffic at runtime.
class RouteGuard {
  final Map<String, RouteSpec> _routes;
  final String signInPath;
  final String verifyPath;
  final String lockedPath;
  final String homePath;

  RouteGuard({
    required List<RouteSpec> routes,
    this.signInPath = '/sign-in',
    this.verifyPath = '/verify',
    this.lockedPath = '/locked',
    this.homePath = '/home',
  }) : _routes = _index(routes) {
    _requireRoute(signInPath, RouteRequirement.publicAccess, 'signInPath');
    _requireRoute(verifyPath, RouteRequirement.signedIn, 'verifyPath');
    _requireRoute(lockedPath, RouteRequirement.publicAccess, 'lockedPath');
    if (!_routes.containsKey(homePath)) {
      throw ArgumentError('homePath $homePath is not a declared route');
    }
    if (signInPath == verifyPath ||
        signInPath == lockedPath ||
        verifyPath == lockedPath ||
        homePath == signInPath ||
        homePath == verifyPath ||
        homePath == lockedPath) {
      throw ArgumentError('guard paths must be distinct');
    }
  }

  static Map<String, RouteSpec> _index(List<RouteSpec> routes) {
    if (routes.isEmpty) {
      throw ArgumentError('route table must not be empty');
    }
    final index = <String, RouteSpec>{};
    for (final route in routes) {
      final normalized = normalizePath(route.path);
      if (normalized == null) {
        throw ArgumentError('invalid route path: ${route.path}');
      }
      if (index.containsKey(normalized)) {
        throw ArgumentError('duplicate route path: $normalized');
      }
      final role = route.requiredRole;
      if (role != null) {
        if (role.trim().isEmpty) {
          throw ArgumentError('requiredRole must not be empty: $normalized');
        }
        if (route.requirement == RouteRequirement.publicAccess) {
          throw ArgumentError(
              'public route cannot require a role: $normalized');
        }
      }
      index[normalized] = route;
    }
    return Map<String, RouteSpec>.unmodifiable(index);
  }

  void _requireRoute(
      String path, RouteRequirement requirement, String label) {
    final spec = _routes[path];
    if (spec == null) {
      throw ArgumentError('$label $path is not a declared route');
    }
    if (spec.requirement != requirement) {
      throw ArgumentError(
          '$label $path must be $requirement, is ${spec.requirement}');
    }
  }

  /// Normalizes an internal path, or returns null when it is not a safe
  /// internal path. Rejects empty/relative paths, whitespace, backslashes,
  /// query/fragment parts, scheme-like input, empty or dot segments, and
  /// percent-encoded separators. A single trailing slash is stripped
  /// (except for the root path itself).
  static String? normalizePath(String raw) {
    if (raw.isEmpty || !raw.startsWith('/')) return null;
    if (raw.trim() != raw) return null;
    if (raw.contains('\\') ||
        raw.contains('?') ||
        raw.contains('#') ||
        raw.contains('://')) {
      return null;
    }
    final lower = raw.toLowerCase();
    if (lower.contains('%2f') || lower.contains('%5c')) return null;
    var path = raw;
    if (path.length > 1 && path.endsWith('/')) {
      path = path.substring(0, path.length - 1);
    }
    for (final segment in path.split('/').skip(1)) {
      if (segment.isEmpty || segment == '.' || segment == '..') return null;
    }
    return path;
  }

  /// Decides whether [rawPath] may be shown to [session].
  GuardDecision decide(String rawPath, SessionSnapshot session) {
    final path = normalizePath(rawPath);
    if (path == null) {
      return const GuardDecision.deny('invalid_path');
    }
    final spec = _routes[path];
    if (spec == null) {
      return const GuardDecision.deny('unknown_route');
    }
    if (session.locked) {
      if (path == lockedPath) return const GuardDecision.allow();
      return GuardDecision.redirect(lockedPath, 'session_locked',
          returnTo: path);
    }
    if (path == signInPath && session.signedIn) {
      return GuardDecision.redirect(homePath, 'already_signed_in');
    }
    switch (spec.requirement) {
      case RouteRequirement.publicAccess:
        return const GuardDecision.allow();
      case RouteRequirement.signedIn:
      case RouteRequirement.verified:
        if (!session.signedIn) {
          return GuardDecision.redirect(
              signInPath, 'authentication_required',
              returnTo: path);
        }
        if (spec.requirement == RouteRequirement.verified &&
            !session.effectivelyVerified) {
          // The verify route itself is signedIn-only by construction, so
          // this redirect can never loop back onto itself.
          return GuardDecision.redirect(verifyPath, 'verification_required',
              returnTo: path);
        }
        final role = spec.requiredRole;
        if (role != null && !session.roles.contains(role)) {
          return const GuardDecision.deny('insufficient_role');
        }
        return const GuardDecision.allow();
    }
  }
}
