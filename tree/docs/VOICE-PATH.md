# Voice path: Silero VAD + RNNoise + whisper.cpp

Status 2026-12-27: **app-side contract + mock engine implemented and
tested; native audio NOT integrated and NOT TESTED.** Scout picks from
the 2026-12-27 00:20 EET resource run. Nothing here claims a microphone,
a model, or a device has run.

## What exists now

- `app/lib/features/voice/voice_engine.dart` — frame types (16 kHz mono
  PCM), `VoiceEngine` interface, `VoiceCapabilities`, and
  `VoicePipeline` (suppress → VAD-gate → buffer → endpoint → transcribe;
  pure silence is never buffered or transcribed).
- `app/lib/features/voice/mock_voice_engine.dart` — deterministic mock
  (energy VAD, fixed-gain suppression, scripted transcripts) for tests
  and UI work. `capabilities.isMock == true`; its output must never be
  presented as real recognition.
- `app/test/features/voice/voice_pipeline_test.dart` — pipeline/mock
  tests, **15/15** (part of the 98/98 app suite, 2026-12-27). Language rule: whatever applies to Arabic applies to all 14
  Majlis UI languages (`VoiceLanguages.supported` mirrors
  `app/lib/l10n/arb/`); transcription is requested per language.

## Production design (to integrate, in this order)

Signal chain, all on-device, no audio leaves the device:

```
mic 48 kHz ─► RNNoise (48 kHz, 480-sample frames)
           ─► downsample to 16 kHz
           ─► Silero VAD (16 kHz, 512-sample / 32 ms windows)
           ─► utterance buffer (Dart VoicePipeline, already built)
           ─► whisper.cpp (16 kHz, per-language model) ─► text
```

1. **RNNoise** — xiph/rnnoise, **BSD-3-Clause**. Native rate is 48 kHz
   with 480-sample frames; do not feed it 16 kHz audio. Suppress first,
   then downsample, so VAD/whisper see clean 16 kHz.
2. **Silero VAD** — snakers4/silero-vad, **MIT** (code and weights; the
   repo badge alt-text suggesting CC-BY-NC is wrong — re-read the
   LICENSE file at adoption). ONNX model, 16 kHz, 512-sample windows,
   speech probability per window; threshold + the pipeline's
   endpointing decide utterance boundaries.
3. **whisper.cpp** — ggml-org/whisper.cpp, **MIT**. ggml models;
   pick per-language size by device tier (tiny/base for low-end,
   small+ where storage/RAM allow). Arabic quality must be measured on
   Egyptian speech before any claim, and the same measurement applies
   to every other Majlis language before it is advertised.

## Native integration steps (exact, when the slice is taken)

1. Put native code in the Rust core (Majlis's existing native layer),
   exposed to Dart behind `VoiceEngine`; widget code never touches FFI.
   A Dart implementation class (e.g. `NativeVoiceEngine`) wraps the
   bridge; `VoicePipeline` and UI stay unchanged.
2. Vendor or fetch-at-build the three libraries with pinned versions;
   record each in `docs/THIRD-PARTY-LICENCES.md` as embedded only when
   code actually ships, with the licence file read at that version.
3. Models (Silero ONNX, whisper ggml) are data, not code: ship the VAD
   model in-app (small), download whisper models on user request with
   size shown first (Simple surface), verify checksums, store outside
   backups. Model licences recorded beside the code licences.
4. Microphone capture per platform (Android/iOS/desktop), permission
   requested only when the user first taps voice input, with an honest
   denied state. Web: no native path — capabilities must report
   transcription unavailable rather than faking it.
5. Resampling 48 kHz → 16 kHz in the native layer; Dart only ever sees
   16 kHz `AudioFrame`s (enforced by the frame constructor).
6. Tests to add with the slice: native VAD probability on recorded
   fixtures per language, RNNoise frame-size handling, whisper
   transcription of fixture utterances (Arabic incl. Egyptian dialect
   first, then each advertised language), permission-denied path, and
   a real-device run. Until then: NOT TESTED.

## Licences

| Component | Licence | Role | Status |
| --- | --- | --- | --- |
| Silero VAD (snakers4/silero-vad) | MIT | speech/silence detection | design adopted, not embedded |
| RNNoise (xiph/rnnoise) | BSD-3-Clause | noise suppression | design adopted, not embedded |
| whisper.cpp (ggml-org) | MIT | on-device transcription | design adopted, not embedded |

All three are permissive and compatible with Majlis's decided dual
licence (AGPL-3.0 + commercial, 2026-12-30) and the register's
GPL/AGPL-compatible dependency rule.
Re-verify licence files at the pinned versions during integration;
whisper model weights carry their own terms and must be checked per
model before shipping.
