# Majlis app (Flutter/Dart)

Status 2026-12-30 (A46, measured): integrated slices below plus chat
(envelope v2 deniable sender authentication, durable replay
journal/outbox); app test suite **142/142**.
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

The E2EE sealed envelope reference lives in `../e2ee/` (12/12 tests)
and its Dart port IS wired into the app chat
(`lib/features/chat/`, envelope v2 sender authentication);
see `../docs/E2EE-ENVELOPE.md`.

## Platforms and limits

Platform folders present today: `linux/` and `web/` only. There are
no `android/`, `ios/`, `windows/`, or `macos/` folders yet, so
real-device key storage, deep links, voice capture, and iOS/macOS
builds are NOT TESTED. All-platforms is the target, not a current
claim.

Licences for every direct dependency are recorded in
`../docs/THIRD-PARTY-LICENCES.md`.
