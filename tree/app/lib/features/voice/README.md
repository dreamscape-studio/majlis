# Voice feature

On-device voice input contract: RNNoise → Silero VAD → whisper.cpp in
production (design in `docs/VOICE-PATH.md`), mock engine today.

- `voice_engine.dart` — `AudioFrame` (16 kHz mono), `VoiceEngine`
  interface, `VoicePipeline` endpointing state machine.
- `mock_voice_engine.dart` — deterministic test/UI mock. Not speech
  recognition; `capabilities.isMock` is true.
- Tests: 15/15 in `app/test/features/voice/voice_pipeline_test.dart`
  (part of the 98/98 app suite, 2026-12-27).
- Native audio is NOT integrated and NOT TESTED. All 14 Majlis
  languages are served equally; Arabic is the proving case.
