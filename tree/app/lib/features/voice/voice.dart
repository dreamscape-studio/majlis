/// Majlis voice input: on-device VAD + noise suppression + transcription
/// contract. Native integration plan and licences: docs/VOICE-PATH.md.
/// Only a mock engine exists today; native audio is NOT TESTED.
library;

export 'mock_voice_engine.dart';
export 'voice_engine.dart';
