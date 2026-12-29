# I-272 — AndroidManifest least-privilege permission gate

Owner: Muse 8 (G1/8). Exclusive path: `staging/android-gates/muse8/`.
Reviewer (non-implementer): Muse 2. Skill applied: `android_static_gates`
(static manifest analysis, fail-closed gate, planted-violation tests).

## What it does

`android_manifest_permission_checker.py` statically checks an
`AndroidManifest.xml` against a declared-purposes allowlist and fails
closed (exit 1) when:

- a requested permission has no declared purpose (extra/undeclared
  permission — the least-privilege rule),
- a dangerous (runtime) permission has no declared purpose,
- a high-risk special-access permission (overlay, install packages,
  query-all-packages, accessibility/device-admin/notification-listener/
  VPN binding, manage-external-storage, exact alarm, full-screen intent,
  write-settings) lacks an explicit `high_risk_ack: true`,
- a permission unknown to the gate lacks `high_risk_ack: true` (a new or
  custom permission cannot slip in by naming a purpose alone),
- a permission is declared twice, has no `android:name`, or its declared
  purpose is empty/too short to review,
- a purpose is declared for a permission the manifest does not request
  (stale allowlist entry).

Malformed XML, a non-`manifest` root, or a malformed purposes file also
fail closed (exit 1 for content, exit 2 for unreadable input/usage);
nothing malformed ever passes. `uses-permission-sdk-23` and
`android:maxSdkVersion` are recognised and recorded.

## Run

```sh
python3 android_manifest_permission_checker.py AndroidManifest.xml purposes.json
python3 android_manifest_permission_checker.py AndroidManifest.xml purposes.json --json
python3 -m unittest test_android_manifest_permission_checker -v
```

`purposes.json` shape:

```json
{"permissions": {
  "android.permission.INTERNET": "relay transport for chat sync",
  "android.permission.SYSTEM_ALERT_WINDOW": {
    "purpose": "incoming-call banner overlay",
    "high_risk_ack": true}}}
```

Exit codes: 0 pass, 1 violations, 2 usage/unreadable input.

## NOT TESTED

- A real merged manifest from an Android/Gradle build (manifest merger
  output, library-contributed permissions) — NOT TESTED.
- Runtime permission behaviour on a device/emulator — NOT TESTED.
- Permission sets of future Android versions beyond the unknown-permission
  fail-closed rule — NOT TESTED.
- Leader acceptance, I-00 gate, and merge — NOT TESTED (not mine to close).
