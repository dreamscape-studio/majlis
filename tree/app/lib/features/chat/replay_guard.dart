// Durable replay journal (A44 G1, merged 2026-12-30).
// Pure Dart, no widgets/theme. Storage is injected (read/write lines)
// so flutter_secure_storage / file / test fakes all fit; hash function
// injected to reuse crypto_primitives.dart SHA-256 at wiring time.
// Appends/rewrites are async (2027-01-01): the shipped store is
// the OS credential store, and an id counts as seen only after
// its journal write lands — a store failure must not let the
// same envelope be shown twice after a restart, nor silently
// mark an unrecorded id seen. Initial lines are read
// synchronously from a store the wiring layer loaded first
// (secure_chat_journals.dart). Journal lines store the hash of
// the envelope id, never the raw id: ids are sender-chosen and
// unbounded, and a fixed-size line keeps the document cap
// arithmetic honest (see SecureLineJournal).
// Tested: test/features/chat/replay_outbox_test.dart.
import 'dart:convert';

typedef LineStore = ({
  List<String> Function() read,
  Future<void> Function(String) append,
  Future<void> Function(List<String>) rewrite,
});
typedef HashFn = String Function(String input);

class ReplayJournalCorrupt implements Exception {
  ReplayJournalCorrupt(this.message);
  final String message;
  @override
  String toString() => 'ReplayJournalCorrupt: $message';
}

class SeenIdJournal {
  SeenIdJournal(this._store, this._hash, {this.cap = 10000}) {
    _load();
  }
  final LineStore _store;
  final HashFn _hash;
  final int cap;
  final Set<String> _seen = {};
  final List<String> _order = [];
  String _head = '0' * 64;
  int dropped = 0;

  String _recHash(String prev, String id, int atMs) => _hash('$prev|$id|$atMs');

  void _load() {
    var prev = '0' * 64;
    for (final line in _store.read()) {
      if (line.trim().isEmpty) throw ReplayJournalCorrupt('blank line');
      Object? decoded;
      try {
        decoded = jsonDecode(line);
      } on FormatException {
        throw ReplayJournalCorrupt('not json');
      }
      if (decoded is! Map<String, dynamic>) {
        throw ReplayJournalCorrupt('not an object');
      }
      final id = _strField(
        decoded,
        'id',
        required: decoded['checkpoint'] != true,
      );
      final prevF = _strField(decoded, 'prev');
      final hashF = _strField(decoded, 'hash');
      if (prevF != prev) throw ReplayJournalCorrupt('chain break');
      if (decoded['checkpoint'] == true) {
        dropped = _intField(decoded, 'dropped');
      } else {
        final atMs = _intField(decoded, 'at_ms');
        if (hashF != _recHash(prev, id, atMs)) {
          throw ReplayJournalCorrupt('hash mismatch');
        }
        if (_seen.add(id)) _order.add(id);
      }
      prev = hashF;
      _head = prev;
    }
  }

  String _strField(
    Map<String, dynamic> rec,
    String key, {
    bool required = true,
  }) {
    final v = rec[key];
    if (v is String) return v;
    if (!required && v == null) return '';
    throw ReplayJournalCorrupt('missing $key');
  }

  int _intField(Map<String, dynamic> rec, String key) {
    final v = rec[key];
    if (v is int) return v;
    throw ReplayJournalCorrupt('missing $key');
  }

  /// Tail of the record chain: concurrent checks run one at a
  /// time, in call order, so the same id arriving via two paths
  /// at once (send reconcile + poll) is recorded once and the
  /// second caller sees the replay. A failed record propagates
  /// to its own caller only; queued checks still run.
  Future<void> _recordTail = Future<void>.value();

  /// True if fresh (recorded durably first), false if replay.
  /// The append is awaited before the id is marked seen, so a
  /// store failure leaves the id unrecorded and the caller must
  /// not display the envelope as handled.
  Future<bool> checkAndRecord(String envelopeId, int atMs) {
    final run = _recordTail.then((_) => _checkAndRecordOnce(envelopeId, atMs));
    _recordTail = run.then((_) {}, onError: (_) {});
    return run;
  }

  Future<bool> _checkAndRecordOnce(String envelopeId, int atMs) async {
    if (envelopeId.isEmpty) throw ArgumentError('envelope id required');
    if (_order.length > cap) {
      // A previous compaction failed: retry it before appending,
      // so a journal already over the cap can recover even when
      // appends themselves start being refused (document cap).
      try {
        await _compact();
      } catch (_) {
        // Still housekeeping; the append below decides.
      }
    }
    final id = _hash(envelopeId);
    if (_seen.contains(id)) return false;
    final h = _recHash(_head, id, atMs);
    await _store.append(
      jsonEncode({'id': id, 'at_ms': atMs, 'prev': _head, 'hash': h}),
    );
    _head = h;
    _seen.add(id);
    _order.add(id);
    if (_order.length > cap) {
      // Compaction is housekeeping after a durable append: its
      // failure must not fail the record (the caller would drop
      // a message whose id is in fact recorded, and the next
      // delivery would be eaten as a duplicate). The journal
      // stays valid uncompacted; the next record retries.
      try {
        await _compact();
      } catch (_) {
        // Retried on the next record; see above.
      }
    }
    return true;
  }

  Future<void> _compact() async {
    final keep = _order.sublist(_order.length - cap);
    // Compute the new dropped count without mutating: if the
    // rewrite throws, in-memory state must still match the
    // journal on disk, or a retry would double-count.
    final newDropped = dropped + (_order.length - keep.length);
    final anchorHash = _hash('checkpoint|$newDropped|$_head');
    final lines = <String>[
      jsonEncode({
        'checkpoint': true,
        'dropped': newDropped,
        'prev': '0' * 64,
        'hash': anchorHash,
      }),
    ];
    var prev = anchorHash;
    for (final id in keep) {
      final h = _recHash(prev, id, 0);
      lines.add(jsonEncode({'id': id, 'at_ms': 0, 'prev': prev, 'hash': h}));
      prev = h;
    }
    await _store.rewrite(lines);
    dropped = newDropped;
    _order
      ..clear()
      ..addAll(keep);
    _seen
      ..clear()
      ..addAll(keep);
    _head = prev;
  }
}
