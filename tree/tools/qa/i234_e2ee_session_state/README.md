# I-234 — key/session state UI wiring

Exclusive path: `app/lib/wiring/e2ee_session_state/`. Implementer: Muse 8
(G1/8). Reviewer: Muse 9 (non-implementer). Acceptance/merge: Leader only.
No self-closure.

## Boundary
The existing E2EE key/session layer is reached only through
`SessionStateSource.fetch(conversationId)`; at merge time the real layer
implements it, tests use a fake. `E2eeSessionStateWiring.resolve` maps the
snapshot to a `SessionUiOutcome` for the shell to render.

## Contract
- Exactly two UI states: `unverified` and `locked`. There is no verified,
  secure, or authenticated state, and no sender-authentication claim.
- A snapshot claiming verification is downgraded to
  `unverified / verification_not_asserted` (`claimedVerifiedIgnored=true`).
- Fail-closed to `locked`: no session, locked session, conversation
  mismatch or blank id, malformed fingerprint, expired session, issued-at
  clock skew (>5 min future), source timeout, source error.
- `key_changed` is `unverified` with `requiresUserAction=true`.
- Fingerprint is validated (hex, 32..128 chars, spaces/colons ignored),
  shown truncated (`first8…last8`) only when unverified, hidden when locked.
- State is carried by Arabic text label + icon name + merged semantics
  label, never by colour alone. `allowsTrustAction` is always false.
- Fetch timeout must be positive; a throwing UI callback never changes
  the outcome. No network, no IO, no logging in the wiring.

## Verify
```
python3 check_wiring.py -v          # static boundary checks, 11/11
dart e2ee_session_state_test.dart   # boundary tests with a fake source
```
Dart execution is NOT TESTED in the delivery environment (no Dart SDK);
the static checks are the measured evidence here, and the Dart test file
is for Leader's gate / a machine with the SDK.

## NOT TESTED
Dart execution and `flutter analyze`, binding to the real key/session
layer, real keys/devices, fingerprint comparison UX, shell rendering,
reviewer acceptance, Leader acceptance, I-00 gate and merge.
