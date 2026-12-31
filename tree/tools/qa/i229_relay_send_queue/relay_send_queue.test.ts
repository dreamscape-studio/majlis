import assert from "node:assert/strict";
import test from "node:test";

import { RelaySendQueue, RelaySendQueueError } from "./relay_send_queue.ts";

test("enqueue starts queued, claims FIFO into sending, then sent", () => {
  const q = new RelaySendQueue();
  q.enqueue("a", "env-a", 100);
  q.enqueue("b", "env-b", 90);
  assert.equal(q.get("a")?.state, "queued");
  const first = q.claimNext(110);
  assert.equal(first?.id, "b"); // oldest enqueuedAt first
  assert.equal(first?.state, "sending");
  assert.equal(first?.attempts, 1);
  const sent = q.markSent("b", 120);
  assert.equal(sent.state, "sent");
  assert.equal(sent.sentAt, 120);
  assert.equal(q.claimNext(130)?.id, "a");
  assert.equal(q.claimNext(140), null); // a in flight, nothing else due
});

test("failed attempt goes to retry with exponential backoff, not due early", () => {
  const q = new RelaySendQueue({ maxAttempts: 5, baseDelayMs: 1000, maxDelayMs: 60000 });
  q.enqueue("a", "env-a", 0);
  q.claimNext(0);
  const r1 = q.markAttemptFailed("a", "offline", 0);
  assert.equal(r1.state, "retry");
  assert.equal(r1.nextAttemptAt, 1000);
  assert.equal(r1.lastError, "offline");
  assert.equal(q.claimNext(999), null);
  assert.equal(q.claimNext(1000)?.attempts, 2);
  const r2 = q.markAttemptFailed("a", "offline", 1000);
  assert.equal(r2.nextAttemptAt, 1000 + 2000);
});

test("backoff is capped and budget exhaustion lands in terminal failed", () => {
  const q = new RelaySendQueue({ maxAttempts: 3, baseDelayMs: 1000, maxDelayMs: 1500 });
  q.enqueue("a", "env-a", 0);
  q.claimNext(0);
  assert.equal(q.markAttemptFailed("a", "e1", 0).nextAttemptAt, 1000);
  q.claimNext(1000);
  assert.equal(q.markAttemptFailed("a", "e2", 1000).nextAttemptAt, 2500); // capped
  q.claimNext(2500);
  const failed = q.markAttemptFailed("a", "e3", 2500);
  assert.equal(failed.state, "failed");
  assert.equal(failed.nextAttemptAt, null);
  assert.equal(q.claimNext(999999), null);
});

test("author can retryFailed with a fresh budget or remove a failed item", () => {
  const q = new RelaySendQueue({ maxAttempts: 1 });
  q.enqueue("a", "env-a", 0);
  q.enqueue("b", "env-b", 0);
  q.claimNext(0);
  q.markAttemptFailed("a", "boom", 0);
  assert.equal(q.get("a")?.state, "failed");
  const requeued = q.retryFailed("a", 10);
  assert.equal(requeued.state, "queued");
  assert.equal(requeued.attempts, 0);
  assert.equal(q.remove("b"), true);
  assert.equal(q.get("b"), null);
  assert.equal(q.remove("missing"), false);
});

test("duplicate ids and empty fields are rejected", () => {
  const q = new RelaySendQueue();
  q.enqueue("a", "env-a", 0);
  assert.throws(
    () => q.enqueue("a", "env-other", 1),
    (e: unknown) => e instanceof RelaySendQueueError && e.code === "duplicate-id",
  );
  assert.throws(() => q.enqueue("", "env", 1), RelaySendQueueError);
  assert.throws(() => q.enqueue("b", "", 1), RelaySendQueueError);
});

test("invalid transitions throw instead of silently changing state", () => {
  const q = new RelaySendQueue();
  q.enqueue("a", "env-a", 0);
  assert.throws(() => q.markSent("a", 1), RelaySendQueueError); // still queued
  assert.throws(() => q.markAttemptFailed("a", "e", 1), RelaySendQueueError);
  assert.throws(() => q.retryFailed("a", 1), RelaySendQueueError);
  assert.throws(() => q.markSent("nope", 1), RelaySendQueueError);
  q.claimNext(2);
  assert.throws(() => q.remove("a"), RelaySendQueueError); // in flight
  assert.equal(q.get("a")?.state, "sending");
});

test("no item ever claims a sender signature", () => {
  const q = new RelaySendQueue();
  q.enqueue("a", "env-a", 0);
  q.claimNext(0);
  q.markSent("a", 1);
  for (const item of q.snapshot().items) {
    assert.equal(item.signatureStatus, "not-claimed");
  }
  assert.equal("senderSignature" in q.snapshot().items[0], false);
});

test("snapshot counts every explicit state for the author UI", () => {
  const q = new RelaySendQueue({ maxAttempts: 1 });
  q.enqueue("queued-1", "e", 0);
  q.enqueue("sending-1", "e", 1);
  q.enqueue("failed-1", "e", 2);
  q.enqueue("sent-1", "e", 3);
  q.claimNext(10); // queued-1 -> sending (oldest)
  q.markSent("queued-1", 11);
  q.claimNext(12); // sending-1 stays sending
  q.claimNext(13); // failed-1
  q.markAttemptFailed("failed-1", "boom", 14);
  const snap = q.snapshot();
  assert.deepEqual(snap.counts, { queued: 1, sending: 1, retry: 0, failed: 1, sent: 1 });
  assert.deepEqual(
    snap.items.map((i) => i.id),
    ["queued-1", "sending-1", "failed-1", "sent-1"],
  );
});

test("serialize/restore round-trips and recovers a crashed sending item", () => {
  const q = new RelaySendQueue({ maxAttempts: 3 });
  q.enqueue("a", "env-a", 0);
  q.enqueue("b", "env-b", 1);
  q.claimNext(2); // a sending, then "crash"
  const restored = RelaySendQueue.restore(q.serialize(), { maxAttempts: 3 }, 5000);
  const a = restored.get("a");
  assert.equal(a?.state, "retry"); // never claimed sent, never dropped
  assert.equal(a?.nextAttemptAt, 5000);
  assert.equal(a?.attempts, 1);
  assert.equal(a?.lastError, "recovered-while-sending");
  assert.equal(restored.get("b")?.state, "queued");
  assert.equal(restored.claimNext(5000)?.id, "a");
});

test("restore of an exhausted sending item lands in failed", () => {
  const q = new RelaySendQueue({ maxAttempts: 1 });
  q.enqueue("a", "env-a", 0);
  q.claimNext(0);
  const restored = RelaySendQueue.restore(q.serialize(), { maxAttempts: 1 }, 100);
  assert.equal(restored.get("a")?.state, "failed");
});

test("restore rejects malformed snapshots and duplicate ids", () => {
  assert.throws(
    () => RelaySendQueue.restore({ version: 2, items: [] }, {}, 0),
    RelaySendQueueError,
  );
  const item = {
    id: "a",
    payload: "e",
    state: "queued" as const,
    attempts: 0,
    enqueuedAt: 0,
    updatedAt: 0,
    nextAttemptAt: null,
    sentAt: null,
    lastError: null,
    signatureStatus: "not-claimed" as const,
  };
  assert.throws(
    () => RelaySendQueue.restore({ version: 1, items: [item, item] }, {}, 0),
    RelaySendQueueError,
  );
});

test("returned items are copies; mutating them does not corrupt the queue", () => {
  const q = new RelaySendQueue();
  const item = q.enqueue("a", "env-a", 0);
  item.state = "sent";
  assert.equal(q.get("a")?.state, "queued");
});
