import 'dart:convert';

import '../saves/save_manager.dart';
import '../security/secure_key_store.dart';
import 'durable_activity_repository.dart';

/// [SaveStore] adapter over the device [KeyStore] (Q112, Q108
/// packet option A): the durable backend for
/// [DurableActivityRepository] in the shipped app, wired in
/// main.dart over `createKeyStore()` (flutter_secure_storage,
/// already adopted/licenced — zero new dependencies).
///
/// Why the secrets store: approval titles/details are sensitive,
/// the repository persists one single-key JSON document (exactly
/// KV-shaped), and the store is encrypted at rest on every
/// platform with no `dart:io`, so web keeps building. Revisit
/// (file store + SaveManager HMAC layer) when the document
/// approaches [maxDocumentBytes], a journal/multi-writer appears,
/// or backup/restore of approvals is required — the adapter seam
/// keeps that a backend swap, not a repository rewrite.
///
/// Honest limits, each pinned by a test in
/// test/features/activity/secure_activity_store_test.dart:
///  * The storage key must be dotted ([storageKey]): key-store
///    keys match `^[a-z][a-z0-9._-]{0,127}$`, so the repository's
///    `activity/v1` default is rejected loudly by
///    [NamespacedKeyStore] instead of being silently rewritten.
///  * [keysWithPrefix] throws [UnsupportedError]: [KeyStore] has
///    no enumeration equivalent, and faking an empty list would
///    lie to any future caller. [DurableActivityRepository] never
///    calls it (it reads/writes its one document key only).
///  * A write over [maxDocumentBytes] (UTF-8 bytes) throws and
///    writes nothing — never truncates, because a truncated
///    document is corrupt and would fake-empty the inbox. The
///    previous document stays intact, so the decision that
///    triggered the write stays queued, honestly.
///  * Empty values throw instead of being papered over (the key
///    store rejects them too); the activity document JSON is
///    never empty, so an empty write is a caller bug.
///  * No fallback of any kind: a backend read/write failure
///    propagates to the caller. Nothing here substitutes memory,
///    sample data, or the load-only stub on failure.
///  * `migrateWithBackup: false` (Android, see
///    secure_key_store.dart): approvals do not ride device
///    backups; a restored device starts with an honest empty
///    inbox. Real-device secure-storage behaviour is NOT TESTED
///    (no android/ios platform folders in the tree yet).
class SecureActivityStore implements SaveStore {
  SecureActivityStore(
    this._keyStore, {
    this.maxDocumentBytes = defaultMaxDocumentBytes,
  }) {
    if (maxDocumentBytes <= 0) {
      throw ArgumentError.value(
        maxDocumentBytes,
        'maxDocumentBytes',
        'must be positive',
      );
    }
  }

  /// Dotted key for the activity document. The repository default
  /// `activity/v1` contains `/` and is rejected by the key
  /// store's key rules, so the shipped wiring passes this.
  static const String storageKey = 'activity.v1';

  /// Named document size cap: 256 KiB of UTF-8 JSON. Whole-
  /// document rewrite in an OS credential store has per-item
  /// size/perf limits on some platforms; this is far above inbox
  /// scale (thousands of approval events/outcomes) and far below
  /// the SaveManager 1 MiB payload cap. Approaching it is the
  /// named trigger to move to a file store (see header).
  static const int defaultMaxDocumentBytes = 256 * 1024;

  final KeyStore _keyStore;

  /// Maximum accepted document size in UTF-8 bytes; injectable
  /// so tests can pin the over-cap behaviour at small sizes.
  final int maxDocumentBytes;

  // Async-bodied on purpose (same for delete): an invalid key
  // must complete the Future with ArgumentError, not throw
  // synchronously past expectLater/catchError callers. The
  // non-async delegate was the hidden failing half of Q112's
  // slash-key test, masked by pipefail-less CI (2027-01-01).
  @override
  Future<String?> read(String key) async {
    final value = await _keyStore.read(key);
    return value;
  }

  @override
  Future<void> write(String key, String value) async {
    if (value.isEmpty) {
      throw ArgumentError.value(value, 'value', 'must not be empty');
    }
    final bytes = utf8.encode(value).length;
    if (bytes > maxDocumentBytes) {
      throw StateError(
        'activity document is $bytes bytes, over the '
        '$maxDocumentBytes-byte secure-store cap; nothing written',
      );
    }
    await _keyStore.write(key, value);
  }

  @override
  Future<void> delete(String key) async {
    await _keyStore.delete(key);
  }

  @override
  Future<List<String>> keysWithPrefix(String prefix) async {
    throw UnsupportedError(
      'SecureActivityStore cannot enumerate keys: KeyStore has no '
      'keysWithPrefix equivalent, and DurableActivityRepository '
      'never calls it (single document key only)',
    );
  }
}
