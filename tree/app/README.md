# Majlis app (Flutter/Dart)

Status 2026-12-27: integrated slices below; app test suite **98/98**
(Knowledge 68, routing 7, security 7, voice 15, widget 1).
UI is not yet at the concept image; real-device behaviour is
NOT TESTED (see limits).

## Integrated

- Routing: go_router 18.2.1 (BSD-3-Clause) declarative routes with
  Simple/Pro guard — `lib/features/routing/`, 7 tests.
- Device key storage: flutter_secure_storage 11.2.0 (BSD-3-Clause)
  behind the `KeyStore` interface — `lib/features/security/`,
  7 tests; decision in `../docs/KEY-STORAGE.md`.
- Knowledge/files UI with repository adapter, pagination and stale
  cache — `lib/features/knowledge/`, 68 tests. Its strings are still
  the bundled ar/en implementation; the I-03 catalog below is not
  wired into the app yet.
- Voice contract + deterministic mock engine —
  `lib/features/voice/`, 15/15 tests. Native audio
  (RNNoise/Silero VAD/whisper.cpp) is design only, NOT integrated
  and NOT TESTED; see `../docs/VOICE-PATH.md`. Mock transcripts must
  never be presented as real recognition.
- Localization catalogs: 14 complete ARB catalogs (41 keys each) —
  ar en fr es de pt it ru tr fa ur hi zh ja — in `lib/l10n/`;
  gen-l10n/device/human-translation review NOT TESTED.

The E2EE sealed envelope lives outside the app in `../e2ee/`
(8/8 tests, no sender authentication/replay protection yet);
see `../docs/E2EE-ENVELOPE.md`. It is not wired into the app.

## Platforms and limits

Platform folders present today: `linux/` and `web/` only. There are
no `android/`, `ios/`, `windows/`, or `macos/` folders yet, so
real-device key storage, deep links, voice capture, and iOS/macOS
builds are NOT TESTED. All-platforms is the target, not a current
claim.

Licences for every direct dependency are recorded in
`../docs/THIRD-PARTY-LICENCES.md`.
