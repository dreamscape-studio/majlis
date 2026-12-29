# Decision: device key storage — flutter_secure_storage

Date: 2026-12-26. Status: adopted, code integrated.
Source candidate: resource scout queue 2026-12-26 20:20 (top Majlis pick).

## Problem

Majlis is end-to-end encrypted and account-light: the device identity
key, relay tokens, and agent credentials live on the device. They must
never sit in plain files or preferences, must survive app restarts,
must be usable by background agent work, and must not leak into cloud
backups or logs.

## Choice

`flutter_secure_storage` 11.2.0 (BSD-3-Clause), behind our own
`KeyStore` interface in `app/lib/features/security/secure_key_store.dart`.
The interface is the contract; the plugin is a replaceable backend.

Why this one:

- Android: AES-GCM encryption with the wrapping key in the Android
  KeyStore (RSA-OAEP), API 23+. No biometric prompt by default, so
  background work is not blocked; biometric gating can be turned on
  per store later (`AndroidOptions.biometric()`).
- iOS/macOS: Keychain. We set accessibility to first-unlock so agents
  can use keys after boot without waiting for the user to open the app,
  while keys stay unavailable on a never-unlocked device.
- Windows/Linux/web have platform backends in the same package, so one
  API covers every Majlis platform.
- BSD-3-Clause is compatible with any licence Majlis may still choose.

Rules enforced by our wrapper (unit-tested, 7 tests):

- Every key is namespaced (`majlis.` prefix) and must match
  `[a-z][a-z0-9._-]{0,127}`; anything else throws.
- Empty secret values are rejected.
- `migrateWithBackup: false` on Android: secrets do not ride along in
  device backups. A restored device re-pairs instead of inheriting keys.

## Trial evidence (2026-12-26; counts superseded 2026-12-27 by the
98/98 app suite after routing + voice landed — 76/76 was that day's
full-suite count)

- Staging: resolved with centrifuge/powersync/go_router in one
  `flutter pub get` (88 dependencies), `dart analyze` clean.
- In-tree: `flutter pub get` in `app/`, analyze clean for the new
  feature, new tests 7/7 pass, full app suite 76/76 pass. The 13
  pre-existing info-level lints elsewhere in the app are untouched.
- Licence file read from the resolved package: BSD 3-Clause.

## Open items (not done, named honestly)

- Real-device read/write on Android and iOS: NOT TESTED. The app has
  no `android/` or `ios/` platform folders yet; when they are created,
  exclude the plugin storage from Android Auto Backup
  (`dataExtractionRules` / `fullBackupContent`) and verify on device.
- Key generation/rotation policy belongs to the identity slice; this
  layer only stores what it is given.
