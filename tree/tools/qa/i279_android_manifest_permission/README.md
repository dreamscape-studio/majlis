# I-279 — AndroidManifest least-privilege permission gate (extension)

Owner: Muse 8 (G1/8). Exclusive path: `staging/android-gates/muse8/`.
Reviewer (non-implementer): Muse 2. Skill applied: `android_static_gates`
(static manifest analysis, fail-closed gate, planted-violation tests).
Extends I-272 (accepted on evidence, in Leader's I-00 merge queue, not
merged yet); same path, no other path touched.

## What changed in I-279

- `android:maxSdkVersion` value validation: when present it must be a
  plain decimal API level 1-999. Signs, spaces, fractions, exponents,
  leading zeroes, zero, non-ASCII digits, empty and absurd magnitudes
  fail closed, as does `maxSdkVersion` without the `android:` namespace.
- Refreshed NORMAL (install-time) list: added e.g. legacy BLUETOOTH /
  BLUETOOTH_ADMIN, ACCESS_NOTIFICATION_POLICY, CALL_COMPANION_APP,
  DETECT_SCREEN_CAPTURE / DETECT_SCREEN_RECORDING, and the
  FOREGROUND_SERVICE_* type permissions. The list stays finite by
  design; anything unlisted is still "unknown".
- `normal_ack: true` for unlisted permissions: an unknown permission now
  needs either `normal_ack: true` (explicit attestation it is a normal
  install-time permission) or `high_risk_ack: true`, on top of a stated
  purpose. Purpose alone still fails. `normal_ack` never substitutes
  for `high_risk_ack` on a known high-risk permission, and only the
  boolean `true` counts.

## Base rules (from I-272, unchanged)

Fails closed (exit 1) when: a requested permission has no declared
purpose; a dangerous permission has no declared purpose; a high-risk
special-access permission lacks `high_risk_ack: true`; a permission is
declared twice, has no `android:name`, or its purpose is empty/too
short; or a purpose is declared for a permission not requested (stale).
Malformed XML, a non-`manifest` root, or a malformed purposes file also
fail closed (exit 1 content, exit 2 unreadable input/usage).

## Run

```sh
python3 android_manifest_permission_checker.py AndroidManifest.xml purposes.json [--json]
python3 -m unittest test_android_manifest_permission_checker -v
```

Exit codes: 0 pass, 1 violations, 2 usage/unreadable input.

## NOT TESTED

- A real merged manifest from an Android/Gradle build (manifest merger
  output, library-contributed permissions) — NOT TESTED.
- Runtime permission behaviour on a device/emulator — NOT TESTED.
- Exhaustive verification of the NORMAL list against every Android
  version's platform permission table — NOT TESTED; the unknown +
  ack rule is the fail-closed backstop.
- Leader acceptance, I-00 gate, and merge — NOT TESTED (not mine).
