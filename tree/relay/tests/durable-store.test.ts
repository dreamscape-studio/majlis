// I-09 slice 2: durable store adapter contract, CAS conflict handling,
// concurrent writers, and load-shaped queue/handler exercise. The adapter
// under test is the in-memory reference implementation: these tests prove
// the contract semantics (versioning, no lost update, retry), not provider
// durability, which stays NOT TESTED.
import assert from "node:assert/strict";
import test from "node:test";

import {
  DurableQueueSession,
  InMemoryDurableStoreAdapter,
  StoreConflictError,
  transactDurable,
} from "../src/durable-store.ts";
import { createRelayHandler } from "../src/handler.ts";
import { StoredQueue } from "../src/queue.ts";
import { StaticTokenChecker } from "../src/token.ts";
import { ManualClock } from "../src/types.ts";

test("adapter: empty load is null, CAS creates version 1 and increments", async () => {
  const adapter = new InMemoryDurableStoreAdapter(new ManualClock(1_000));
  assert.equal(await adapter.load(), null);

  const first = await adapter.compareAndSwap(null, '{"version":1,"queues":[]}');
  assert.equal(first.version, 1);
  assert.equal(first.updatedAt, 1_000);

  const second = await adapter.compareAndSwap(1, '{"version":1,"queues":[]}');
  assert.equal(second.version, 2);
  assert.equal((await adapter.load())?.version, 2);
});

test("adapter: stale writer conflicts and stores nothing", async () => {
  const adapter = new InMemoryDurableStoreAdapter();
  await adapter.compareAndSwap(null, '{"winner":true}');

  await assert.rejects(
    adapter.compareAndSwap(null, '{"loser":true}'),
    (error: unknown) =>
      error instanceof StoreConflictError &&
      error.expectedVersion === null &&
      error.actualVersion === 1,
  );
  await assert.rejects(adapter.compareAndSwap(7, '{"loser":true}'), StoreConflictError);

  const stored = await adapter.load();
  assert.equal(stored?.version, 1);
  assert.equal(stored?.snapshotJson, '{"winner":true}');
});

test("adapter: invalid snapshot or version is a classified 400", async () => {
  const adapter = new InMemoryDurableStoreAdapter();
  await assert.rejects(adapter.compareAndSwap(null, ""), /non-empty/);
  await assert.rejects(adapter.compareAndSwap(null, "not json"), /valid JSON/);
  await assert.rejects(adapter.compareAndSwap(0, "{}"), /positive integer/);
  await assert.rejects(adapter.compareAndSwap(1.5, "{}"), /positive integer/);
  assert.equal(await adapter.load(), null);
});

test("session: flush then reopen preserves messages, dedupe, and seq", async () => {
  const adapter = new InMemoryDurableStoreAdapter();
  const clock = new ManualClock(5_000);

  const session = await DurableQueueSession.open(adapter, { clock });
  assert.equal(session.loadedVersion, null);
  session.queue.enqueue("inbox", { payload: "one", idempotencyKey: "op-1" });
  session.queue.enqueue("inbox", { payload: "two" });
  const written = await session.flush();
  assert.equal(written.version, 1);
  assert.equal(session.loadedVersion, 1);

  const reopened = await DurableQueueSession.open(adapter, { clock });
  assert.equal(reopened.loadedVersion, 1);
  const retry = reopened.queue.enqueue("inbox", {
    payload: "one",
    idempotencyKey: "op-1",
  });
  assert.equal(retry.deduplicated, true);
  const third = reopened.queue.enqueue("inbox", { payload: "three" });
  assert.equal(third.message.seq, 3);
  const polled = reopened.queue.poll("inbox", 10);
  assert.deepEqual(
    polled.messages.map((message) => message.payload),
    ["one", "two", "three"],
  );
});

test("session: two writers from one version, second flush conflicts, no lost update", async () => {
  const adapter = new InMemoryDurableStoreAdapter();
  const a = await DurableQueueSession.open(adapter);
  const b = await DurableQueueSession.open(adapter);
  a.queue.enqueue("q", { payload: "from-a" });
  b.queue.enqueue("q", { payload: "from-b" });

  await a.flush();
  await assert.rejects(b.flush(), StoreConflictError);

  const reopened = await DurableQueueSession.open(adapter);
  assert.deepEqual(
    reopened.queue.poll("q", 10).messages.map((message) => message.payload),
    ["from-a"],
  );
});

test("session: corrupt stored snapshot fails loudly on open", async () => {
  const adapter = new InMemoryDurableStoreAdapter();
  await adapter.compareAndSwap(null, '{"version":99,"queues":[]}');
  await assert.rejects(DurableQueueSession.open(adapter), /unsupported shape/);
});

test("transact: 20 concurrent writers all land, seqs unique and complete", async () => {
  const adapter = new InMemoryDurableStoreAdapter();
  const writers = 20;
  const outcomes = await Promise.all(
    Array.from({ length: writers }, (_, i) =>
      transactDurable(
        adapter,
        (queue) => queue.enqueue("shared", { payload: `w-${i}`, idempotencyKey: `op-${i}` }),
        { maxAttempts: 64 },
      ),
    ),
  );
  assert.equal(outcomes.length, writers);
  // Exactly one writer wins each version; versions 1..20 all appear once.
  assert.deepEqual(
    outcomes.map((outcome) => outcome.version).sort((x, y) => x - y),
    Array.from({ length: writers }, (_, i) => i + 1),
  );

  const session = await DurableQueueSession.open(adapter);
  assert.equal(session.loadedVersion, writers);
  const stats = session.queue.stats("shared");
  assert.equal(stats.total, writers);
  const polled = session.queue.poll("shared", 50);
  assert.deepEqual(
    polled.messages.map((message) => message.seq),
    Array.from({ length: writers }, (_, i) => i + 1),
  );
  assert.equal(new Set(polled.messages.map((message) => message.payload)).size, writers);
});

test("transact: exhausted attempts surface the conflict instead of overwriting", async () => {
  const inner = new InMemoryDurableStoreAdapter();
  let mutateCalls = 0;
  const alwaysConflicting = {
    load: () => inner.load(),
    compareAndSwap: async (expectedVersion: number | null) => {
      throw new StoreConflictError(expectedVersion, 99);
    },
  };
  await assert.rejects(
    transactDurable(
      alwaysConflicting,
      (queue) => {
        mutateCalls += 1;
        queue.enqueue("q", { payload: "never-stored" });
      },
      { maxAttempts: 3 },
    ),
    StoreConflictError,
  );
  assert.equal(mutateCalls, 3, "callback retried exactly maxAttempts times");
  assert.equal(await inner.load(), null, "nothing was stored blindly");
});

test("load: 1000 messages across 10 queues enqueue, poll, and ack cleanly", () => {
  const queue = new StoredQueue({
    clock: new ManualClock(0),
    config: { maxMessagesPerQueue: 200, maxBatchSize: 50 },
  });
  const queues = Array.from({ length: 10 }, (_, i) => `load-${i}`);
  let enqueued = 0;
  for (const name of queues) {
    for (let batch = 0; batch < 2; batch += 1) {
      const items = Array.from({ length: 50 }, (_, i) => ({
        payload: `payload-${name}-${batch * 50 + i}`,
        idempotencyKey: `${name}-${batch * 50 + i}`,
      }));
      enqueued += queue.enqueueBatch(name, items).length;
    }
  }
  assert.equal(enqueued, 1_000);

  let acked = 0;
  for (const name of queues) {
    assert.equal(queue.stats(name).total, 100);
    for (let round = 0; round < 2; round += 1) {
      const polled = queue.poll(name, 50);
      assert.equal(polled.messages.length, 50);
      assert.deepEqual(
        polled.messages.map((message) => message.seq),
        Array.from({ length: 50 }, (_, i) => round * 50 + i + 1),
      );
      acked += queue.ack(
        name,
        polled.messages.map((message) => message.id),
      ).acked.length;
    }
    assert.equal(queue.stats(name).total, 0);
  }
  assert.equal(acked, 1_000);
});

test("load: 100 concurrent handler enqueues get unique seqs, then drain", async () => {
  const queue = new StoredQueue({ clock: new ManualClock(0) });
  const handler = createRelayHandler({
    queue,
    tokenChecker: new StaticTokenChecker({ enqueue: "e", poll: "p", ack: "a" }),
  });
  const ctx = { waitUntil: () => undefined };
  const post = (path: string, token: string, body: unknown) =>
    handler.fetch(
      new Request(`https://relay.invalid${path}`, {
        method: "POST",
        headers: { authorization: `Bearer ${token}`, "content-type": "application/json" },
        body: JSON.stringify(body),
      }),
      {},
      ctx,
    );

  const responses = await Promise.all(
    Array.from({ length: 100 }, (_, i) =>
      post("/v1/queues/burst/messages", "e", {
        payload: `burst-${i}`,
        idempotencyKey: `burst-${i}`,
      }),
    ),
  );
  assert.ok(responses.every((response) => response.status === 201));
  const seqs = await Promise.all(
    responses.map(async (response) => {
      const body = (await response.json()) as { seq: number };
      return body.seq;
    }),
  );
  assert.deepEqual(
    [...seqs].sort((x, y) => x - y),
    Array.from({ length: 100 }, (_, i) => i + 1),
  );

  let drained = 0;
  for (let round = 0; round < 2; round += 1) {
    const pollResponse = await post("/v1/queues/burst/poll", "p", { maxBatch: 50 });
    const polled = (await pollResponse.json()) as {
      messages: Array<{ id: string }>;
    };
    assert.equal(polled.messages.length, 50);
    const ackResponse = await post("/v1/queues/burst/ack", "a", {
      ids: polled.messages.map((message) => message.id),
    });
    const acked = (await ackResponse.json()) as { acked: string[] };
    drained += acked.acked.length;
  }
  assert.equal(drained, 100);
  assert.equal(queue.stats("burst").total, 0);
});
