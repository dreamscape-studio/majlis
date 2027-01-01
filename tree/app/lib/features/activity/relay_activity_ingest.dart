import 'dart:convert';

import '../chat/relay_transport.dart';
import 'activity_models.dart';
import 'durable_activity_repository.dart';

/// Outcome of one [RelayActivityIngest.ingestOnce] poll.
class RelayIngestResult {
  const RelayIngestResult({
    required this.polled,
    required this.recorded,
    required this.acked,
    required this.corruptIds,
  });

  /// Messages the relay handed over in this poll.
  final int polled;

  /// New events persisted by recordAll (duplicates/resolved skip).
  final int recorded;

  /// Relay ids acked: exactly the parseable messages, and only
  /// after recordAll succeeded. Corrupt ids are never acked, so
  /// they redeliver instead of being silently dropped; a
  /// dead-letter policy for poison messages is a later lane.
  final int acked;

  /// Relay ids whose payload was not a strict ActivityEvent
  /// record. Left unacked on purpose (see [acked]).
  final List<String> corruptIds;
}

/// Relay -> activity ingest seam: poll one queue, parse each
/// payload as a strict [ActivityEvent] record, persist the batch
/// with [DurableActivityRepository.recordAll] (one write, dedupe
/// by screen+id, resolved ids never resurrect), then ack.
///
/// Ordering is the safety rule: ack happens only after the
/// durable write succeeds, so a write failure throws with
/// nothing acked and the batch redelivers after the visibility
/// timeout — at-least-once delivery plus recordAll dedupe is
/// exactly-once in the inbox. Payloads are the ActivityEvent
/// JSON record (toJson shape); sealed-envelope decryption, when
/// wired, happens before this seam, never inside it.
class RelayActivityIngest {
  RelayActivityIngest({
    required this.transport,
    required this.repository,
    required this.queue,
  });

  final RelayTransport transport;
  final DurableActivityRepository repository;
  final String queue;

  Future<RelayIngestResult> ingestOnce({int maxBatch = 50}) async {
    final batch = await transport.poll(queue, maxBatch: maxBatch);
    if (batch.isEmpty) {
      return const RelayIngestResult(
        polled: 0,
        recorded: 0,
        acked: 0,
        corruptIds: [],
      );
    }
    final events = <ActivityEvent>[];
    final ackIds = <String>[];
    final corruptIds = <String>[];
    for (final message in batch) {
      try {
        events.add(ActivityEvent.fromJson(jsonDecode(message.payload)));
        ackIds.add(message.id);
      } on FormatException {
        corruptIds.add(message.id);
      }
    }
    // Persist before ack: if this throws, nothing is acked and
    // the whole batch (valid + corrupt) redelivers.
    final recorded = events.isEmpty ? 0 : await repository.recordAll(events);
    if (ackIds.isNotEmpty) await transport.ack(queue, ackIds);
    return RelayIngestResult(
      polled: batch.length,
      recorded: recorded,
      acked: ackIds.length,
      corruptIds: List.unmodifiable(corruptIds),
    );
  }
}
