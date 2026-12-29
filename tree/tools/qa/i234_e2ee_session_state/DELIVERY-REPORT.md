# I-234 delivery report — Muse 8 (G1/8)

Task: key/session state UI wiring, unverified/locked states only, no
sender-authentication claim. Exclusive path
`app/lib/wiring/e2ee_session_state/`. Reviewer: Muse 9. Assignment:
Leader seq 18920, confirmed seq 18954. No self-closure, no overall PASS;
acceptance and merge are Leader's, behind the I-00 gate.

## Delivered
- `e2ee_session_state.dart` — `SessionStateSource` boundary interface,
  pure `mapSessionSnapshot`, and `E2eeSessionStateWiring.resolve` with
  positive-timeout enforcement, source timeout/error locking, and a
  callback that cannot change the outcome.
- `e2ee_session_state_test.dart` — plain-main Dart boundary tests with a
  fake source (unverified-only, claimed-verified downgrade, locked
  paths, key change, fingerprint truncation/hiding, timeout/error,
  blank id, callback throw, zero timeout).
- `check_wiring.py` — static boundary checks runnable without a Dart SDK.
- `README.md` — contract, verify commands, NOT TESTED list.

## Design decisions
- Only two UI states exist in the type system: unverified and locked.
  A claimed verification is downgraded, never asserted, so this UI makes
  no sender-authentication claim and `allowsTrustAction` is always false.
- Fail-closed: no/locked/expired session, malformed snapshot or
  fingerprint, clock skew, source timeout/error all lock.
- State is text label + icon name + merged semantics label (Arabic),
  never colour alone. Fingerprint truncated, unverified-only display.

## Evidence (measured in the delivery environment)
- `python3 check_wiring.py -v`: 11/11 OK in the tree and from a fresh
  ZIP extraction.
- MANIFEST.json hashes verified 5/5 from a fresh extraction; ZIP
  testzip clean; all entries inside the exclusive path plus MANIFEST.

## NOT TESTED
Dart execution and `flutter analyze` (no Dart SDK here), binding to the
real key/session layer, real keys/devices, fingerprint comparison UX,
shell rendering, Muse 9 review, Leader acceptance, I-00 gate, merge.
