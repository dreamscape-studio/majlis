// Durable outbox (A44 G2, merged 2026-12-30).
// Persist-before-send journal over injected line store; payload is the
// sealed envelope JSON only, never plaintext. No widgets/theme.
// Tested: test/features/chat/replay_outbox_test.dart.
import 'dart:convert';

import 'dead_letter_policy.dart';

export 'dead_letter_policy.dart' show DeadLetterPolicy;

typedef OutboxStore = ({
  List<String> Function() read,
  void Function(String) append
});
typedef OutboxSender = Future<bool> Function(
    String queue, String payload, String idempotencyKey);

class OutboxEntry {
  OutboxEntry(this.queue, this.payload, this.attempts);
  final String queue;
  final String payload;
  int attempts;
}

class DurableOutbox {
  DurableOutbox(this._store, {int maxAttempts = 5, DeadLetterPolicy? policy})
    : policy = policy ?? DeadLetterPolicy(maxAttempts: maxAttempts) {
    _load();
  }
  final OutboxStore _store;

  /// Dead-letter/retry policy seam; explicit [policy] wins over the
  /// legacy [maxAttempts] shorthand.
  final DeadLetterPolicy policy;
  int get maxAttempts => policy.maxAttempts;
  final Map<String, OutboxEntry> pending = {};
  final Map<String, OutboxEntry> dead = {};
  final Set<String> _doneKeys = {};

  void _append(Map<String, Object?> rec) => _store.append(jsonEncode(rec));

  void _load() {
    for (final line in _store.read()) {
      if (line.trim().isEmpty) throw const FormatException('blank line');
      final r = jsonDecode(line) as Map<String, dynamic>;
      final key = r['key'] as String;
      switch (r['kind']) {
        case 'enqueue':
          if (!_doneKeys.contains(key)) {
            pending[key] =
                OutboxEntry(r['queue'] as String, r['payload'] as String, 0);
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
        default:
          throw FormatException('unknown kind ${r['kind']}');
      }
    }
  }

  /// Persist before any network call. Duplicate key = no-op (false).
  bool enqueue(String queue, String payload, String idempotencyKey) {
    if (queue.isEmpty || payload.isEmpty || idempotencyKey.isEmpty) {
      throw ArgumentError('queue, payload, idempotencyKey required');
    }
    if (pending.containsKey(idempotencyKey) ||
        _doneKeys.contains(idempotencyKey) ||
        dead.containsKey(idempotencyKey)) {
      return false;
    }
    _append({
      'kind': 'enqueue',
      'key': idempotencyKey,
      'queue': queue,
      'payload': payload
    });
    pending[idempotencyKey] = OutboxEntry(queue, payload, 0);
    return true;
  }

  /// Move a dead-lettered entry back to pending with a fresh attempt
  /// budget. Journal-persisted before the in-memory move, so a failed
  /// append leaves the entry dead. Unknown, pending, or done keys are
  /// a no-op (false) with no journal write.
  bool requeue(String idempotencyKey) {
    final e = dead[idempotencyKey];
    if (e == null) return false;
    _append({'kind': 'requeue', 'key': idempotencyKey});
    dead.remove(idempotencyKey);
    e.attempts = 0;
    pending[idempotencyKey] = e;
    return true;
  }

  /// One flush pass. Returns (sent, retried, deadLettered).
  Future<(int, int, int)> flush(OutboxSender sender) async {
    var sent = 0, retried = 0, deadCount = 0;
    for (final key in pending.keys.toList()) {
      final e = pending[key]!;
      var ok = false;
      try {
        ok = await sender(e.queue, e.payload, key);
      } catch (_) {
        ok = false;
      }
      if (ok) {
        _append({'kind': 'ack', 'key': key});
        pending.remove(key);
        _doneKeys.add(key);
        sent++;
      } else {
        e.attempts++;
        _append({'kind': 'attempt', 'key': key, 'attempts': e.attempts});
        if (policy.shouldDeadLetter(e.attempts)) {
          _append({'kind': 'dead', 'key': key});
          dead[key] = pending.remove(key)!;
          deadCount++;
        } else {
          retried++;
        }
      }
    }
    return (sent, retried, deadCount);
  }

  static int backoffMs(int attempt, {int base = 1000, int cap = 60000}) =>
      DeadLetterPolicy(
        backoffBaseMs: base,
        backoffCapMs: cap,
      ).backoffMs(attempt);
}
