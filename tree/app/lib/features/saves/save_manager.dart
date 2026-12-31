// O5 — Majlis save manager: versioned saves, immutable snapshots,
// optimistic-concurrency conflicts and tamper-evident records.
//
// Design rules (each pinned by a test in
// test/features/saves/save_manager_test.dart):
//  * No silent overwrite: every write names the revision (and optionally
//    the content hash) it is based on. A stale writer gets
//    [SaveConflictException] with the current revision/hash, never a
//    quietly clobbered document.
//  * Concurrent writers in one process are serialized, so of two saves
//    based on the same revision exactly one wins.
//  * Every record (document and snapshot) carries an HMAC-SHA256 over
//    its canonical encoding, bound to its id. Any flipped byte —
//    payload, revision, timestamp, id transplant, version downgrade —
//    is rejected with [SaveTamperedException] and the payload is never
//    returned.
//  * Snapshots are immutable. Restoring one creates a NEW revision;
//    history counters never rewind, so a restore cannot resurrect a
//    revision number another writer already based work on.
//  * The master key is supplied by the caller (device key store) and
//    can be recovered on a new device through recovery_key.dart.
//
// Storage is behind [SaveStore] so the backend (file, database, sync)
// can be swapped; this layer owns integrity and conflict semantics.
// Production wiring (which backend, where the master key lives) is an
// integration decision — see README.md in this lane. Nothing here
// writes secrets to logs or plain preferences.
//
// HONEST LIMIT: inherits the non-constant-time limit of
// crypto_primitives.dart (see its header).
import 'dart:async';
import 'dart:convert';
import 'dart:math';
import 'dart:typed_data';

import 'package:majlis_app/features/chat/crypto_primitives.dart';

import 'recovery_key.dart';

/// Minimal string key/value backend. Values are opaque to the backend;
/// all structure and integrity live in [SaveManager].
abstract interface class SaveStore {
  Future<String?> read(String key);
  Future<void> write(String key, String value);
  Future<void> delete(String key);
  Future<List<String>> keysWithPrefix(String prefix);
}

/// In-memory backend for tests and previews. NOT durable — production
/// must inject a real backend at integration time.
class InMemorySaveStore implements SaveStore {
  final Map<String, String> _data = {};

  /// Raw view, exposed so tests can simulate tampering/corruption of
  /// the underlying storage exactly as an attacker or bit-rot would.
  Map<String, String> get raw => _data;

  @override
  Future<String?> read(String key) async => _data[key];

  @override
  Future<void> write(String key, String value) async => _data[key] = value;

  @override
  Future<void> delete(String key) async => _data.remove(key);

  @override
  Future<List<String>> keysWithPrefix(String prefix) async =>
      _data.keys.where((k) => k.startsWith(prefix)).toList()..sort();
}

/// A writer based its change on a revision that is no longer current.
/// Carries the current state so the caller can merge and retry instead
/// of guessing.
class SaveConflictException implements Exception {
  const SaveConflictException({
    required this.documentId,
    required this.expectedRevision,
    required this.currentRevision,
    required this.currentHash,
  });

  final String documentId;
  final int expectedRevision;

  /// 0 when the document does not exist.
  final int currentRevision;

  /// Content hash of the current revision, null when it does not exist.
  final String? currentHash;

  @override
  String toString() =>
      'SaveConflictException($documentId: based on r$expectedRevision, '
      'current is r$currentRevision)';
}

/// Stored bytes failed authentication or structural validation. The
/// payload is never handed back in this state.
class SaveTamperedException implements Exception {
  const SaveTamperedException(this.recordId, this.reason);
  final String recordId;
  final String reason;
  @override
  String toString() => 'SaveTamperedException($recordId: $reason)';
}

class SavedDocument {
  const SavedDocument({
    required this.id,
    required this.revision,
    required this.payload,
    required this.contentHash,
    required this.previousHash,
    required this.updatedAt,
  });

  final String id;
  final int revision;

  /// Deep-copied on the way in and out; mutating it affects nothing.
  final Map<String, Object?> payload;
  final String contentHash;
  final String? previousHash;
  final DateTime updatedAt;
}

class SnapshotInfo {
  const SnapshotInfo({
    required this.snapshotId,
    required this.documentId,
    required this.sourceRevision,
    required this.label,
    required this.pinned,
    required this.contentHash,
    required this.createdAt,
  });

  final String snapshotId;
  final String documentId;
  final int sourceRevision;
  final String label;
  final bool pinned;
  final String contentHash;
  final DateTime createdAt;
}

final _idPattern = RegExp(r'^[a-z][a-z0-9._-]{0,127}$');

void _validateId(String id, String what) {
  if (!_idPattern.hasMatch(id)) {
    throw ArgumentError.value(
      id,
      what,
      'must be lowercase [a-z0-9._-], start with a letter, max 128 chars',
    );
  }
}

/// Canonical JSON: sorted keys at every depth, no whitespace, only
/// JSON-safe values. Two equal payloads always encode identically, so
/// hashes and MACs are stable across devices and restarts.
String canonicalJson(Object? value) {
  final out = StringBuffer();
  void write(Object? v) {
    switch (v) {
      case null:
        out.write('null');
      case bool b:
        out.write(b ? 'true' : 'false');
      case int i:
        out.write(i);
      case double d:
        if (d.isNaN || d.isInfinite) {
          throw ArgumentError('non-finite numbers cannot be saved');
        }
        // Keep 1 and 1.0 distinct so a type-changing edit is a change.
        out.write(d == d.truncateToDouble() ? '${d.toInt()}.0' : d.toString());
      case String s:
        out.write(jsonEncode(s));
      case List list:
        out.write('[');
        for (var i = 0; i < list.length; i++) {
          if (i > 0) out.write(',');
          write(list[i]);
        }
        out.write(']');
      case Map map:
        final keys = <String>[];
        for (final k in map.keys) {
          if (k is! String) {
            throw ArgumentError('payload map keys must be strings');
          }
          keys.add(k);
        }
        keys.sort();
        out.write('{');
        for (var i = 0; i < keys.length; i++) {
          if (i > 0) out.write(',');
          out
            ..write(jsonEncode(keys[i]))
            ..write(':');
          write(map[keys[i]]);
        }
        out.write('}');
      default:
        throw ArgumentError(
          'unsupported payload type ${v.runtimeType}; JSON values only',
        );
    }
  }

  write(value);
  return out.toString();
}

Object? _deepCopy(Object? v) => switch (v) {
  Map map => <String, Object?>{
    for (final e in map.entries) e.key as String: _deepCopy(e.value),
  },
  List list => [for (final e in list) _deepCopy(e)],
  _ => v,
};

String _hex(List<int> bytes) =>
    bytes.map((b) => b.toRadixString(16).padLeft(2, '0')).join();

bool _constantTimeEquals(String a, String b) {
  if (a.length != b.length) return false;
  var diff = 0;
  for (var i = 0; i < a.length; i++) {
    diff |= a.codeUnitAt(i) ^ b.codeUnitAt(i);
  }
  return diff == 0;
}

class SaveManager {
  SaveManager({
    required this._store,
    required Uint8List masterKey,
    required this.namespace,
    DateTime Function()? clock,
    Random? random,
  }) : _clock = clock ?? DateTime.now,
       _random = random ?? Random.secure() {
    if (masterKey.length != 32) {
      throw ArgumentError('master key must be 32 bytes');
    }
    _validateId(namespace, 'namespace');
    // Domain-separated subkey: the master key itself never MACs records.
    _macKey = hkdfSha256(
      ikm: masterKey,
      salt: utf8.encode(namespace),
      info: utf8.encode('majlis-saves-mac-v1'),
      length: 32,
    );
    _masterKey = Uint8List.fromList(masterKey);
  }

  static const int recordVersion = 1;

  /// Hard payload ceiling; a save is state, not a file store.
  static const int maxPayloadBytes = 1024 * 1024;

  final String namespace;
  final SaveStore _store;
  final DateTime Function() _clock;
  final Random _random;
  late final Uint8List _macKey;
  late final Uint8List _masterKey;

  // Serializes read-check-write so concurrent saves cannot both pass
  // the revision check against the same current revision.
  Future<void> _queue = Future.value();

  Future<T> _serialized<T>(Future<T> Function() op) {
    final result = _queue.then((_) => op());
    _queue = result.then((_) {}, onError: (_) {});
    return result;
  }

  String _docKey(String id) => 'doc/$id';
  String _snapPrefix(String id) => 'snap/$id/';
  String _snapKey(String id, String snapshotId) => 'snap/$id/$snapshotId';

  String _mac(String canonicalRecordWithoutMac) =>
      _hex(hmacSha256(_macKey, utf8.encode(canonicalRecordWithoutMac)));

  Map<String, Object?> _sealRecord(Map<String, Object?> record) {
    final sealed = Map<String, Object?>.from(record);
    sealed['mac'] = _mac(canonicalJson(record));
    return sealed;
  }

  /// Verifies structure + MAC. Returns the record without its MAC.
  Map<String, Object?> _openRecord(String recordId, String? raw) {
    if (raw == null) {
      throw SaveTamperedException(recordId, 'record missing');
    }
    Object? decoded;
    try {
      decoded = jsonDecode(raw);
    } on FormatException {
      throw SaveTamperedException(recordId, 'record is not valid JSON');
    }
    if (decoded is! Map<String, dynamic>) {
      throw SaveTamperedException(recordId, 'record has wrong shape');
    }
    final mac = decoded['mac'];
    if (mac is! String) {
      throw SaveTamperedException(recordId, 'record has no MAC');
    }
    final unsigned = Map<String, Object?>.from(decoded)..remove('mac');
    // Re-canonicalizing the parsed record means ANY edit — payload,
    // revision, timestamp, an injected extra field, a reordered or
    // re-typed value — changes the MAC input and is caught here.
    if (!_constantTimeEquals(_mac(canonicalJson(unsigned)), mac)) {
      throw SaveTamperedException(recordId, 'MAC verification failed');
    }
    if (unsigned['v'] != recordVersion) {
      throw SaveTamperedException(
        recordId,
        'unsupported record version ${unsigned['v']}',
      );
    }
    if (unsigned['namespace'] != namespace) {
      throw SaveTamperedException(
        recordId,
        'record belongs to another namespace',
      );
    }
    return unsigned;
  }

  SavedDocument _toDocument(Map<String, Object?> r, String expectedId) {
    if (r['kind'] != 'doc' || r['id'] != expectedId) {
      throw SaveTamperedException(expectedId, 'record id/kind mismatch');
    }
    final payload = r['payload'];
    if (payload is! Map) {
      throw SaveTamperedException(expectedId, 'payload missing');
    }
    final canonical = canonicalJson(payload);
    final hash = _hex(sha256(utf8.encode(canonical)));
    if (r['contentHash'] != hash) {
      throw SaveTamperedException(expectedId, 'content hash mismatch');
    }
    return SavedDocument(
      id: expectedId,
      revision: r['revision'] as int,
      payload: _deepCopy(payload) as Map<String, Object?>,
      contentHash: hash,
      previousHash: r['previousHash'] as String?,
      updatedAt: DateTime.parse(r['updatedAt'] as String),
    );
  }

  Future<SavedDocument?> _loadUnlocked(String id) async {
    final raw = await _store.read(_docKey(id));
    if (raw == null) return null;
    return _toDocument(_openRecord(id, raw), id);
  }

  /// Loads and authenticates a document. Null when absent;
  /// [SaveTamperedException] when present but unauthentic — the two are
  /// never conflated, so corruption cannot masquerade as "no save".
  Future<SavedDocument?> load(String id) {
    _validateId(id, 'id');
    return _serialized(() => _loadUnlocked(id));
  }

  /// Creates (expectedRevision 0) or updates a document.
  ///
  /// [expectedRevision] is the revision the caller based its edit on;
  /// [expectedHash], when given, must also match. Any mismatch throws
  /// [SaveConflictException] and writes nothing.
  Future<SavedDocument> save(
    String id,
    Map<String, Object?> payload, {
    required int expectedRevision,
    String? expectedHash,
  }) {
    _validateId(id, 'id');
    if (expectedRevision < 0) {
      throw ArgumentError('expectedRevision must be >= 0');
    }
    final canonical = canonicalJson(payload);
    if (utf8.encode(canonical).length > maxPayloadBytes) {
      throw ArgumentError('payload exceeds $maxPayloadBytes bytes');
    }
    return _serialized(() async {
      final current = await _loadUnlocked(id);
      final currentRevision = current?.revision ?? 0;
      if (currentRevision != expectedRevision ||
          (expectedHash != null && expectedHash != current?.contentHash)) {
        throw SaveConflictException(
          documentId: id,
          expectedRevision: expectedRevision,
          currentRevision: currentRevision,
          currentHash: current?.contentHash,
        );
      }
      final record = <String, Object?>{
        'v': recordVersion,
        'kind': 'doc',
        'namespace': namespace,
        'id': id,
        'revision': currentRevision + 1,
        'previousHash': current?.contentHash,
        'contentHash': _hex(sha256(utf8.encode(canonical))),
        'updatedAt': _clock().toUtc().toIso8601String(),
        'payload': _deepCopy(payload),
      };
      await _store.write(_docKey(id), canonicalJson(_sealRecord(record)));
      return _toDocument(record, id);
    });
  }

  /// Deletes a document, guarded by the same revision check as [save].
  /// Snapshots survive deletion (that is their point); use
  /// [deleteSnapshots] to remove them explicitly.
  Future<void> delete(String id, {required int expectedRevision}) {
    _validateId(id, 'id');
    return _serialized(() async {
      final current = await _loadUnlocked(id);
      final currentRevision = current?.revision ?? 0;
      if (currentRevision != expectedRevision) {
        throw SaveConflictException(
          documentId: id,
          expectedRevision: expectedRevision,
          currentRevision: currentRevision,
          currentHash: current?.contentHash,
        );
      }
      await _store.delete(_docKey(id));
    });
  }

  /// Freezes the current revision as an immutable snapshot.
  Future<SnapshotInfo> snapshot(
    String id, {
    String label = '',
    bool pinned = false,
  }) {
    _validateId(id, 'id');
    if (label.length > 200) throw ArgumentError('label too long');
    return _serialized(() async {
      final current = await _loadUnlocked(id);
      if (current == null) {
        throw SaveConflictException(
          documentId: id,
          expectedRevision: 0,
          currentRevision: 0,
          currentHash: null,
        );
      }
      final suffix = _hex(List.generate(6, (_) => _random.nextInt(256)));
      final snapshotId =
          'r${current.revision}-${current.contentHash.substring(0, 12)}-$suffix';
      final record = <String, Object?>{
        'v': recordVersion,
        'kind': 'snapshot',
        'namespace': namespace,
        'id': id,
        'snapshotId': snapshotId,
        'sourceRevision': current.revision,
        'label': label,
        'pinned': pinned,
        'contentHash': current.contentHash,
        'createdAt': _clock().toUtc().toIso8601String(),
        'payload': _deepCopy(current.payload),
      };
      await _store.write(
        _snapKey(id, snapshotId),
        canonicalJson(_sealRecord(record)),
      );
      return _toSnapshotInfo(record, id);
    });
  }

  SnapshotInfo _toSnapshotInfo(Map<String, Object?> r, String expectedId) {
    if (r['kind'] != 'snapshot' || r['id'] != expectedId) {
      throw SaveTamperedException(expectedId, 'snapshot id/kind mismatch');
    }
    final payload = r['payload'];
    if (payload is! Map ||
        r['contentHash'] != _hex(sha256(utf8.encode(canonicalJson(payload))))) {
      throw SaveTamperedException(expectedId, 'snapshot content hash mismatch');
    }
    return SnapshotInfo(
      snapshotId: r['snapshotId'] as String,
      documentId: expectedId,
      sourceRevision: r['sourceRevision'] as int,
      label: r['label'] as String,
      pinned: r['pinned'] as bool,
      contentHash: r['contentHash'] as String,
      createdAt: DateTime.parse(r['createdAt'] as String),
    );
  }

  Future<List<Map<String, Object?>>> _snapshotRecords(String id) async {
    final keys = await _store.keysWithPrefix(_snapPrefix(id));
    final records = <Map<String, Object?>>[];
    for (final key in keys) {
      final record = _openRecord(id, await _store.read(key));
      _toSnapshotInfo(record, id); // authenticate payload hash too
      records.add(record);
    }
    records.sort((a, b) {
      final byTime = (a['createdAt'] as String).compareTo(
        b['createdAt'] as String,
      );
      return byTime != 0
          ? byTime
          : (a['snapshotId'] as String).compareTo(b['snapshotId'] as String);
    });
    return records;
  }

  /// All snapshots of a document, oldest first. A tampered snapshot
  /// fails the whole listing loudly rather than being silently skipped.
  Future<List<SnapshotInfo>> listSnapshots(String id) {
    _validateId(id, 'id');
    return _serialized(
      () async => [
        for (final r in await _snapshotRecords(id)) _toSnapshotInfo(r, id),
      ],
    );
  }

  /// Restores a snapshot as a NEW revision on top of the current one
  /// (revision 1 when the document was deleted). [expectedRevision]
  /// guards against restoring over someone else's newer work.
  Future<SavedDocument> restore(
    String id,
    String snapshotId, {
    required int expectedRevision,
  }) {
    _validateId(id, 'id');
    return _serialized(() async {
      final raw = await _store.read(_snapKey(id, snapshotId));
      if (raw == null) {
        throw SaveTamperedException(id, 'snapshot $snapshotId not found');
      }
      final record = _openRecord(id, raw);
      final info = _toSnapshotInfo(record, id);
      if (info.snapshotId != snapshotId) {
        throw SaveTamperedException(id, 'snapshot id mismatch');
      }
      final current = await _loadUnlocked(id);
      final currentRevision = current?.revision ?? 0;
      if (currentRevision != expectedRevision) {
        throw SaveConflictException(
          documentId: id,
          expectedRevision: expectedRevision,
          currentRevision: currentRevision,
          currentHash: current?.contentHash,
        );
      }
      final payload = _deepCopy(record['payload']) as Map<String, Object?>;
      final restored = <String, Object?>{
        'v': recordVersion,
        'kind': 'doc',
        'namespace': namespace,
        'id': id,
        'revision': currentRevision + 1,
        'previousHash': current?.contentHash,
        'contentHash': info.contentHash,
        'updatedAt': _clock().toUtc().toIso8601String(),
        'payload': payload,
      };
      await _store.write(_docKey(id), canonicalJson(_sealRecord(restored)));
      return _toDocument(restored, id);
    });
  }

  /// Deletes oldest unpinned snapshots beyond [keepLatest]. Pinned
  /// snapshots are never pruned. Returns how many were deleted.
  Future<int> pruneSnapshots(String id, {required int keepLatest}) {
    _validateId(id, 'id');
    if (keepLatest < 0) throw ArgumentError('keepLatest must be >= 0');
    return _serialized(() async {
      final records = await _snapshotRecords(id);
      final unpinned = records.where((r) => r['pinned'] != true).toList();
      final excess = unpinned.length - keepLatest;
      if (excess <= 0) return 0;
      for (final r in unpinned.take(excess)) {
        await _store.delete(_snapKey(id, r['snapshotId'] as String));
      }
      return excess;
    });
  }

  Future<void> deleteSnapshots(String id) {
    _validateId(id, 'id');
    return _serialized(() async {
      for (final key in await _store.keysWithPrefix(_snapPrefix(id))) {
        await _store.delete(key);
      }
    });
  }

  /// Wraps this manager's master key under a fresh recovery key.
  /// Show [RecoveryKey.format] to the user once; store only the bundle.
  ({RecoveryKey key, RecoveryBundle bundle}) createRecoveryBundle() {
    final key = RecoveryKey.generate(random: _random);
    final bundle = wrapMasterKey(
      masterKey: _masterKey,
      recoveryKey: key,
      namespace: namespace,
      random: _random,
    );
    return (key: key, bundle: bundle);
  }

  /// Rebuilds a manager on a new device from a recovery bundle + the
  /// user's recovery key. Wrong key or tampered bundle throws
  /// [RecoveryFailedException] before any save is touched.
  static SaveManager recover({
    required SaveStore store,
    required RecoveryBundle bundle,
    required RecoveryKey recoveryKey,
    DateTime Function()? clock,
    Random? random,
  }) {
    final masterKey = unwrapMasterKey(bundle: bundle, recoveryKey: recoveryKey);
    return SaveManager(
      store: store,
      masterKey: masterKey,
      namespace: bundle.namespace,
      clock: clock,
      random: random,
    );
  }
}
