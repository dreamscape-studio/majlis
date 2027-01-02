// Outbox journal compaction: acked payloads must not accumulate
// until the 1 MiB secure-store document cap bricks appends.
// Compaction rewrites the journal to its minimal equivalent
// (pending/dead + attempt counts + ack tombstones) under the
// journal lock, best-effort, retried by the next operation.
import 'dart:async';
import 'dart:convert';

import 'package:flutter_test/flutter_test.dart';
import 'package:majlis_app/features/chat/outbox.dart';

void main() {
  group('DurableOutbox compaction', () {
    test('acked payloads compact away; restart state identical', () async {
      final lines = <String>[];
      OutboxStore store() =>
          (read: () => List.of(lines), append: (l) async => lines.add(l));
      Future<void> rewrite(List<String> next) async => lines
        ..clear()
        ..addAll(next);
      final payload = 'p' * 200;
      final outbox = DurableOutbox(
        store(),
        rewrite: rewrite,
        compactionThresholdBytes: 300,
        maxAttempts: 2,
      );
      await outbox.enqueue('q', payload, 'k1');
      await outbox.enqueue('q', payload, 'k2');
      await outbox.enqueue('q', payload, 'k3');
      // k1 acked, k2 fails once, k3 fails to dead-letter (2 passes).
      var pass = 0;
      Future<bool> sender(String q, String p, String k) async {
        if (k == 'k1') return true;
        if (k == 'k2') return pass > 0;
        return false;
      }

      await outbox.flush(sender);
      pass++;
      await outbox.flush(sender);
      // Journal compacted: no acked payload remains for k1, and
      // the document is far below the uncompacted size.
      final joined = lines.join('\n');
      expect(lines.where((l) => l.contains(payload)).length, 1);
      expect(joined, contains('"kind":"ack","key":"k1"'));
      final restarted = DurableOutbox(
        store(),
        rewrite: rewrite,
        compactionThresholdBytes: 300,
        maxAttempts: 2,
      );
      expect(restarted.pending, isEmpty);
      expect(restarted.dead.keys, ['k3']);
      expect(restarted.dead['k3']!.attempts, 2);
      expect(restarted.dead['k3']!.payload, payload);
      // Done keys stay done across compaction + restart.
      expect(await restarted.enqueue('q', payload, 'k1'), isFalse);
      expect(await restarted.enqueue('q', payload, 'k2'), isFalse);
    });

    test('pending attempts survive compaction', () async {
      final lines = <String>[];
      final outbox = DurableOutbox(
        (read: () => List.of(lines), append: (l) async => lines.add(l)),
        rewrite: (next) async => lines
          ..clear()
          ..addAll(next),
        compactionThresholdBytes: 200,
        maxAttempts: 5,
      );
      await outbox.enqueue('q', 'p' * 150, 'k1');
      await outbox.flush((q, p, k) async => false);
      await outbox.flush((q, p, k) async => false);
      final restarted = DurableOutbox((
        read: () => List.of(lines),
        append: (l) async => lines.add(l),
      ));
      expect(restarted.pending['k1']!.attempts, 2);
    });

    test('compaction failure never fails the operation; retried', () async {
      final lines = <String>[];
      var rewriteFails = true;
      final outbox = DurableOutbox(
        (read: () => List.of(lines), append: (l) async => lines.add(l)),
        rewrite: (next) async {
          if (rewriteFails) throw StateError('store refused');
          lines
            ..clear()
            ..addAll(next);
        },
        compactionThresholdBytes: 200,
      );
      await outbox.enqueue('q', 'p' * 150, 'k1');
      final result = await outbox.flush((q, p, k) async => true);
      expect(result, (1, 0, 0));
      expect(lines.join(), contains('p' * 150)); // uncompacted, valid
      rewriteFails = false;
      // Next operation retries compaction before appending.
      expect(await outbox.enqueue('q', 'x', 'k2'), isTrue);
      expect(lines.join(), isNot(contains('p' * 150)));
      expect(lines.join(), contains('"kind":"ack","key":"k1"'));
    });

    test('pre-enqueue compaction recovers a capped journal', () async {
      // History accumulated before compaction existed: enqueue+ack
      // pairs whose payloads push the document over the store cap,
      // so appends are refused until compaction runs.
      final payload = 'p' * 200;
      final lines = <String>[
        for (var i = 0; i < 4; i++) ...[
          jsonEncode({
            'kind': 'enqueue',
            'key': 'old$i',
            'queue': 'q',
            'payload': payload,
          }),
          jsonEncode({'kind': 'ack', 'key': 'old$i'}),
        ],
      ];
      const cap = 900;
      final outbox = DurableOutbox(
        (
          read: () => List.of(lines),
          append: (l) async {
            final next = [...lines, l].join('\n');
            if (utf8.encode(next).length > cap) {
              throw StateError('over cap');
            }
            lines.add(l);
          },
        ),
        rewrite: (next) async => lines
          ..clear()
          ..addAll(next),
        compactionThresholdBytes: 300,
      );
      expect(await outbox.enqueue('q', 'new', 'k-new'), isTrue);
      expect(lines.join(), isNot(contains(payload)));
      final restarted = DurableOutbox((
        read: () => List.of(lines),
        append: (l) async => lines.add(l),
      ));
      expect(restarted.pending.keys, ['k-new']);
      expect(await restarted.enqueue('q', 'x', 'old0'), isFalse);
    });

    test('enqueue during compaction rewrite is not overwritten', () async {
      final lines = <String>[];
      final gate = Completer<void>();
      var rewriteStarted = false;
      final outbox = DurableOutbox(
        (read: () => List.of(lines), append: (l) async => lines.add(l)),
        rewrite: (next) async {
          rewriteStarted = true;
          await gate.future;
          lines
            ..clear()
            ..addAll(next);
        },
        compactionThresholdBytes: 200,
      );
      await outbox.enqueue('q', 'p' * 150, 'k1');
      final flushing = outbox.flush((q, p, k) async => true);
      // Wait until compaction is inside the gated rewrite, then
      // enqueue concurrently: its append must land after the
      // rewrite, never be overwritten by it.
      while (!rewriteStarted) {
        await Future<void>.delayed(Duration.zero);
      }
      final enqueuing = outbox.enqueue('q', 'fresh', 'k2');
      gate.complete();
      expect(await flushing, (1, 0, 0));
      expect(await enqueuing, isTrue);
      final restarted = DurableOutbox((
        read: () => List.of(lines),
        append: (l) async => lines.add(l),
      ));
      expect(restarted.pending.keys, ['k2']);
      expect(await restarted.enqueue('q', 'x', 'k1'), isFalse);
    });

    test('capped journal recovers via flush, requeue, abandon', () async {
      // Same capped history as the enqueue recovery test, plus a
      // live pending entry and a dead letter. Each operation must
      // compact before its first append, not only after success.
      List<String> cappedLines() {
        final payload = 'p' * 200;
        return [
          for (var i = 0; i < 4; i++) ...[
            jsonEncode({
              'kind': 'enqueue',
              'key': 'old$i',
              'queue': 'q',
              'payload': payload,
            }),
            jsonEncode({'kind': 'ack', 'key': 'old$i'}),
          ],
          jsonEncode({
            'kind': 'enqueue',
            'key': 'live',
            'queue': 'q',
            'payload': 'x',
          }),
          jsonEncode({
            'kind': 'enqueue',
            'key': 'dead1',
            'queue': 'q',
            'payload': 'y',
          }),
          jsonEncode({'kind': 'attempt', 'key': 'dead1', 'attempts': 5}),
          jsonEncode({'kind': 'dead', 'key': 'dead1'}),
        ];
      }

      DurableOutbox capped(List<String> lines) => DurableOutbox(
        (
          read: () => List.of(lines),
          append: (l) async {
            if (utf8.encode([...lines, l].join('\n')).length > 900) {
              throw StateError('over cap');
            }
            lines.add(l);
          },
        ),
        rewrite: (next) async => lines
          ..clear()
          ..addAll(next),
        compactionThresholdBytes: 300,
      );

      final flushLines = cappedLines();
      final flushing = capped(flushLines);
      expect(await flushing.flush((q, p, k) async => true), (1, 0, 0));
      expect(flushLines.join(), isNot(contains('p' * 200)));

      final requeueLines = cappedLines();
      expect(await capped(requeueLines).requeue('dead1'), isTrue);
      expect(requeueLines.join(), isNot(contains('p' * 200)));

      final abandonLines = cappedLines();
      final abandoning = capped(abandonLines);
      expect(await abandoning.abandon('dead1'), isTrue);
      expect(abandonLines.join(), isNot(contains('p' * 200)));
      final restarted = DurableOutbox((
        read: () => List.of(abandonLines),
        append: (l) async => abandonLines.add(l),
      ));
      expect(restarted.dead, isEmpty);
      expect(await restarted.enqueue('q', 'z', 'dead1'), isFalse);
    });

    test('abandon during gated rewrite is not overwritten', () async {
      final payload = 'p' * 200;
      final lines = <String>[
        jsonEncode({
          'kind': 'enqueue',
          'key': 'old',
          'queue': 'q',
          'payload': payload,
        }),
        jsonEncode({'kind': 'ack', 'key': 'old'}),
        jsonEncode({
          'kind': 'enqueue',
          'key': 'dead1',
          'queue': 'q',
          'payload': 'y',
        }),
        jsonEncode({'kind': 'dead', 'key': 'dead1'}),
        jsonEncode({
          'kind': 'enqueue',
          'key': 'live',
          'queue': 'q',
          'payload': 'x',
        }),
      ];
      final gate = Completer<void>();
      var rewriteStarted = false;
      final outbox = DurableOutbox(
        (read: () => List.of(lines), append: (l) async => lines.add(l)),
        rewrite: (next) async {
          rewriteStarted = true;
          await gate.future;
          lines
            ..clear()
            ..addAll(next);
        },
        compactionThresholdBytes: 200,
      );
      final flushing = outbox.flush((q, p, k) async => true);
      while (!rewriteStarted) {
        await Future<void>.delayed(Duration.zero);
      }
      final abandoning = outbox.abandon('dead1');
      // Give a lockless abandon every chance to append its line
      // before the gated rewrite lands on top of it.
      await Future<void>.delayed(const Duration(milliseconds: 50));
      gate.complete();
      expect(await flushing, (1, 0, 0));
      expect(await abandoning, isTrue);
      final restarted = DurableOutbox((
        read: () => List.of(lines),
        append: (l) async => lines.add(l),
      ));
      expect(restarted.dead, isEmpty);
      expect(await restarted.enqueue('q', 'z', 'dead1'), isFalse);
    });

    test('ack append in flight is not overwritten by compaction', () async {
      // Models SecureLineJournal: appends/rewrites share one
      // serialized write chain, so a rewrite queued behind an
      // in-flight ack append lands after it and would overwrite
      // it if the compaction snapshot predates the ack's state
      // update. The journal lock must prevent that snapshot.
      final payload = 'p' * 200;
      final lines = <String>[
        jsonEncode({
          'kind': 'enqueue',
          'key': 'old',
          'queue': 'q',
          'payload': payload,
        }),
        jsonEncode({'kind': 'ack', 'key': 'old'}),
        jsonEncode({
          'kind': 'enqueue',
          'key': 'dead1',
          'queue': 'q',
          'payload': payload,
        }),
        jsonEncode({'kind': 'dead', 'key': 'dead1'}),
        jsonEncode({
          'kind': 'enqueue',
          'key': 'live',
          'queue': 'q',
          'payload': 'x',
        }),
        jsonEncode({
          'kind': 'enqueue',
          'key': 'live2',
          'queue': 'q',
          'payload': 'x',
        }),
      ];
      var writeTail = Future<void>.value();
      Future<void> enqueueWrite(Future<void> Function() op) {
        final run = writeTail.then((_) => op());
        writeTail = run.then((_) {}, onError: (_) {});
        return run;
      }

      var rewriteCalls = 0;
      final ackGate = Completer<void>();
      var ackAppendStarted = false;
      final outbox = DurableOutbox(
        (
          read: () => List.of(lines),
          append: (l) => enqueueWrite(() async {
            if (l.contains('"kind":"ack","key":"live2"')) {
              ackAppendStarted = true;
              await ackGate.future;
            }
            lines.add(l);
          }),
        ),
        rewrite: (next) {
          // Only the flush pre-compaction and the abandon
          // pre-compaction may land; later housekeeping rewrites
          // fail, so they cannot mask a snapshot race by
          // re-compacting correctly afterwards.
          if (++rewriteCalls > 2) {
            return Future.error(StateError('store refused'));
          }
          return enqueueWrite(() async {
            lines
              ..clear()
              ..addAll(next);
          });
        },
        compactionThresholdBytes: 200,
      );
      final flushing = outbox.flush((q, p, k) async => true);
      while (!ackAppendStarted) {
        await Future<void>.delayed(Duration.zero);
      }
      // Trigger compaction from the mutation chain while the ack
      // append is in flight and its state update has not landed.
      // (The dead letter's payload keeps the journal over the
      // threshold even after the flush's own pre-compaction.)
      final abandoning = outbox.abandon('dead1');
      await Future<void>.delayed(const Duration(milliseconds: 50));
      ackGate.complete();
      expect(await flushing, (2, 0, 0));
      expect(await abandoning, isTrue);
      final restarted = DurableOutbox((
        read: () => List.of(lines),
        append: (l) async => lines.add(l),
      ));
      expect(restarted.pending, isEmpty);
      expect(restarted.dead, isEmpty);
      expect(await restarted.enqueue('q', 'z', 'live2'), isFalse);
    });

    test('already-minimal journal over threshold is not rewritten', () async {
      final lines = <String>[
        for (var i = 0; i < 30; i++)
          jsonEncode({'kind': 'ack', 'key': 'done-key-$i'}),
      ];
      var rewrites = 0;
      final outbox = DurableOutbox(
        (read: () => List.of(lines), append: (l) async => lines.add(l)),
        rewrite: (next) async {
          rewrites++;
          lines
            ..clear()
            ..addAll(next);
        },
        compactionThresholdBytes: 200,
      );
      await outbox.enqueue('q', 'x', 'k1');
      await outbox.flush((q, p, k) async => true);
      await outbox.enqueue('q', 'x', 'k2');
      await outbox.flush((q, p, k) async => true);
      // Each ack creates exactly one redundant line, so at most
      // one compaction per ack — never a rewrite per operation.
      expect(rewrites, lessThanOrEqualTo(2));
    });

    test('no rewrite seam means append-only, unchanged', () async {
      final lines = <String>[];
      final outbox = DurableOutbox((
        read: () => List.of(lines),
        append: (l) async => lines.add(l),
      ), compactionThresholdBytes: 10);
      await outbox.enqueue('q', 'p' * 100, 'k1');
      await outbox.flush((q, p, k) async => true);
      expect(lines.length, 2);
      expect(lines.join(), contains('p' * 100));
    });
  });
}
