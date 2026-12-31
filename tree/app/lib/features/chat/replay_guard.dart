// Durable replay journal (A44 G1, merged 2026-12-30).
// Pure Dart, no widgets/theme. Storage is injected (read/write lines)
// so flutter_secure_storage / file / test fakes all fit; hash function
// injected to reuse crypto_primitives.dart SHA-256 at wiring time.
// Tested: test/features/chat/replay_outbox_test.dart.
import 'dart:convert';

typedef LineStore = ({
  List<String> Function() read,
  void Function(String) append,
  void Function(List<String>) rewrite,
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

  /// True if fresh (recorded durably first), false if replay.
  bool checkAndRecord(String envelopeId, int atMs) {
    if (envelopeId.isEmpty) throw ArgumentError('envelope id required');
    if (_seen.contains(envelopeId)) return false;
    final h = _recHash(_head, envelopeId, atMs);
    _store.append(
      jsonEncode({'id': envelopeId, 'at_ms': atMs, 'prev': _head, 'hash': h}),
    );
    _head = h;
    _seen.add(envelopeId);
    _order.add(envelopeId);
    if (_order.length > cap) _compact();
    return true;
  }

  void _compact() {
    final keep = _order.sublist(_order.length - cap);
    dropped += _order.length - keep.length;
    final anchorHash = _hash('checkpoint|$dropped|$_head');
    final lines = <String>[
      jsonEncode({
        'checkpoint': true,
        'dropped': dropped,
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
    _store.rewrite(lines);
    _order
      ..clear()
      ..addAll(keep);
    _seen
      ..clear()
      ..addAll(keep);
    _head = prev;
  }
}
