import assert from "node:assert/strict";
import { test } from "node:test";

import { InMemorySnapshotStore, StoredQueue } from "../src/queue.ts";
import { ManualClock, RelayError } from "../src/types.ts";
import type { QueueConfig } from "../src/types.ts";

function makeQueue(config: Partial<QueueConfig> = {}): { queue: StoredQueue; clock: ManualClock } {
  const clock = new ManualClock(1_000_000);
  let counter = 0;
  const queue = new StoredQueue({
    clock,
    config: { visibilityTimeoutMs: 5_000, ...config },
    idGenerator: { next: () => `msg-${++counter}` },
  });
  return { queue, clock };
}

function expectCode(fn: () => unknown, code: string): void {
  assert.throws(fn, (error: unknown) => error instanceof RelayError && error.code === code);
}

test("enqueue -> poll -> ack removes the message", () => {
  const { queue } = makeQueue();
  const { message, deduplicated } = queue.enqueue("inbox-a", { payload: "ciphertext-1" });
  assert.equal(deduplicated, false);
  assert.equal(message.seq, 1);

  const polled = queue.poll("inbox-a");
  assert.equal(polled.messages.length, 1);
  assert.equal(polled.messages[0].payload, "ciphertext-1");
  assert.equal(polled.messages[0].deliveries, 1);
  assert.equal(polled.expiredDropped, 0);

  // In-flight: a second poll before the visibility timeout sees nothing.
  assert.equal(queue.poll("inbox-a").messages.length, 0);

  const acked = queue.ack("inbox-a", [message.id]);
  assert.deepEqual(acked, { acked: [message.id], missing: [] });
  assert.equal(queue.stats("inbox-a").total, 0);
  // Acking again reports missing, not an error.
  assert.deepEqual(queue.ack("inbox-a", [message.id]).missing, [message.id]);
});

test("poll order follows per-queue sequence", () => {
  const { queue } = makeQueue();
  queue.enqueue("q", { payload: "one" });
  queue.enqueue("q", { payload: "two" });
  queue.enqueue("other", { payload: "elsewhere" });
  const polled = queue.poll("q");
  assert.deepEqual(
    polled.messages.map((m) => m.payload),
    ["one", "two"],
  );
  assert.deepEqual(
    polled.messages.map((m) => m.seq),
    [1, 2],
  );
});

test("un-acked message is redelivered after the visibility timeout", () => {
  const { queue, clock } = makeQueue();
  queue.enqueue("q", { payload: "retry-me" });
  assert.equal(queue.poll("q").messages.length, 1);
  clock.advance(4_999);
  assert.equal(queue.poll("q").messages.length, 0);
  clock.advance(1);
  const again = queue.poll("q");
  assert.equal(again.messages.length, 1);
  assert.equal(again.messages[0].deliveries, 2);
});

test("nack makes a message visible again, optionally delayed", () => {
  const { queue, clock } = makeQueue();
  const { message } = queue.enqueue("q", { payload: "nack-me" });
  queue.poll("q");
  queue.nack("q", [message.id], 2_000);
  assert.equal(queue.poll("q").messages.length, 0);
  clock.advance(2_000);
  assert.equal(queue.poll("q").messages.length, 1);
  queue.nack("q", [message.id]);
  assert.equal(queue.poll("q").messages.length, 1);
});

test("TTL expiry drops the message and counts it", () => {
  const { queue, clock } = makeQueue();
  queue.enqueue("q", { payload: "short-lived", ttlMs: 10_000 });
  queue.enqueue("q", { payload: "long-lived", ttlMs: 60_000 });
  clock.advance(10_000);
  const polled = queue.poll("q");
  assert.equal(polled.expiredDropped, 1);
  assert.deepEqual(
    polled.messages.map((m) => m.payload),
    ["long-lived"],
  );
  const stats = queue.stats("q");
  assert.equal(stats.expiredDroppedTotal, 1);
  assert.equal(stats.total, 1);
});

test("sweepAll drops expired messages across queues", () => {
  const { queue, clock } = makeQueue();
  queue.enqueue("a", { payload: "x", ttlMs: 1_000 });
  queue.enqueue("b", { payload: "y", ttlMs: 1_000 });
  queue.enqueue("b", { payload: "z", ttlMs: 9_000 });
  clock.advance(1_500);
  assert.equal(queue.sweepAll(), 2);
  assert.equal(queue.stats("a").total, 0);
  assert.equal(queue.stats("b").total, 1);
});

test("poll batching respects maxBatch and clamps to the configured limit", () => {
  const { queue } = makeQueue({ maxBatchSize: 3 });
  for (let i = 0; i < 5; i += 1) {
    queue.enqueue("q", { payload: `p-${i}` });
  }
  assert.equal(queue.poll("q", 2).messages.length, 2);
  // Asking for more than the configured limit is clamped, not an error.
  assert.equal(queue.poll("q", 100).messages.length, 3);
  expectCode(() => queue.poll("q", 0), "INVALID_REQUEST");
});

test("batch enqueue stores all items and rejects oversized batches atomically", () => {
  const { queue } = makeQueue({ maxBatchSize: 3 });
  const results = queue.enqueueBatch("q", [
    { payload: "a" },
    { payload: "b" },
    { payload: "c" },
  ]);
  assert.equal(results.length, 3);
  assert.deepEqual(
    results.map((r) => r.message.seq),
    [1, 2, 3],
  );
  expectCode(
    () =>
      queue.enqueueBatch("q", [
        { payload: "1" },
        { payload: "2" },
        { payload: "3" },
        { payload: "4" },
      ]),
    "BATCH_TOO_LARGE",
  );
  assert.equal(queue.stats("q").total, 3);
});

test("batch enqueue is atomic when one item is invalid", () => {
  const { queue } = makeQueue();
  expectCode(
    () => queue.enqueueBatch("q", [{ payload: "ok" }, { payload: "" }]),
    "INVALID_PAYLOAD",
  );
  assert.equal(queue.stats("q").total, 0);
});

test("idempotency key dedupes retries, including after ack", () => {
  const { queue } = makeQueue();
  const first = queue.enqueue("q", { payload: "once", idempotencyKey: "op-1" });
  const retry = queue.enqueue("q", { payload: "once", idempotencyKey: "op-1" });
  assert.equal(retry.deduplicated, true);
  assert.equal(retry.message.id, first.message.id);
  assert.equal(queue.stats("q").total, 1);

  queue.ack("q", [first.message.id]);
  const afterAck = queue.enqueue("q", { payload: "once", idempotencyKey: "op-1" });
  assert.equal(afterAck.deduplicated, true);
  assert.equal(afterAck.message.id, first.message.id);
  assert.equal(queue.stats("q").total, 0);

  // A different key is a different message.
  const other = queue.enqueue("q", { payload: "once", idempotencyKey: "op-2" });
  assert.equal(other.deduplicated, false);
  assert.equal(queue.stats("q").total, 1);
});

test("dedupe inside one batch collapses repeated keys", () => {
  const { queue } = makeQueue();
  const results = queue.enqueueBatch("q", [
    { payload: "a", idempotencyKey: "k" },
    { payload: "a", idempotencyKey: "k" },
    { payload: "b", idempotencyKey: "j" },
  ]);
  assert.deepEqual(
    results.map((r) => r.deduplicated),
    [false, true, false],
  );
  assert.equal(results[0].message.id, results[1].message.id);
  assert.equal(queue.stats("q").total, 2);
});

test("queue message cap applies backpressure without dropping the oldest", () => {
  const { queue } = makeQueue({ maxMessagesPerQueue: 2 });
  queue.enqueue("q", { payload: "first" });
  queue.enqueue("q", { payload: "second" });
  expectCode(() => queue.enqueue("q", { payload: "third" }), "QUEUE_FULL");
  // Nothing was silently evicted.
  assert.deepEqual(
    queue.poll("q").messages.map((m) => m.payload),
    ["first", "second"],
  );
  // A deduped retry still succeeds at the cap (it stores nothing new).
  const { queue: capped } = makeQueue({ maxMessagesPerQueue: 1 });
  capped.enqueue("q", { payload: "x", idempotencyKey: "k" });
  assert.equal(capped.enqueue("q", { payload: "x", idempotencyKey: "k" }).deduplicated, true);
});

test("queue byte cap applies backpressure", () => {
  const { queue } = makeQueue({ maxBytesPerQueue: 10 });
  queue.enqueue("q", { payload: "123456" });
  expectCode(() => queue.enqueue("q", { payload: "12345" }), "QUEUE_FULL");
  queue.enqueue("q", { payload: "1234" });
  assert.equal(queue.stats("q").bytes, 10);
});

test("oversized payload and invalid inputs are rejected with classified errors", () => {
  const { queue } = makeQueue({ maxPayloadBytes: 4 });
  expectCode(() => queue.enqueue("q", { payload: "12345" }), "PAYLOAD_TOO_LARGE");
  expectCode(() => queue.enqueue("q", { payload: "" }), "INVALID_PAYLOAD");
  expectCode(() => queue.enqueue("bad name!", { payload: "x" }), "INVALID_QUEUE");
  expectCode(() => queue.enqueue("q", { payload: "x", ttlMs: 0 }), "INVALID_PAYLOAD");
  expectCode(
    () => queue.enqueue("q", { payload: "x", ttlMs: 31 * 24 * 60 * 60 * 1000 }),
    "INVALID_PAYLOAD",
  );
});

test("stats separates ready and in-flight", () => {
  const { queue } = makeQueue();
  queue.enqueue("q", { payload: "a" });
  queue.enqueue("q", { payload: "b" });
  queue.poll("q", 1);
  const stats = queue.stats("q");
  assert.equal(stats.ready, 1);
  assert.equal(stats.inFlight, 1);
  assert.equal(stats.total, 2);
  assert.equal(queue.stats("never-seen").total, 0);
});

test("snapshot round-trips through the in-memory store", () => {
  const clock = new ManualClock(5_000);
  const store = new InMemorySnapshotStore();
  let counter = 0;
  const ids = { next: () => `id-${++counter}` };
  const first = new StoredQueue({ clock, store, idGenerator: ids });
  first.enqueue("q", { payload: "persisted", idempotencyKey: "op-9" });
  first.enqueue("q", { payload: "also-persisted" });

  const restored = new StoredQueue({ clock, store, idGenerator: ids });
  const polled = restored.poll("q");
  assert.deepEqual(
    polled.messages.map((m) => m.payload),
    ["persisted", "also-persisted"],
  );
  // Dedupe memory and sequence survive the round-trip.
  assert.equal(
    restored.enqueue("q", { payload: "persisted", idempotencyKey: "op-9" }).deduplicated,
    true,
  );
  assert.equal(restored.enqueue("q", { payload: "next" }).message.seq, 3);
});

test("corrupt snapshot fails loudly instead of starting empty", () => {
  const store = new InMemorySnapshotStore("{not json");
  expectCode(() => new StoredQueue({ store }), "INVALID_REQUEST");
});
