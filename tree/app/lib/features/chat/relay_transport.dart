// App-side relay adapter: the contract the chat UI talks to, mirroring
// tree/relay (types.ts / queue.ts) semantics — enqueue an opaque
// payload to a queue, poll for visible messages, ack what was handled.
// The relay only ever sees the serialized sealed envelope; plaintext
// and private keys never leave the endpoints.
//
// [LoopbackRelayTransport] is the in-memory implementation shipped
// until relay configuration is wired in the UI (user's own free relay
// account per the Majlis scope); HttpRelayTransport
// (http_relay_transport.dart) implements this same contract over
// HTTP. It reproduces the relay's observable behaviour —
// per-queue sequence, idempotency-key dedup, visibility timeout with
// redelivery, ack, payload cap — so swapping in an HTTP transport
// later changes this file's implementation, not the chat code.
//
// NOT TESTED: a real deployed relay over the internet and
// multi-device delivery. This loopback proves the app-side contract
// only; it is not evidence about a deployed relay.
import 'dart:convert';

/// Relay payload cap (tree/relay DEFAULT_CONFIG): the serialized
/// sealed envelope must fit in this many UTF-8 bytes. One shared
/// constant so the transports' refusal and the controller's
/// pre-enqueue guard can never drift apart.
const int relayMaxPayloadBytes = 256 * 1024;

/// One stored relay message (subset of relay StoredMessage the app uses).
class RelayMessage {
  const RelayMessage({
    required this.id,
    required this.queue,
    required this.payload,
    required this.seq,
    required this.enqueuedAtMs,
    required this.deliveries,
  });

  final String id;
  final String queue;

  /// Opaque sealed-envelope JSON. The relay never inspects it.
  final String payload;

  /// Monotonic per-queue transport sequence; not a conversation order.
  final int seq;
  final int enqueuedAtMs;
  final int deliveries;
}

class RelayTransportException implements Exception {
  RelayTransportException(
    this.code,
    this.message, {
    this.status,
    this.retryable = false,
  });
  final String
  code; // INVALID_QUEUE | INVALID_PAYLOAD | PAYLOAD_TOO_LARGE | QUEUE_FULL |
  // UNAUTHORIZED | NETWORK | INVALID_RESPONSE | CONTRACT_VERSION | relay codes
  final String message;

  /// HTTP status when the failure came from a relay response, else null.
  final int? status;

  /// True when retrying the same request may succeed (relay-declared
  /// retryable errors and network failures). Callers must still bound
  /// retries with backoff; this flag alone never loops.
  final bool retryable;
  @override
  String toString() => 'RelayTransportException($code): $message';
}

abstract interface class RelayTransport {
  /// Enqueue [payload]; returns the stored message. Re-enqueueing with
  /// the same [idempotencyKey] returns the existing message instead of
  /// storing a duplicate.
  Future<RelayMessage> enqueue(
    String queue,
    String payload, {
    String? idempotencyKey,
  });

  /// Visible messages for [queue]; polled messages stay invisible until
  /// acked or the visibility timeout passes (then they redeliver).
  Future<List<RelayMessage>> poll(String queue, {int maxBatch = 50});

  /// Acknowledge handled message ids; unknown ids are ignored.
  Future<void> ack(String queue, List<String> ids);
}

class _Stored {
  _Stored(this.message, this.idempotencyKey, this.visibleAtMs);
  RelayMessage message;
  final String? idempotencyKey;
  int visibleAtMs;
}

/// In-memory relay with the same observable semantics as tree/relay's
/// queue (defaults mirror DEFAULT_CONFIG where they matter to the app).
class LoopbackRelayTransport implements RelayTransport {
  LoopbackRelayTransport({
    int Function()? nowMs,
    this.maxPayloadBytes = relayMaxPayloadBytes,
    this.maxMessagesPerQueue = 1000,
    this.visibilityTimeoutMs = 30000,
  }) : _nowMs = nowMs ?? (() => DateTime.now().millisecondsSinceEpoch);

  final int Function() _nowMs;
  final int maxPayloadBytes;
  final int maxMessagesPerQueue;
  final int visibilityTimeoutMs;

  final Map<String, List<_Stored>> _queues = {};
  final Map<String, int> _nextSeq = {};
  int _nextId = 1;

  static final _queueName = RegExp(r'^[A-Za-z0-9._-]{1,128}$');

  void _checkQueue(String queue) {
    if (!_queueName.hasMatch(queue)) {
      throw RelayTransportException('INVALID_QUEUE', 'invalid queue name');
    }
  }

  @override
  Future<RelayMessage> enqueue(
    String queue,
    String payload, {
    String? idempotencyKey,
  }) async {
    _checkQueue(queue);
    if (payload.isEmpty) {
      throw RelayTransportException('INVALID_PAYLOAD', 'payload required');
    }
    if (utf8.encode(payload).length > maxPayloadBytes) {
      throw RelayTransportException(
        'PAYLOAD_TOO_LARGE',
        'payload exceeds $maxPayloadBytes bytes',
      );
    }
    final stored = _queues.putIfAbsent(queue, () => []);
    if (idempotencyKey != null) {
      for (final s in stored) {
        if (s.idempotencyKey == idempotencyKey) return s.message;
      }
    }
    if (stored.length >= maxMessagesPerQueue) {
      throw RelayTransportException('QUEUE_FULL', 'queue is full');
    }
    final seq = (_nextSeq[queue] ?? 0) + 1;
    _nextSeq[queue] = seq;
    final now = _nowMs();
    final message = RelayMessage(
      id: 'loop-${_nextId++}',
      queue: queue,
      payload: payload,
      seq: seq,
      enqueuedAtMs: now,
      deliveries: 0,
    );
    stored.add(_Stored(message, idempotencyKey, now));
    return message;
  }

  @override
  Future<List<RelayMessage>> poll(String queue, {int maxBatch = 50}) async {
    _checkQueue(queue);
    final now = _nowMs();
    final out = <RelayMessage>[];
    for (final s in _queues[queue] ?? const <_Stored>[]) {
      if (out.length >= maxBatch) break;
      if (s.visibleAtMs <= now) {
        s.visibleAtMs = now + visibilityTimeoutMs;
        s.message = RelayMessage(
          id: s.message.id,
          queue: s.message.queue,
          payload: s.message.payload,
          seq: s.message.seq,
          enqueuedAtMs: s.message.enqueuedAtMs,
          deliveries: s.message.deliveries + 1,
        );
        out.add(s.message);
      }
    }
    return out;
  }

  @override
  Future<void> ack(String queue, List<String> ids) async {
    _checkQueue(queue);
    final idSet = ids.toSet();
    _queues[queue]?.removeWhere((s) => idSet.contains(s.message.id));
  }

  /// Diagnostics for Pro mode / tests: stored (ready + in-flight) count.
  int storedCount(String queue) => _queues[queue]?.length ?? 0;
}
