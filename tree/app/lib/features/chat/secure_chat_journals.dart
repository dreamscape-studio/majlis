// Durable chat journals over the device KeyStore.
//
// Until this slice the shipped loopback ran both journals — the
// DurableOutbox (sealed envelopes awaiting relay acceptance) and
// the SeenIdJournal (replay guard) — over in-memory line lists,
// so a restart lost pending/dead-lettered envelopes and forgot
// every seen id. This layer persists both in the OS credential
// store (flutter_secure_storage via createKeyStore(), already
// adopted/licenced — zero new dependencies), one dotted key per
// journal, each value the journal lines joined by '\n'.
//
// Why the secrets store: outbox payloads are sealed envelopes,
// but queue names, envelope ids, timing and counts are still
// sensitive metadata; the journals are KV-shaped documents; and
// the store is encrypted at rest with no dart:io, so web keeps
// building. Same reasoning and same revisit trigger as
// SecureActivityStore: move to a file store when a journal
// approaches [SecureLineJournal.maxDocumentBytes], a second
// writer appears, or backup/restore of chat state is required.
//
// Fail-closed rules, each pinned by
// test/features/chat/secure_chat_journals_test.dart:
//  * A stored value that is empty or contains a blank line is
//    corrupt: load throws and nothing is overwritten. The
//    journals' own replay (hash chain, record kinds) then
//    validates every line at construction; a corrupt journal
//    fails startup closed with the localized retry surface in
//    main.dart, never a silent empty journal — an empty outbox
//    would fake-lose pending messages, an empty seen journal
//    would re-show replays.
//  * Append/rewrite are serialized per journal and awaited by
//    the journal cores before any in-memory state moves, so a
//    write failure propagates with the cached lines rolled
//    back: memory never claims a record the store refused.
//  * A document over the byte cap throws and writes nothing —
//    never truncates, because a truncated journal is corrupt.
//    The previous document stays intact.
//  * No fallback of any kind: a backend read/write failure
//    propagates. Nothing substitutes memory journals in the
//    shipped wiring; tests/previews that pass no loader keep
//    the labelled in-memory loopback explicitly.
//  * Cross-process races (two app instances appending at once)
//    are NOT solved by this layer and remain NOT TESTED, same
//    limit as SecureDeviceIdentityStore. Real-device
//    secure-storage behaviour is NOT TESTED (fake-backend
//    tests only), same limit as SecureActivityStore.
import 'dart:convert';

import '../security/secure_key_store.dart';
import 'crypto_primitives.dart';
import 'outbox.dart';
import 'replay_guard.dart';

/// One journal document in the [KeyStore]: loaded lines cached
/// in memory, every append/rewrite persisted as a whole-document
/// rewrite before it is acknowledged to the caller.
class SecureLineJournal {
  SecureLineJournal._(
    this._keyStore,
    this.storageKey,
    this._lines, {
    required this.maxDocumentBytes,
  });

  /// Dotted key for the outbox journal; key-store keys match
  /// `^[a-z][a-z0-9._-]{0,127}$` (see NamespacedKeyStore).
  static const String outboxStorageKey = 'chat.outbox.v1';

  /// Dotted key for the seen-id (replay) journal.
  static const String seenStorageKey = 'chat.seen.v1';

  /// Named document size cap: 1 MiB of UTF-8 journal text per
  /// journal. Whole-document rewrite in an OS credential store
  /// has per-item size/perf limits on some platforms; this holds
  /// thousands of sealed-envelope records (typical envelopes are
  /// well under 1 KiB). Approaching it is the named trigger to
  /// move to a file store (see header).
  static const int defaultMaxDocumentBytes = 1024 * 1024;

  /// Seen-id journal retention cap for the shipped wiring.
  /// Seen lines are fixed-size (hashed id + two hashes + at_ms,
  /// ~245 bytes), so 4,000 retained ids plus the checkpoint
  /// line stay near 980 KiB — compaction runs before the
  /// 1 MiB document cap can refuse an append, and is retried
  /// before later appends if a rewrite ever fails. The
  /// SeenIdJournal default (10,000) would cross the document
  /// cap first and brick recording; never raise this without
  /// redoing that arithmetic.
  static const int seenJournalCap = 4000;

  final KeyStore _keyStore;

  /// The dotted key this journal persists under.
  final String storageKey;

  /// Maximum accepted document size in UTF-8 bytes; injectable
  /// so tests can pin the over-cap behaviour at small sizes.
  final int maxDocumentBytes;

  List<String> _lines;

  /// Tail of the write chain: appends/rewrites run one at a
  /// time, in call order, so whole-document snapshots can never
  /// land out of order and resurrect a rolled-back line. A
  /// failed write propagates to its own caller only; queued
  /// writes still run against the rolled-back cache.
  Future<void> _writeTail = Future<void>.value();

  /// Load the journal at [storageKey]: absent key is an honest
  /// empty journal (first launch); a present-but-corrupt value
  /// throws and is never overwritten by loading.
  static Future<SecureLineJournal> load(
    KeyStore keyStore,
    String storageKey, {
    int maxDocumentBytes = defaultMaxDocumentBytes,
  }) async {
    if (maxDocumentBytes <= 0) {
      throw ArgumentError.value(
        maxDocumentBytes,
        'maxDocumentBytes',
        'must be positive',
      );
    }
    final stored = await keyStore.read(storageKey);
    final lines = <String>[];
    if (stored != null) {
      if (stored.isEmpty) {
        throw FormatException(
          'stored chat journal $storageKey is empty; '
          'refusing to overwrite it',
        );
      }
      for (final line in stored.split('\n')) {
        if (line.trim().isEmpty) {
          throw FormatException(
            'stored chat journal $storageKey contains a blank '
            'line; refusing to overwrite it',
          );
        }
        lines.add(line);
      }
    }
    return SecureLineJournal._(
      keyStore,
      storageKey,
      lines,
      maxDocumentBytes: maxDocumentBytes,
    );
  }

  /// The loaded lines, as the journal cores' synchronous read.
  List<String> read() => List.of(_lines);

  /// Append one line, persisted before this future completes.
  /// A line containing a newline would corrupt the framing and
  /// is rejected before anything is written.
  Future<void> append(String line) {
    if (line.isEmpty || line.contains('\n')) {
      return Future.error(
        ArgumentError.value(line, 'line', 'must be one non-empty line'),
      );
    }
    return _enqueueWrite(() async {
      final next = [..._lines, line];
      await _persist(next);
      _lines = next;
    });
  }

  /// Replace the whole journal (seen-journal compaction),
  /// persisted before this future completes. An empty result
  /// deletes the key: the key store rejects empty values, and
  /// an absent key is the honest empty journal.
  Future<void> rewrite(List<String> lines) {
    for (final line in lines) {
      if (line.isEmpty || line.contains('\n')) {
        return Future.error(
          ArgumentError.value(line, 'lines', 'must be non-empty lines'),
        );
      }
    }
    final next = List.of(lines);
    return _enqueueWrite(() async {
      await _persist(next);
      _lines = next;
    });
  }

  Future<void> _enqueueWrite(Future<void> Function() op) {
    final run = _writeTail.then((_) => op());
    _writeTail = run.then((_) {}, onError: (_) {});
    return run;
  }

  Future<void> _persist(List<String> lines) async {
    if (lines.isEmpty) {
      await _keyStore.delete(storageKey);
      return;
    }
    final document = lines.join('\n');
    final bytes = utf8.encode(document).length;
    if (bytes > maxDocumentBytes) {
      throw StateError(
        'chat journal $storageKey would be $bytes bytes, over '
        'the $maxDocumentBytes-byte secure-store cap; '
        'nothing written',
      );
    }
    await _keyStore.write(storageKey, document);
  }

  /// Adapter for [DurableOutbox].
  OutboxStore get outboxStore => (read: read, append: append);

  /// Adapter for [SeenIdJournal].
  LineStore get lineStore => (read: read, append: append, rewrite: rewrite);
}

String _sha256Hex(String input) =>
    sha256(utf8.encode(input))
        .map((b) => b.toRadixString(16).padLeft(2, '0'))
        .join();

/// The shipped journals: durable outbox + seen-id journal over
/// [keyStore], loaded and replay-validated before returning.
/// Either journal failing to load or replay throws — the caller
/// (main.dart) fails closed; there is no in-memory substitute.
Future<({DurableOutbox outbox, SeenIdJournal seenJournal})>
loadSecureChatJournals(KeyStore keyStore) async {
  final outboxJournal = await SecureLineJournal.load(
    keyStore,
    SecureLineJournal.outboxStorageKey,
  );
  final seenJournalLines = await SecureLineJournal.load(
    keyStore,
    SecureLineJournal.seenStorageKey,
  );
  return (
    outbox: DurableOutbox(
      outboxJournal.outboxStore,
      rewrite: outboxJournal.rewrite,
    ),
    seenJournal: SeenIdJournal(
      seenJournalLines.lineStore,
      _sha256Hex,
      cap: SecureLineJournal.seenJournalCap,
    ),
  );
}
