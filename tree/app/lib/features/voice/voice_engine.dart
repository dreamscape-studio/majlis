// Majlis voice boundary: on-device speech in, text out.
//
// The production path (not yet integrated — see docs/VOICE-PATH.md) is
// fully on-device: RNNoise (BSD-3-Clause) cleans the microphone signal,
// Silero VAD (MIT) decides speech vs silence, and whisper.cpp (MIT)
// transcribes. No audio leaves the device through this layer.
//
// This file is only the app-side contract: frame types, the engine
// interface, and the pipeline state machine that gates transcription on
// voice activity. It contains no native code and makes no claim that
// native audio works; [MockVoiceEngine] in mock_voice_engine.dart is the
// only implementation today, for tests and UI development.
//
// Language rule: whatever applies to Arabic applies to every Majlis UI
// language. [VoiceLanguages.supported] mirrors the 14 UI locales in
// app/lib/l10n/arb/ and transcription is requested per language, never
// Arabic-special-cased.
import 'dart:async';
import 'dart:math' as math;
import 'dart:typed_data';

/// Languages voice input must serve: the 14 Majlis UI locales.
abstract final class VoiceLanguages {
  static const List<String> supported = [
    'ar', 'de', 'en', 'es', 'fa', 'fr', 'hi',
    'it', 'ja', 'pt', 'ru', 'tr', 'ur', 'zh',
  ];

  static bool isSupported(String code) => supported.contains(code);
}

/// One chunk of mono PCM audio, samples normalised to [-1.0, 1.0].
///
/// The pipeline contract is 16 kHz (Silero VAD and whisper.cpp both take
/// 16 kHz). RNNoise natively runs at 48 kHz; the native layer must
/// suppress at 48 kHz and downsample before handing frames to Dart —
/// see docs/VOICE-PATH.md.
class AudioFrame {
  AudioFrame(this.samples, {this.sampleRate = pipelineSampleRate}) {
    if (samples.isEmpty) {
      throw ArgumentError.value(samples, 'samples', 'frame must not be empty');
    }
    if (sampleRate != pipelineSampleRate) {
      throw ArgumentError.value(
        sampleRate,
        'sampleRate',
        'voice pipeline frames must be $pipelineSampleRate Hz',
      );
    }
  }

  static const int pipelineSampleRate = 16000;

  final Float32List samples;
  final int sampleRate;

  Duration get duration =>
      Duration(microseconds: samples.length * 1000000 ~/ sampleRate);

  /// Root-mean-square level in [0.0, 1.0]; used for UI meters and by the
  /// mock engine's energy-based VAD.
  double get rms {
    var sum = 0.0;
    for (final s in samples) {
      sum += s * s;
    }
    return math.sqrt(sum / samples.length);
  }
}

/// Voice-activity verdict for one frame.
class VadResult {
  const VadResult({required this.speechProbability, required this.isSpeech});

  /// Model probability in [0.0, 1.0] (mock: derived from frame energy).
  final double speechProbability;
  final bool isSpeech;
}

/// A finished piece of transcribed speech.
class TranscriptSegment {
  const TranscriptSegment({
    required this.text,
    required this.language,
    required this.audioDuration,
    required this.confidence,
  });

  final String text;

  /// ISO code the transcription was requested in (see [VoiceLanguages]).
  final String language;
  final Duration audioDuration;

  /// Engine confidence in [0.0, 1.0]; the mock reports a fixed value and
  /// must never be presented to users as a real measurement.
  final double confidence;
}

/// What a [VoiceEngine] can do, so the UI can degrade honestly instead of
/// offering a microphone button that cannot work on this device.
class VoiceCapabilities {
  const VoiceCapabilities({
    required this.voiceActivityDetection,
    required this.noiseSuppression,
    required this.transcription,
    required this.onDevice,
    required this.languages,
    required this.isMock,
  });

  final bool voiceActivityDetection;
  final bool noiseSuppression;
  final bool transcription;

  /// True when audio never leaves the device.
  final bool onDevice;
  final List<String> languages;

  /// True for [MockVoiceEngine]; UI must label mock transcripts as such
  /// in development builds and never ship them as real recognition.
  final bool isMock;
}

class VoiceException implements Exception {
  const VoiceException(this.message);
  final String message;
  @override
  String toString() => 'VoiceException: $message';
}

/// The engine contract the native layer will implement.
///
/// Implementations must be safe to call frame-by-frame from the UI
/// isolate's async context; heavy native work belongs behind this
/// interface (FFI/Rust core), never in widget code.
abstract interface class VoiceEngine {
  VoiceCapabilities get capabilities;

  /// Loads models / opens the native session. Throws [VoiceException]
  /// when the device cannot run the engine.
  Future<void> initialize();

  /// Cleans one frame (RNNoise in production). Returns a new frame.
  Future<AudioFrame> suppressNoise(AudioFrame frame);

  /// Speech/silence verdict for one frame (Silero VAD in production).
  Future<VadResult> detectSpeech(AudioFrame frame);

  /// Transcribes a complete utterance (whisper.cpp in production).
  /// [language] must be in [VoiceLanguages.supported].
  Future<TranscriptSegment> transcribe(
    List<AudioFrame> utterance, {
    required String language,
  });

  Future<void> dispose();
}

/// Events emitted by [VoicePipeline] for the UI.
sealed class VoiceEvent {
  const VoiceEvent();
}

/// Speech started; show the listening state.
class SpeechStarted extends VoiceEvent {
  const SpeechStarted();
}

/// Speech ended and was transcribed; [segment] is the result.
class SpeechTranscribed extends VoiceEvent {
  const SpeechTranscribed(this.segment);
  final TranscriptSegment segment;
}

/// Speech ended but produced no usable text (too short / empty result).
class SpeechDiscarded extends VoiceEvent {
  const SpeechDiscarded(this.reason);
  final String reason;
}

/// Orchestrates suppress → VAD-gate → buffer → endpoint → transcribe.
///
/// Feed microphone frames with [addFrame]; listen to [events]. An
/// utterance ends after [silenceFramesToEnd] consecutive non-speech
/// frames following speech (endpointing), or immediately on [flush].
/// Pure silence never triggers transcription, so the recogniser is not
/// run — and no audio is kept — while nobody is talking.
class VoicePipeline {
  VoicePipeline(
    this._engine, {
    this.silenceFramesToEnd = 8,
    this.minSpeechFrames = 2,
  });

  final VoiceEngine _engine;

  /// ~8 frames of trailing silence ends an utterance. With 32 ms frames
  /// (512 samples at 16 kHz, Silero's window) that is ~256 ms.
  final int silenceFramesToEnd;

  /// Utterances shorter than this many speech frames are discarded as
  /// clicks/coughs instead of being transcribed.
  final int minSpeechFrames;

  final StreamController<VoiceEvent> _events =
      StreamController<VoiceEvent>.broadcast();
  final List<AudioFrame> _buffer = [];
  var _inSpeech = false;
  var _speechFrames = 0;
  var _silenceRun = 0;
  var _disposed = false;

  Stream<VoiceEvent> get events => _events.stream;
  bool get inSpeech => _inSpeech;

  Future<void> addFrame(AudioFrame frame, {required String language}) async {
    _checkAlive();
    _checkLanguage(language);
    final clean = await _engine.suppressNoise(frame);
    final vad = await _engine.detectSpeech(clean);
    if (vad.isSpeech) {
      if (!_inSpeech) {
        _inSpeech = true;
        _events.add(const SpeechStarted());
      }
      _speechFrames++;
      _silenceRun = 0;
      _buffer.add(clean);
    } else if (_inSpeech) {
      _buffer.add(clean); // keep trailing context for the recogniser
      _silenceRun++;
      if (_silenceRun >= silenceFramesToEnd) {
        await _finish(language);
      }
    }
    // Silence outside speech: dropped, never buffered or transcribed.
  }

  /// Ends any in-progress utterance now (e.g. user releases push-to-talk).
  Future<void> flush({required String language}) async {
    _checkAlive();
    _checkLanguage(language);
    if (_inSpeech) await _finish(language);
  }

  Future<void> _finish(String language) async {
    final utterance = List<AudioFrame>.of(_buffer);
    final speechFrames = _speechFrames;
    _buffer.clear();
    _inSpeech = false;
    _speechFrames = 0;
    _silenceRun = 0;
    if (speechFrames < minSpeechFrames) {
      _events.add(const SpeechDiscarded('utterance too short'));
      return;
    }
    final segment = await _engine.transcribe(utterance, language: language);
    if (segment.text.trim().isEmpty) {
      _events.add(const SpeechDiscarded('empty transcript'));
    } else {
      _events.add(SpeechTranscribed(segment));
    }
  }

  Future<void> dispose() async {
    _disposed = true;
    await _events.close();
    await _engine.dispose();
  }

  void _checkAlive() {
    if (_disposed) throw const VoiceException('pipeline already disposed');
  }

  void _checkLanguage(String language) {
    if (!VoiceLanguages.isSupported(language)) {
      throw ArgumentError.value(
        language,
        'language',
        'must be one of ${VoiceLanguages.supported.join(', ')}',
      );
    }
  }
}
