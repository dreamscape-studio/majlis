// I-09 slice 3: handler wired to transactDurable. Every queue route must
// commit to the durable adapter before its response is accepted; a
// simulated restart is a fresh handler instance over the same adapter.
// The adapter is the in-memory reference implementation, so these tests
// prove commit-before-accept, CAS-conflict handling, and restart
// recovery of state — not provider durability (NOT TESTED).
import assert from "node:assert/strict";
import test from "node:test";

import {
  InMemoryDurableStoreAdapter,
  StoreConflictError,
} from "../src/durable-store.ts";
import type { DurableSnapshot, DurableStoreAdapter } from "../src/durable-store.ts";
import { createRelayHandler } from "../src/handler.ts";
import type { RelayHandler } from "../src/handler.ts";
import { StoredQueue } from "../src/queue.ts";
import { StaticTokenChecker } from "../src/token.ts";
import { ManualClock } from "../src/types.ts";

const ctx = { waitUntil: () => undefined };
const tokens = new StaticTokenChecker({
  enqueue: "e",
  poll: "p",
  ack: "a",
  admin: "adm",
});

function durableHandler(
  adapter: DurableStoreAdapter,
  clock: ManualClock,
  maxAttempts?: number,
): RelayHandler {
  return createRelayHandler({
    durable: { adapter, queueOptions: { clock }, maxAttempts },
    tokenChecker: tokens,
  });
}

async function call(
  handler: RelayHandler,
  method: string,
  path: string,
  token: string | null,
  body?: unknown,
): Promise<{ status: number; json: any }> {
  const response = await handler.fetch(
    new Request(`https://relay.invalid${path}`, {
      method,
      headers: {
        ...(token === null ? {} : { authorization: `Bearer ${token}` }),
        "content-type": "application/json",
      },
      body: body === undefined ? undefined : JSON.stringify(body),
    }),
    {},
    ctx,
  );
  return { status: response.status, json: await response.json() };
}

/** Adapter wrapper that injects CAS conflicts / failures on demand. */
class FlakyAdapter implements DurableStoreAdapter {
  readonly inner = new InMemoryDurableStoreAdapter();
  conflictsLeft = 0;
  failSaves = false;
  casCalls = 0;

  load(): Promise<DurableSnapshot | null> {
    return this.inner.load();
  }

  async compareAndSwap(
    expectedVersion: number | null,
    snapshotJson: string,
  ): Promise<DurableSnapshot> {
    this.casCalls += 1;
    if (this.conflictsLeft > 0) {
      this.conflictsLeft -= 1;
      throw new StoreConflictError(expectedVersion, 999);
    }
    if (this.failSaves) {
      throw new Error("simulated durable store outage");
    }
    return this.inner.compareAndSwap(expectedVersion, snapshotJson);
  }
}

test("restart recovery: enqueue, dedupe, and ack survive fresh handlers", async () => {
  const adapter = new InMemoryDurableStoreAdapter();
  const clock = new ManualClock(1_000);

  const first = durableHandler(adapter, clock);
  const enqueued = await call(first, "POST", "/v1/queues/inbox/messages", "e", {
    payload: "ciphertext-1",
    idempotencyKey: "op-1",
  });
  assert.equal(enqueued.status, 201);
  assert.equal((await adapter.load())?.version, 1, "committed before accept");

  // Simulated restart: brand-new handler, same durable adapter.
  const second = durableHandler(adapter, clock);
  const retry = await call(second, "POST", "/v1/queues/inbox/messages", "e", {
    payload: "ciphertext-1",
    idempotencyKey: "op-1",
  });
  assert.equal(retry.status, 200);
  assert.equal(retry.json.deduplicated, true);
  assert.equal(retry.json.id, enqueued.json.id);

  const polled = await call(second, "POST", "/v1/queues/inbox/poll", "p", {
    maxBatch: 10,
  });
  assert.equal(polled.json.messages.length, 1);
  const acked = await call(second, "POST", "/v1/queues/inbox/ack", "a", {
    ids: [enqueued.json.id],
  });
  assert.deepEqual(acked.json.acked, [enqueued.json.id]);

  const third = durableHandler(adapter, clock);
  const afterAck = await call(third, "POST", "/v1/queues/inbox/poll", "p", {});
  assert.equal(afterAck.json.messages.length, 0, "ack was durable across restart");
  const stats = await call(third, "GET", "/v1/queues/inbox/stats", "adm");
  assert.equal(stats.json.stats.total, 0);
});

test("restart recovery: in-flight visibility and deliveries survive", async () => {
  const adapter = new InMemoryDurableStoreAdapter();
  const clock = new ManualClock(0);

  const first = durableHandler(adapter, clock);
  await call(first, "POST", "/v1/queues/q/messages", "e", { payload: "work" });
  const polled = await call(first, "POST", "/v1/queues/q/poll", "p", {});
  assert.equal(polled.json.messages[0].deliveries, 1);

  const restarted = durableHandler(adapter, clock);
  const hidden = await call(restarted, "POST", "/v1/queues/q/poll", "p", {});
  assert.equal(hidden.json.messages.length, 0, "still in-flight after restart");

  clock.advance(31_000);
  const redelivered = await call(restarted, "POST", "/v1/queues/q/poll", "p", {});
  assert.equal(redelivered.json.messages.length, 1);
  assert.equal(redelivered.json.messages[0].deliveries, 2);
});

test("CAS conflict during wiring retries and stores exactly once", async () => {
  const adapter = new FlakyAdapter();
  adapter.conflictsLeft = 2;
  const handler = durableHandler(adapter, new ManualClock(0), 8);

  const enqueued = await call(handler, "POST", "/v1/queues/q/messages", "e", {
    payload: "once",
    idempotencyKey: "op-x",
  });
  assert.equal(enqueued.status, 201);
  assert.equal(adapter.casCalls, 3, "two conflicts, then the winning commit");

  const restarted = durableHandler(adapter, new ManualClock(0));
  const polled = await call(restarted, "POST", "/v1/queues/q/poll", "p", {});
  assert.equal(polled.json.messages.length, 1, "discarded attempts stored nothing");
  assert.equal(polled.json.messages[0].seq, 1);
});

test("exhausted CAS retries answer 409 and accept nothing", async () => {
  const adapter = new FlakyAdapter();
  adapter.conflictsLeft = 99;
  const handler = durableHandler(adapter, new ManualClock(0), 3);

  const rejected = await call(handler, "POST", "/v1/queues/q/messages", "e", {
    payload: "never",
  });
  assert.equal(rejected.status, 409);
  assert.equal(rejected.json.error.code, "STORE_CONFLICT");
  assert.equal(rejected.json.error.retryable, true);
  assert.equal(await adapter.load(), null, "nothing was committed");

  adapter.conflictsLeft = 0;
  const polled = await call(handler, "POST", "/v1/queues/q/poll", "p", {});
  assert.equal(polled.json.messages.length, 0);
});

test("adapter outage answers 503, stores nothing, retry succeeds once", async () => {
  const adapter = new FlakyAdapter();
  const clock = new ManualClock(0);
  const handler = durableHandler(adapter, clock);

  adapter.failSaves = true;
  const rejected = await call(handler, "POST", "/v1/queues/q/messages", "e", {
    payload: "later",
    idempotencyKey: "op-later",
  });
  assert.equal(rejected.status, 503);
  assert.equal(rejected.json.error.code, "STORE_UNAVAILABLE");
  assert.equal(await adapter.load(), null);

  adapter.failSaves = false;
  const accepted = await call(handler, "POST", "/v1/queues/q/messages", "e", {
    payload: "later",
    idempotencyKey: "op-later",
  });
  assert.equal(accepted.status, 201);
  const polled = await call(handler, "POST", "/v1/queues/q/poll", "p", {});
  assert.equal(polled.json.messages.length, 1);
});

test("failed ack commit keeps the message; committed ack removes it", async () => {
  const adapter = new FlakyAdapter();
  const clock = new ManualClock(0);
  const handler = durableHandler(adapter, clock);

  const enqueued = await call(handler, "POST", "/v1/queues/q/messages", "e", {
    payload: "keep-me",
  });
  await call(handler, "POST", "/v1/queues/q/poll", "p", {});

  adapter.failSaves = true;
  const rejectedAck = await call(handler, "POST", "/v1/queues/q/ack", "a", {
    ids: [enqueued.json.id],
  });
  assert.equal(rejectedAck.status, 503);

  adapter.failSaves = false;
  clock.advance(31_000);
  const restarted = durableHandler(adapter, clock);
  const redelivered = await call(restarted, "POST", "/v1/queues/q/poll", "p", {});
  assert.equal(redelivered.json.messages.length, 1, "uncommitted ack did not delete");

  const acked = await call(restarted, "POST", "/v1/queues/q/ack", "a", {
    ids: [enqueued.json.id],
  });
  assert.equal(acked.status, 200);
  const afterRestart = durableHandler(adapter, clock);
  const empty = await call(afterRestart, "POST", "/v1/queues/q/poll", "p", {});
  assert.equal(empty.json.messages.length, 0);
});

test("concurrent durable enqueues across two handlers lose nothing", async () => {
  const adapter = new InMemoryDurableStoreAdapter();
  const clock = new ManualClock(0);
  const a = durableHandler(adapter, clock, 64);
  const b = durableHandler(adapter, clock, 64);

  const responses = await Promise.all(
    Array.from({ length: 20 }, (_, i) =>
      call(i % 2 === 0 ? a : b, "POST", "/v1/queues/shared/messages", "e", {
        payload: `m-${i}`,
        idempotencyKey: `op-${i}`,
      }),
    ),
  );
  assert.ok(responses.every((response) => response.status === 201));
  assert.deepEqual(
    responses.map((response) => response.json.seq).sort((x, y) => x - y),
    Array.from({ length: 20 }, (_, i) => i + 1),
  );

  const restarted = durableHandler(adapter, clock);
  const stats = await call(restarted, "GET", "/v1/queues/shared/stats", "adm");
  assert.equal(stats.json.stats.total, 20);
});

test("unauthorized and malformed requests never commit a version", async () => {
  const adapter = new InMemoryDurableStoreAdapter();
  const handler = durableHandler(adapter, new ManualClock(0));

  const denied = await call(handler, "POST", "/v1/queues/q/messages", "wrong", {
    payload: "x",
  });
  assert.equal(denied.status, 401);
  const malformed = await handler.fetch(
    new Request("https://relay.invalid/v1/queues/q/messages", {
      method: "POST",
      headers: { authorization: "Bearer e", "content-type": "application/json" },
      body: "{not json",
    }),
    {},
    ctx,
  );
  assert.equal(malformed.status, 400);
  const invalid = await call(handler, "POST", "/v1/queues/q/messages", "e", {
    payload: "",
  });
  assert.equal(invalid.status, 400);
  assert.equal(await adapter.load(), null, "no version bump for rejected requests");
});

test("handler wiring requires exactly one of queue / durable", () => {
  assert.throws(
    () => createRelayHandler({ tokenChecker: tokens }),
    /exactly one of queue \/ durable/,
  );
  assert.throws(
    () =>
      createRelayHandler({
        queue: new StoredQueue(),
        durable: { adapter: new InMemoryDurableStoreAdapter() },
        tokenChecker: tokens,
      }),
    /exactly one of queue \/ durable/,
  );
});
