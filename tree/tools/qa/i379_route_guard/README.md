# I-379 — Route guard (app/lib/app/i379_route_guard/)

Pure Dart route-guard logic for the Majlis app shell: no imports, no UI,
no I/O, no clock. The caller passes a raw path plus a `SessionSnapshot`
and receives exactly one `GuardDecision`:

- **allow** — the route may be shown.
- **redirect** — to sign-in (`authentication_required`), verification
  (`verification_required`), the locked screen (`session_locked`), or
  home when already signed in (`already_signed_in`); carries a validated
  internal `returnTo` where resuming makes sense.
- **deny** — fail closed for malformed paths (`invalid_path`), unknown
  routes (`unknown_route`), and missing roles (`insufficient_role`,
  denied rather than redirected so it cannot loop).

Rules that matter:

- A locked session reaches only the locked route; lock wins over every
  other state, including signed-out.
- `verified` without `signedIn` is inconsistent and treated as signed
  out; a role never bypasses authentication or verification.
- Paths are normalized strictly: internal absolute paths only, no
  backslashes, query/fragment, scheme-like input, empty or dot segments,
  or percent-encoded separators. One trailing slash is stripped; paths
  stay case-sensitive.
- The route table is validated at construction (`ArgumentError` on
  duplicates, a non-public sign-in/locked route, a verify route that
  itself requires verification, a role on a public route, a missing
  home route, or a `homePath` equal to the sign-in/verify/locked path —
  R1, so `already_signed_in` can never self-redirect or land on the
  wrong screen), so a broken configuration never guards traffic silently.

Files: `route_guard.dart` (logic), `route_guard_test.dart` (assert-based
boundary tests, `dart route_guard_test.dart`), `test_route_guard.py`
(structural checks for lanes without a Dart SDK), `MANIFEST.sha256`.

NOT TESTED here: Dart execution (no Dart/Flutter SDK in this lane),
wiring into the real router/widgets, and real session sources.
