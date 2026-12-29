import 'dart:typed_data';

import 'package:flutter_test/flutter_test.dart';
import 'package:majlis_app/features/voice/voice.dart';

/// 512 samples = 32 ms at 16 kHz, Silero VAD's window size.
AudioFrame _frame(double level) =>
    AudioFrame(Float32List.fromList(List.filled(512, level)));

AudioFrame get _speech => _frame(0.5);
AudioFrame get _silence => _frame(0.0);

void main() {
  group('AudioFrame', () {
    test('rejects empty frames and non-16kHz rates', () {
      expect(() => AudioFrame(Float32List(0)), throwsArgumentError);
      expect(
        () => AudioFrame(Float32List(512), sampleRate: 48000),
        throwsArgumentError,
      );
    });

    test('rms and duration are measured from the samples', () {
      expect(_speech.rms, closeTo(0.5, 1e-6));
      expect(_silence.rms, 0.0);
      expect(_speech.duration.inMilliseconds, 32);
    });
  });

  group('MockVoiceEngine', () {
    late MockVoiceEngine engine;

    setUp(() async {
      engine = MockVoiceEngine(scriptedTranscripts: ['مرحبا', 'hello']);
      await engine.initialize();
    });

    tearDown(() => engine.dispose());

    test('capabilities are honest: mock, on-device, all 14 languages', () {
      final caps = engine.capabilities;
      expect(caps.isMock, isTrue);
      expect(caps.onDevice, isTrue);
      expect(caps.languages, VoiceLanguages.supported);
      expect(caps.languages.length, 14);
      expect(caps.languages, contains('ar'));
    });

    test('energy VAD separates speech from silence', () async {
      expect((await engine.detectSpeech(_speech)).isSpeech, isTrue);
      final quiet = await engine.detectSpeech(_silence);
      expect(quiet.isSpeech, isFalse);
      expect(quiet.speechProbability, 0.0);
    });

    test('noise suppression returns a new, quieter frame', () async {
      final clean = await engine.suppressNoise(_speech);
      expect(clean.rms, closeTo(0.4, 1e-6));
      expect(_speech.rms, closeTo(0.5, 1e-6)); // input untouched
    });

    test('transcribe returns scripted text in the requested language',
        () async {
      final ar = await engine.transcribe([_speech], language: 'ar');
      expect(ar.text, 'مرحبا');
      expect(ar.language, 'ar');
      final en = await engine.transcribe([_speech], language: 'en');
      expect(en.text, 'hello');
    });

    test('transcribe rejects unsupported language and empty utterance',
        () async {
      expect(
        () => engine.transcribe([_speech], language: 'xx'),
        throwsArgumentError,
      );
      expect(
        () => engine.transcribe([], language: 'ar'),
        throwsArgumentError,
      );
    });

    test('use before initialize and after dispose throws', () async {
      final fresh = MockVoiceEngine();
      expect(() => fresh.detectSpeech(_speech), throwsA(isA<VoiceException>()));
      await engine.dispose();
      expect(
        () => engine.detectSpeech(_speech),
        throwsA(isA<VoiceException>()),
      );
    });
  });

  group('VoicePipeline', () {
    late MockVoiceEngine engine;
    late VoicePipeline pipeline;
    late List<VoiceEvent> events;

    setUp(() async {
      engine = MockVoiceEngine(scriptedTranscripts: ['أهلا بالعالم']);
      await engine.initialize();
      pipeline = VoicePipeline(engine, silenceFramesToEnd: 3);
      events = [];
      pipeline.events.listen(events.add);
    });

    tearDown(() => pipeline.dispose());

    test('speech then silence endpoints and transcribes once', () async {
      for (var i = 0; i < 5; i++) {
        await pipeline.addFrame(_speech, language: 'ar');
      }
      expect(pipeline.inSpeech, isTrue);
      for (var i = 0; i < 3; i++) {
        await pipeline.addFrame(_silence, language: 'ar');
      }
      await Future<void>.delayed(Duration.zero);
      expect(pipeline.inSpeech, isFalse);
      expect(events.whereType<SpeechStarted>().length, 1);
      final done = events.whereType<SpeechTranscribed>().single;
      expect(done.segment.text, 'أهلا بالعالم');
      expect(done.segment.language, 'ar');
      expect(engine.transcribeCalls, 1);
    });

    test('pure silence is never buffered or transcribed', () async {
      for (var i = 0; i < 20; i++) {
        await pipeline.addFrame(_silence, language: 'en');
      }
      await Future<void>.delayed(Duration.zero);
      expect(events, isEmpty);
      expect(engine.transcribeCalls, 0);
    });

    test('a click shorter than minSpeechFrames is discarded', () async {
      await pipeline.addFrame(_speech, language: 'ar');
      for (var i = 0; i < 3; i++) {
        await pipeline.addFrame(_silence, language: 'ar');
      }
      await Future<void>.delayed(Duration.zero);
      expect(events.whereType<SpeechDiscarded>().single.reason,
          'utterance too short');
      expect(engine.transcribeCalls, 0);
    });

    test('flush ends an utterance immediately (push-to-talk release)',
        () async {
      for (var i = 0; i < 4; i++) {
        await pipeline.addFrame(_speech, language: 'fr');
      }
      await pipeline.flush(language: 'fr');
      await Future<void>.delayed(Duration.zero);
      final done = events.whereType<SpeechTranscribed>().single;
      expect(done.segment.language, 'fr');
    });

    test('unsupported language is rejected before touching the engine',
        () async {
      expect(
        () => pipeline.addFrame(_speech, language: 'xx'),
        throwsArgumentError,
      );
      expect(engine.vadCalls, 0);
    });

    test('every Majlis language is accepted, not only Arabic', () async {
      for (final code in VoiceLanguages.supported) {
        await pipeline.addFrame(_silence, language: code);
      }
      expect(engine.vadCalls, VoiceLanguages.supported.length);
    });

    test('addFrame after dispose throws', () async {
      await pipeline.dispose();
      expect(
        () => pipeline.addFrame(_speech, language: 'ar'),
        throwsA(isA<VoiceException>()),
      );
    });
  });
}
