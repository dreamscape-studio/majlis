# Security — device key storage

Adopted 2026-12-26 from the resource scout queue (Lane A integration).
Decision record: `docs/KEY-STORAGE.md`. Licence: flutter_secure_storage
11.2.0, BSD-3-Clause, recorded in `docs/THIRD-PARTY-LICENCES.md`.

## Contents

- `secure_key_store.dart` — `KeyStore` interface (the contract),
  `NamespacedKeyStore` (key validation + `majlis.` prefix + empty-value
  rejection, platform-independent), `PlatformKeyStore` (OS credential
  store via flutter_secure_storage: Android KeyStore-wrapped AES-GCM,
  Apple Keychain first-unlock), `createKeyStore()` factory.
- `app/test/features/security/secure_key_store_test.dart` — 7 tests
  against an in-memory fake backend; no platform channel touched.
  Part of the 98/98 app suite as of 2026-12-27.

## Rules for callers

- Store only secrets (identity keys, tokens, credentials) here; app
  data belongs in the database, never in the key store.
- Keys are lowercase dotted names, e.g. `device.identity`,
  `relay.token`. Invalid keys throw `ArgumentError`.
- Never log values read from the store.
- A restored/new device has no keys by design (backups excluded);
  re-pair instead of expecting secrets to migrate.

## NOT TESTED yet

Real-device read/write (app has no android/ios folders yet). When they
land: exclude plugin storage from Android Auto Backup and verify on
device before claiming E2EE key safety.
