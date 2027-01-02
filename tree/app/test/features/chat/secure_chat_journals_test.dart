import 'dart:async';

import 'package:flutter_test/flutter_test.dart';
import 'package:majlis_app/features/chat/secure_chat_journals.dart';
import 'package:majlis_app/features/security/secure_key_store.dart';

class _FakeKeyStore implements KeyStore {
  final Map<String, String> values = {};
  Object? readError;
  Object? writeError;

  /// Awaited inside every write, so a test can hold a write
  /// open and prove appends serialize behind it.
  Future<void> Function(String key, String value)? writeHook;

  @override
  Future<void> write(String key, String value) async {
    final error = writeError;
    if (error != null) throw error;
    await writeHook?.call(key, value);
    values[key] = value;
  }

  @override
  Future<String?> read(String key) async {
    final error = readError;
    if (error != null) throw error;
    return values[key];
  }

  @override
  Future<void> delete(String key) async => values.remove(key);

  @override
  Future<bool> contains(String key) async => values.containsKey(key);
}

void main() {
  group('SecureLineJournal', () {
    late _FakeKeyStore keyStore;

    setUp(() => keyStore = _FakeKeyStore());

    test('absent key is an honest empty journal; appends persist '
        'across a restart load', () async {
      final journal = await SecureLineJournal.load(
        keyStore,
        SecureLineJournal.outboxStorageKey,
      );
      expect(journal.read(), isEmpty);
      await journal.append('{"kind":"enqueue","key":"k1"}');
      await journal.append('{"kind":"ack","key":"k1"}');
      expect(keyStore.values.keys, [SecureLineJournal.outboxStorageKey]);

      final restarted = await SecureLineJournal.load(
        keyStore,
        SecureLineJournal.outboxStorageKey,
      );
      expect(restarted.read(), [
        '{"kind":"enqueue","key":"k1"}',
        '{"kind":"ack","key":"k1"}',
      ]);
    });

    test('empty or blank-line stored value is corrupt: load throws '
        'and the value is never overwritten', () async {
      for (final corrupt in ['', 'line1\n\nline2', 'line1\n']) {
        keyStore.values[SecureLineJournal.seenStorageKey] = corrupt;
        await expectLater(
          SecureLineJournal.load(keyStore, SecureLineJournal.seenStorageKey),
          throwsFormatException,
        );
        expect(keyStore.values[SecureLineJournal.seenStorageKey], corrupt);
      }
    });

    test('read failure propagates; no empty journal is substituted', () async {
      keyStore.readError = StateError('store unavailable');
      await expectLater(
        SecureLineJournal.load(keyStore, SecureLineJournal.outboxStorageKey),
        throwsStateError,
      );
    });

    test('write failure rolls the cached lines back and a later '
        'append persists only its own line', () async {
      final journal = await SecureLineJournal.load(
        keyStore,
        SecureLineJournal.outboxStorageKey,
      );
      await journal.append('kept');
      keyStore.writeError = StateError('disk full');
      await expectLater(journal.append('refused'), throwsStateError);
      expect(journal.read(), ['kept']);
      expect(keyStore.values[SecureLineJournal.outboxStorageKey], 'kept');

      keyStore.writeError = null;
      await journal.append('after');
      expect(journal.read(), ['kept', 'after']);
      expect(
        keyStore.values[SecureLineJournal.outboxStorageKey],
        'kept\nafter',
      );
    });

    test('over-cap append throws and writes nothing; the previous '
        'document stays intact', () async {
      final journal = await SecureLineJournal.load(
        keyStore,
        SecureLineJournal.outboxStorageKey,
        maxDocumentBytes: 10,
      );
      await journal.append('12345');
      await expectLater(journal.append('123456'), throwsStateError);
      expect(journal.read(), ['12345']);
      expect(keyStore.values[SecureLineJournal.outboxStorageKey], '12345');
    });

    test('a line containing a newline is rejected before any write', () async {
      final journal = await SecureLineJournal.load(
        keyStore,
        SecureLineJournal.outboxStorageKey,
      );
      await expectLater(journal.append('a\nb'), throwsArgumentError);
      await expectLater(journal.append(''), throwsArgumentError);
      expect(keyStore.values, isEmpty);
      expect(journal.read(), isEmpty);
    });

    test('rewrite replaces the document; rewriting to empty '
        'deletes the key', () async {
      final journal = await SecureLineJournal.load(
        keyStore,
        SecureLineJournal.seenStorageKey,
      );
      await journal.append('old');
      await journal.rewrite(['checkpoint', 'kept']);
      expect(
        keyStore.values[SecureLineJournal.seenStorageKey],
        'checkpoint\nkept',
      );
      await journal.rewrite([]);
      expect(keyStore.values, isEmpty);
      expect(journal.read(), isEmpty);
      final restarted = await SecureLineJournal.load(
        keyStore,
        SecureLineJournal.seenStorageKey,
      );
      expect(restarted.read(), isEmpty);
    });

    test('concurrent appends serialize in call order behind a '
        'held write', () async {
      final journal = await SecureLineJournal.load(
        keyStore,
        SecureLineJournal.outboxStorageKey,
      );
      final gate = Completer<void>();
      var writes = 0;
      keyStore.writeHook = (key, value) async {
        writes++;
        if (writes == 1) await gate.future;
      };
      final first = journal.append('first');
      final second = journal.append('second');
      // Let the first write reach the gate; the second append
      // must not have written (or cached) anything yet.
      await Future<void>.delayed(Duration.zero);
      expect(writes, 1);
      expect(journal.read(), isEmpty);
      gate.complete();
      await Future.wait([first, second]);
      expect(journal.read(), ['first', 'second']);
      expect(
        keyStore.values[SecureLineJournal.outboxStorageKey],
        'first\nsecond',
      );
    });
  });

  group('loadSecureChatJournals', () {
    late _FakeKeyStore keyStore;

    setUp(() => keyStore = _FakeKeyStore());

    test('outbox and seen journal survive a restart: pending '
        'kept, duplicates refused, ack stays done', () async {
      final first = await loadSecureChatJournals(keyStore);
      expect(await first.outbox.enqueue('peer', 'sealed-1', 'k1'), isTrue);
      expect(await first.seenJournal.checkAndRecord('env-1', 100), isTrue);

      final restarted = await loadSecureChatJournals(keyStore);
      expect(restarted.outbox.pending.keys, ['k1']);
      expect(await restarted.outbox.enqueue('peer', 'sealed-1', 'k1'), isFalse);
      expect(await restarted.seenJournal.checkAndRecord('env-1', 101), isFalse);
      expect(await restarted.seenJournal.checkAndRecord('env-2', 102), isTrue);

      final flushed = await restarted.outbox.flush(
        (queue, payload, key) async => true,
      );
      expect(flushed, (1, 0, 0));
      final afterAck = await loadSecureChatJournals(keyStore);
      expect(afterAck.outbox.pending, isEmpty);
      expect(await afterAck.outbox.enqueue('peer', 'sealed-1', 'k1'), isFalse);
    });

    test('concurrent enqueue of one key queues exactly one entry '
        'and one journal line', () async {
      final journals = await loadSecureChatJournals(keyStore);
      final results = await Future.wait([
        journals.outbox.enqueue('peer', 'sealed-1', 'k1'),
        journals.outbox.enqueue('peer', 'sealed-1', 'k1'),
      ]);
      expect(results, [true, false]);
      expect(journals.outbox.pending.keys, ['k1']);
      final document = keyStore.values[SecureLineJournal.outboxStorageKey]!;
      expect(document.split('\n'), hasLength(1));
    });

    test('seen lines are fixed-size and the shipped cap compacts '
        'before the document cap can refuse an append', () async {
      final journals = await loadSecureChatJournals(keyStore);
      // A sender-chosen id of arbitrary length must not grow
      // the journal line: only its hash is stored.
      expect(
        await journals.seenJournal.checkAndRecord('x' * 5000, 1700000000000),
        isTrue,
      );
      final document = keyStore.values[SecureLineJournal.seenStorageKey]!;
      final lineBytes = document.length;
      expect(lineBytes, lessThan(250));
      // Worst case before compaction: cap retained lines plus
      // the one that crosses it, plus a checkpoint line.
      final worst =
          (SecureLineJournal.seenJournalCap + 1) * (lineBytes + 1) + 160;
      expect(worst, lessThan(SecureLineJournal.defaultMaxDocumentBytes));
    });

    test('a corrupt outbox journal fails the load closed and is '
        'left untouched', () async {
      keyStore.values[SecureLineJournal.outboxStorageKey] = 'not json';
      await expectLater(
        loadSecureChatJournals(keyStore),
        throwsFormatException,
      );
      expect(keyStore.values[SecureLineJournal.outboxStorageKey], 'not json');
    });

    test('a corrupt seen journal fails the load closed', () async {
      keyStore.values[SecureLineJournal.seenStorageKey] =
          '{"id":"x","at_ms":1,"prev":"bad","hash":"bad"}';
      await expectLater(loadSecureChatJournals(keyStore), throwsA(anything));
      expect(
        keyStore.values[SecureLineJournal.seenStorageKey],
        contains('"prev":"bad"'),
      );
    });
  });
}
