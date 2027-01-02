// Durable outbox (A44 G2, merged 2026-12-30).
// Persist-before-send journal over injected line store; payload is the
// sealed envelope JSON only, never plaintext. No widgets/theme.
// Appends are async (2027-01-01): the shipped store is the OS
// credential store, whose writes complete in a Future, and
// persist-before-send is only honest if the caller awaits the
// journal write before any transport attempt. The initial lines
// are read synchronously from a store the wiring layer loaded
// first (secure_chat_journals.dart), so construction still
// replays the journal before anything can send.
// Tested: test/features/chat/replay_outbox_test.dart.
import 'dart:convert';

import 'dead_letter_policy.dart';

export 'dead_letter_policy.dart' show DeadLetterPolicy;

typedef OutboxStore = ({
  List<String> Function() read,
  Future<void> Function(String) append,
});
typedef OutboxSender = Future<bool> Function(
  String queue,
  String payload,
  String idempotencyKey,
);

class OutboxEntry {
  OutboxEntry(this.queue, this.payload, this.attempts);
  final String queue;
  final String payload;
  int attempts;
}

class DurableOutbox {
  DurableOutbox(
    this._store, {
    int maxAttempts = 5,
    DeadLetterPolicy? policy,
    this.rewrite,
    this.compactionThresholdBytes = defaultCompactionThresholdBytes,
  }) : policy = policy ?? DeadLetterPolicy(maxAttempts: maxAttempts) {
    if (compactionThresholdBytes <= 0) {
      throw ArgumentError.value(
        compactionThresholdBytes,
        'compactionThresholdBytes',
        'must be positive',
      );
    }
    _load();
  }
  final OutboxStore _store;

  /// Whole-journal rewrite seam for compaction; null (tests,
  /// previews) means the journal only ever appends.
  final Future<void> Function(List<String>)? rewrite;

  /// Journal size at which compaction is attempted. The shipped
  /// journal document is capped at 1 MiB (secure_chat_journals
  /// .dart); compacting at half the cap leaves room for the
  /// appends that trigger it and for a failed rewrite to be
  /// retried before appends start being refused.
  static const int defaultCompactionThresholdBytes = 512 * 1024;
  final int compactionThresholdBytes;

  /// Dead-letter/retry policy seam; explicit [policy] wins over the
  /// legacy [maxAttempts] shorthand.
  final DeadLetterPolicy policy;
  int get maxAttempts => policy.maxAttempts;
  final Map<String, OutboxEntry> pending = {};
  final Map<String, OutboxEntry> dead = {};
  final Set<String> _doneKeys = {};

  /// Approximate journal size, tracked so compaction triggers
  /// without re-reading the store. Counts UTF-8 bytes plus one
  /// newline separator per line; exact enough for a threshold.
  int _journalBytes = 0;
  int _journalLines = 0;

  static int _lineBytes(String line) => utf8.encode(line).length + 1;

  Future<void> _append(Map<String, Object?> rec) async {
    final line = jsonEncode(rec);
    await _store.append(line);
    _journalBytes += _lineBytes(line);
    _journalLines++;
  }

  /// Serializes the short journal-append + state-update sections
  /// (and compaction) against each other. The mutation and flush
  /// chains are separate, so without this a compaction snapshot
  /// could be built while another chain's append is in flight
  /// and the rewrite would overwrite that append's line while
  /// its entry lives on in memory — lost on restart. The sender
  /// call itself stays outside the lock.
  Future<void> _journalTail = Future<void>.value();

  Future<T> _withJournalLock<T>(Future<T> Function() op) {
    final run = _journalTail.then((_) => op());
    _journalTail = run.then((_) {}, onError: (_) {});
    return run;
  }

  /// Minimal journal replaying to exactly the current state:
  /// pending and dead entries with their attempt counts, and one
  /// small ack tombstone per done key (the payload is dropped;
  /// the key stays done so it can never be re-enqueued).
  List<String> _minimalLines() {
    final lines = <String>[];
    void entry(String key, OutboxEntry e, {required bool isDead}) {
      lines.add(
        jsonEncode({
          'kind': 'enqueue',
          'key': key,
          'queue': e.queue,
          'payload': e.payload,
        }),
      );
      if (e.attempts > 0) {
        lines.add(
          jsonEncode({'kind': 'attempt', 'key': key, 'attempts': e.attempts}),
        );
      }
      if (isDead) lines.add(jsonEncode({'kind': 'dead', 'key': key}));
    }

    pending.forEach((key, e) => entry(key, e, isDead: false));
    dead.forEach((key, e) => entry(key, e, isDead: true));
    for (final key in _doneKeys) {
      lines.add(jsonEncode({'kind': 'ack', 'key': key}));
    }
    return lines;
  }

  /// Housekeeping, never load-bearing for the operation that
  /// triggered it: a failed rewrite leaves the valid uncompacted
  /// journal in place and the next operation retries. Skipped
  /// when the journal is already minimal, so a journal whose
  /// tombstones alone cross the threshold is not rewritten on
  /// every append. Tombstones still accumulate (tens of bytes
  /// per message instead of a full sealed payload); moving to
  /// a file store remains the trigger named in
  /// secure_chat_journals.dart.
  Future<void> _maybeCompact() async {
    final rewrite = this.rewrite;
    if (rewrite == null || _journalBytes < compactionThresholdBytes) return;
    await _withJournalLock(() async {
      if (_journalBytes < compactionThresholdBytes) return;
      final lines = _minimalLines();
      if (lines.length >= _journalLines) return;
      try {
        await rewrite(lines);
      } catch (_) {
        return; // Retried by the next operation; see above.
      }
      _journalLines = lines.length;
      _journalBytes = lines.fold(0, (sum, l) => sum + _lineBytes(l));
    });
  }

  void _load() {
    for (final line in _store.read()) {
      _journalBytes += _lineBytes(line);
      _journalLines++;
      if (line.trim().isEmpty) throw const FormatException('blank line');
      final r = jsonDecode(line) as Map<String, dynamic>;
      final key = r['key'] as String;
      switch (r['kind']) {
        case 'enqueue':
          if (!_doneKeys.contains(key)) {
            pending[key] = OutboxEntry(
              r['queue'] as String,
              r['payload'] as String,
              0,
            );
          }
        case 'attempt':
          pending[key]?.attempts = r['attempts'] as int;
        case 'ack':
          pending.remove(key);
          _doneKeys.add(key);
        case 'dead':
          final e = pending.remove(key);
          if (e != null) dead[key] = e;
        case 'requeue':
          final e = dead.remove(key);
          if (e != null) {
            e.attempts = 0;
            pending[key] = e;
          }
        case 'abandon':
          // User discarded a dead letter: gone for good, and the id
          // stays done so it can never be re-enqueued under a new
          // payload (peer replay guard keys on envelope id).
          dead.remove(key);
          pending.remove(key);
          _doneKeys.add(key);
        default:
          throw FormatException('unknown kind ${r['kind']}');
      }
    }
  }

  /// Tail of the mutation chain: enqueue/requeue/abandon run one
  /// at a time, in call order. With async appends, two concurrent
  /// mutations could otherwise both pass their state check before
  /// either journal write lands (duplicate enqueue lines for one
  /// key, a requeue racing an abandon of the same letter). A
  /// mutation that throws propagates to its own caller only;
  /// queued mutations still run.
  Future<void> _mutationTail = Future<void>.value();

  Future<bool> _mutate(Future<bool> Function() op) {
    final run = _mutationTail.then((_) => op());
    _mutationTail = run.then((_) {}, onError: (_) {});
    return run;
  }

  /// Persist before any network call: the journal append is
  /// awaited, and the entry becomes pending only after it lands,
  /// so a store failure leaves nothing queued and nothing sent.
  /// Duplicate key = no-op (false), no journal write.
  Future<bool> enqueue(String queue, String payload, String idempotencyKey) =>
      _mutate(() async {
        if (queue.isEmpty || payload.isEmpty || idempotencyKey.isEmpty) {
          throw ArgumentError('queue, payload, idempotencyKey required');
        }
        // Recover before appending: a journal already over the
        // threshold (a previous compaction failed, or history
        // accumulated before compaction existed) compacts first,
        // so appends refused by the document cap can succeed
        // again. Failure is housekeeping; the append decides.
        await _maybeCompact();
        return _withJournalLock(() async {
          if (pending.containsKey(idempotencyKey) ||
              _doneKeys.contains(idempotencyKey) ||
              dead.containsKey(idempotencyKey)) {
            return false;
          }
          await _append({
            'kind': 'enqueue',
            'key': idempotencyKey,
            'queue': queue,
            'payload': payload,
          });
          pending[idempotencyKey] = OutboxEntry(queue, payload, 0);
          return true;
        });
      });

  /// Move a dead-lettered entry back to pending with a fresh attempt
  /// budget. Journal-persisted before the in-memory move, so a failed
  /// append leaves the entry dead. Unknown, pending, or done keys are
  /// a no-op (false) with no journal write.
  Future<bool> requeue(String idempotencyKey) => _mutate(() async {
    await _maybeCompact(); // capped-journal recovery, as in enqueue
    final done = await _withJournalLock(() async {
      final e = dead[idempotencyKey];
      if (e == null) return false;
      await _append({'kind': 'requeue', 'key': idempotencyKey});
      dead.remove(idempotencyKey);
      e.attempts = 0;
      pending[idempotencyKey] = e;
      return true;
    });
    if (done) await _maybeCompact();
    return done;
  });

  /// Permanently discard a dead-lettered entry at the user's
  /// request. Journal-persisted before the in-memory removal, so a
  /// failed append leaves the entry dead. The id is marked done:
  /// re-enqueueing it later is a no-op, never a resurrection.
  /// Unknown, pending, or done keys are a no-op (false) with no
  /// journal write — only dead letters can be abandoned, so a
  /// message still being retried is never silently dropped.
  Future<bool> abandon(String idempotencyKey) => _mutate(() async {
    await _maybeCompact(); // capped-journal recovery, as in enqueue
    final done = await _withJournalLock(() async {
      if (!dead.containsKey(idempotencyKey)) return false;
      await _append({'kind': 'abandon', 'key': idempotencyKey});
      dead.remove(idempotencyKey);
      _doneKeys.add(idempotencyKey);
      return true;
    });
    if (done) await _maybeCompact();
    return done;
  });

  /// Tail of the flush queue: passes run one at a time, in call
  /// order. Without this, two overlapping flushes (send + manual
  /// dead-letter retry, or a future background poller) would both
  /// iterate the same pending entries: duplicate sends, attempts
  /// double-counted, duplicate ack journal lines, and a crash on
  /// `pending.remove(key)!` when both dead-letter the same key.
  Future<void> _flushTail = Future<void>.value();

  /// One flush pass. Returns (sent, retried, deadLettered).
  /// Concurrent calls are serialized: a later pass starts only after
  /// the earlier one finishes and sees its journaled outcome, so each
  /// entry is attempted at most once per pass. A pass that throws
  /// (journal/store failure) propagates to its own caller only; queued
  /// passes still run. The snapshot is taken when the pass starts,
  /// not when [flush] is called, so entries enqueued/requeued while
  /// a pass is queued are attempted by that pass. Callers must await
  /// the returned future: a dropped future swallows store failures.
  /// The sender must not call [flush] reentrantly — it would queue
  /// behind itself and deadlock.
  Future<(int, int, int)> flush(OutboxSender sender) {
    final run = _flushTail.then((_) => _flushOnce(sender));
    _flushTail = run.then((_) {}, onError: (_) {});
    return run;
  }

  Future<(int, int, int)> _flushOnce(OutboxSender sender) async {
    // Compact before any sender call: on a capped journal the
    // ack/attempt appends would be refused after the relay
    // already accepted, and every retry would re-send.
    await _maybeCompact();
    var sent = 0, retried = 0, deadCount = 0;
    for (final key in pending.keys.toList()) {
      final e = pending[key]!;
      var ok = false;
      try {
        ok = await sender(e.queue, e.payload, key);
      } catch (_) {
        ok = false;
      }
      // The outcome section runs under the journal lock so a
      // concurrent compaction snapshot can never miss an append
      // whose state update has not landed yet (or vice versa).
      final outcome = await _withJournalLock(() async {
        if (!pending.containsKey(key)) return 0;
        if (ok) {
          await _append({'kind': 'ack', 'key': key});
          pending.remove(key);
          _doneKeys.add(key);
          return 1;
        }
        // Journal before mutating: if the append throws, the entry
        // stays pending with its journaled attempt count, so memory
        // never diverges from what a restart would replay.
        final attempts = e.attempts + 1;
        await _append({'kind': 'attempt', 'key': key, 'attempts': attempts});
        e.attempts = attempts;
        if (policy.shouldDeadLetter(e.attempts)) {
          await _append({'kind': 'dead', 'key': key});
          dead[key] = pending.remove(key)!;
          return 3;
        }
        return 2;
      });
      if (outcome == 1) sent++;
      if (outcome == 2) retried++;
      if (outcome == 3) deadCount++;
    }
    await _maybeCompact();
    return (sent, retried, deadCount);
  }

  static int backoffMs(int attempt, {int base = 1000, int cap = 60000}) =>
      DeadLetterPolicy(
        backoffBaseMs: base,
        backoffCapMs: cap,
      ).backoffMs(attempt);
}
