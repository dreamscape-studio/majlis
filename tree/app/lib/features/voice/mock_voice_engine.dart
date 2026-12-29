// Deterministic mock voice engine for tests and UI development.
//
// This is NOT speech recognition: VAD is a plain energy threshold, noise
// suppression is a fixed gain reduction, and transcription returns
// scripted text. It exists so the pipeline, endpointing, and UI states
// can be built and tested before the native Silero/RNNoise/whisper.cpp
// layer lands (docs/VOICE-PATH.md). Capabilities report isMock: true;
// never present its output to users as real recognition.
import 'dart:typed_data';

import 'voice_engine.dart';

class MockVoiceEngine implements VoiceEngine {
  MockVoiceEngine({
    this.energyThreshold = 0.05,
    List<String>? scriptedTranscripts,
  }) : _scripted = List.of(scriptedTranscripts ?? const []);

  /// RMS level at or above which a frame counts as speech.
  final double energyThreshold;

  final List<String> _scripted;
  var _initialized = false;
  var _disposed = false;

  /// Counters so tests can prove e.g. silence never reaches transcribe.
  var suppressCalls = 0;
  var vadCalls = 0;
  var transcribeCalls = 0;

  @override
  VoiceCapabilities get capabilities => const VoiceCapabilities(
    voiceActivityDetection: true,
    noiseSuppression: true,
    transcription: true,
    onDevice: true,
    languages: VoiceLanguages.supported,
    isMock: true,
  );

  @override
  Future<void> initialize() async {
    if (_disposed) throw const VoiceException('mock engine disposed');
    _initialized = true;
  }

  void _checkReady() {
    if (_disposed) throw const VoiceException('mock engine disposed');
    if (!_initialized) {
      throw const VoiceException('mock engine not initialized');
    }
  }

  @override
  Future<AudioFrame> suppressNoise(AudioFrame frame) async {
    _checkReady();
    suppressCalls++;
    // Fixed 0.8 gain: audibly "processed", deterministic, and honest —
    // real suppression is RNNoise's job in the native layer.
    final out = Float32List(frame.samples.length);
    for (var i = 0; i < out.length; i++) {
      out[i] = (frame.samples[i] * 0.8).clamp(-1.0, 1.0);
    }
    return AudioFrame(out);
  }

  @override
  Future<VadResult> detectSpeech(AudioFrame frame) async {
    _checkReady();
    vadCalls++;
    final rms = frame.rms;
    final probability = (rms / (energyThreshold * 4)).clamp(0.0, 1.0);
    return VadResult(
      speechProbability: probability,
      isSpeech: rms >= energyThreshold,
    );
  }

  @override
  Future<TranscriptSegment> transcribe(
    List<AudioFrame> utterance, {
    required String language,
  }) async {
    _checkReady();
    if (!VoiceLanguages.isSupported(language)) {
      throw ArgumentError.value(language, 'language', 'unsupported language');
    }
    if (utterance.isEmpty) {
      throw ArgumentError.value(utterance, 'utterance', 'must not be empty');
    }
    transcribeCalls++;
    final duration = utterance.fold(
      Duration.zero,
      (sum, f) => sum + f.duration,
    );
    final text = _scripted.isNotEmpty
        ? _scripted.removeAt(0)
        : '[mock transcript ${duration.inMilliseconds}ms]';
    return TranscriptSegment(
      text: text,
      language: language,
      audioDuration: duration,
      confidence: 0.5, // fixed mock value, not a measurement
    );
  }

  @override
  Future<void> dispose() async {
    _disposed = true;
  }
}
