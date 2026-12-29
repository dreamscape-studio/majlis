import assert from "node:assert/strict";
import { test } from "node:test";

import { createRelayHandler } from "../src/handler.ts";
import type { ExecutionContextLike, RelayHandler } from "../src/handler.ts";
import { StoredQueue } from "../src/queue.ts";
import { StaticTokenChecker } from "../src/token.ts";
import { ManualClock } from "../src/types.ts";
import type { QueueConfig } from "../src/types.ts";

// Test-only tokens, invented for this suite; no real secret is involved.
const TOKENS = {
  enqueue: "test-enqueue-token",
  poll: "test-poll-token",
  ack: "test-ack-token",
  admin: "test-admin-token",
};

function makeHandler(config: Partial<QueueConfig> = {}): {
  handler: RelayHandler;
  clock: ManualClock;
  pending: Promise<unknown>[];
} {
  const clock = new ManualClock(2_000_000);
  let counter = 0;
  const queue = new StoredQueue({
    clock,
    config: { visibilityTimeoutMs: 5_000, ...config },
    idGenerator: { next: () => `msg-${++counter}` },
  });
  const handler = createRelayHandler({
    queue,
    tokenChecker: new StaticTokenChecker(TOKENS),
  });
  return { handler, clock, pending: [] };
}

function ctx(pending: Promise<unknown>[]): ExecutionContextLike {
  return {
    waitUntil(promise: Promise<unknown>): void {
      pending.push(promise);
    },
  };
}

async function call(
  handler: RelayHandler,
  pending: Promise<unknown>[],
  method: string,
  path: string,
  options: { token?: string; body?: unknown; rawBody?: string } = {},
): Promise<{ status: number; json: Record<string, any>; headers: Headers }> {
  const headers: Record<string, string> = { "content-type": "application/json" };
  if (options.token !== undefined) {
    headers.authorization = `Bearer ${options.token}`;
  }
  const request = new Request(`https://relay.example${path}`, {
    method,
    headers,
    body:
      options.rawBody ??
      (options.body === undefined ? undefined : JSON.stringify(options.body)),
  });
  const response = await handler.fetch(request, {}, ctx(pending));
  return { status: response.status, json: (await response.json()) as Record<string, any>, headers: response.headers };
}

test("health is public and reveals only ok", async () => {
  const { handler, pending } = makeHandler();
  const res = await call(handler, pending, "GET", "/health");
  assert.equal(res.status, 200);
  assert.deepEqual(res.json, { ok: true });
});

test("enqueue -> poll -> ack over HTTP shape", async () => {
  const { handler, pending } = makeHandler();
  const enqueued = await call(handler, pending, "POST", "/v1/queues/inbox/messages", {
    token: TOKENS.enqueue,
    body: { payload: "ciphertext", idempotencyKey: "op-1" },
  });
  assert.equal(enqueued.status, 201);
  assert.equal(enqueued.json.contractVersion, "1");
  assert.equal(enqueued.json.deduplicated, false);

  const polled = await call(handler, pending, "POST", "/v1/queues/inbox/poll", {
    token: TOKENS.poll,
    body: { maxBatch: 10 },
  });
  assert.equal(polled.status, 200);
  assert.equal(polled.json.messages.length, 1);
  assert.equal(polled.json.messages[0].payload, "ciphertext");

  const acked = await call(handler, pending, "POST", "/v1/queues/inbox/ack", {
    token: TOKENS.ack,
    body: { ids: [enqueued.json.id] },
  });
  assert.equal(acked.status, 200);
  assert.deepEqual(acked.json.acked, [enqueued.json.id]);

  const empty = await call(handler, pending, "POST", "/v1/queues/inbox/poll", {
    token: TOKENS.poll,
    body: {},
  });
  assert.equal(empty.json.messages.length, 0);
  await Promise.all(pending);
});

test("duplicate enqueue returns 200 with deduplicated=true", async () => {
  const { handler, pending } = makeHandler();
  const body = { payload: "ciphertext", idempotencyKey: "op-dup" };
  const first = await call(handler, pending, "POST", "/v1/queues/inbox/messages", {
    token: TOKENS.enqueue,
    body,
  });
  const second = await call(handler, pending, "POST", "/v1/queues/inbox/messages", {
    token: TOKENS.enqueue,
    body,
  });
  assert.equal(first.status, 201);
  assert.equal(second.status, 200);
  assert.equal(second.json.deduplicated, true);
  assert.equal(second.json.id, first.json.id);
});

test("batch enqueue and batch poll limits over HTTP shape", async () => {
  const { handler, pending } = makeHandler({ maxBatchSize: 2 });
  const batch = await call(handler, pending, "POST", "/v1/queues/inbox/messages/batch", {
    token: TOKENS.enqueue,
    body: { messages: [{ payload: "a" }, { payload: "b" }] },
  });
  assert.equal(batch.status, 201);
  assert.equal(batch.json.results.length, 2);

  const tooBig = await call(handler, pending, "POST", "/v1/queues/inbox/messages/batch", {
    token: TOKENS.enqueue,
    body: { messages: [{ payload: "1" }, { payload: "2" }, { payload: "3" }] },
  });
  assert.equal(tooBig.status, 413);
  assert.equal(tooBig.json.error.code, "BATCH_TOO_LARGE");

  const polled = await call(handler, pending, "POST", "/v1/queues/inbox/poll", {
    token: TOKENS.poll,
    body: { maxBatch: 50 },
  });
  assert.equal(polled.json.messages.length, 2);
});

test("missing, wrong, and wrong-scope tokens are unauthorized", async () => {
  const { handler, pending } = makeHandler();
  const noToken = await call(handler, pending, "POST", "/v1/queues/inbox/poll", { body: {} });
  assert.equal(noToken.status, 401);
  assert.equal(noToken.json.error.code, "UNAUTHORIZED");

  const wrong = await call(handler, pending, "POST", "/v1/queues/inbox/poll", {
    token: "not-the-token",
    body: {},
  });
  assert.equal(wrong.status, 401);

  // The enqueue token does not grant poll (separately scoped keys).
  const wrongScope = await call(handler, pending, "POST", "/v1/queues/inbox/poll", {
    token: TOKENS.enqueue,
    body: {},
  });
  assert.equal(wrongScope.status, 401);

  // Stats needs the admin token, not the poll token.
  const statsDenied = await call(handler, pending, "GET", "/v1/queues/inbox/stats", {
    token: TOKENS.poll,
  });
  assert.equal(statsDenied.status, 401);
  const stats = await call(handler, pending, "GET", "/v1/queues/inbox/stats", {
    token: TOKENS.admin,
  });
  assert.equal(stats.status, 200);
  assert.equal(stats.json.stats.total, 0);
});

test("malformed JSON and malformed payloads are classified 400s", async () => {
  const { handler, pending } = makeHandler();
  const malformed = await call(handler, pending, "POST", "/v1/queues/inbox/messages", {
    token: TOKENS.enqueue,
    rawBody: "{not json",
  });
  assert.equal(malformed.status, 400);
  assert.equal(malformed.json.error.code, "MALFORMED_JSON");

  const noPayload = await call(handler, pending, "POST", "/v1/queues/inbox/messages", {
    token: TOKENS.enqueue,
    body: { idempotencyKey: "op-x" },
  });
  assert.equal(noPayload.status, 400);
  assert.equal(noPayload.json.error.code, "INVALID_PAYLOAD");

  const arrayBody = await call(handler, pending, "POST", "/v1/queues/inbox/messages", {
    token: TOKENS.enqueue,
    rawBody: "[1,2,3]",
  });
  assert.equal(arrayBody.status, 400);
});

test("queue cap returns 429 with retry-after; oversized payload returns 413", async () => {
  const { handler, pending } = makeHandler({ maxMessagesPerQueue: 1, maxPayloadBytes: 8 });
  const ok = await call(handler, pending, "POST", "/v1/queues/inbox/messages", {
    token: TOKENS.enqueue,
    body: { payload: "12345678" },
  });
  assert.equal(ok.status, 201);

  const full = await call(handler, pending, "POST", "/v1/queues/inbox/messages", {
    token: TOKENS.enqueue,
    body: { payload: "x" },
  });
  assert.equal(full.status, 429);
  assert.equal(full.json.error.code, "QUEUE_FULL");
  assert.equal(full.json.error.retryable, true);
  assert.equal(full.headers.get("retry-after"), "1");

  const tooLarge = await call(handler, pending, "POST", "/v1/queues/other/messages", {
    token: TOKENS.enqueue,
    body: { payload: "123456789" },
  });
  assert.equal(tooLarge.status, 413);
  assert.equal(tooLarge.json.error.code, "PAYLOAD_TOO_LARGE");
});

test("expiry and redelivery are visible through the handler", async () => {
  const { handler, clock, pending } = makeHandler();
  await call(handler, pending, "POST", "/v1/queues/inbox/messages", {
    token: TOKENS.enqueue,
    body: { payload: "will-expire", ttlMs: 3_000 },
  });
  await call(handler, pending, "POST", "/v1/queues/inbox/messages", {
    token: TOKENS.enqueue,
    body: { payload: "will-redeliver", ttlMs: 60_000 },
  });
  const first = await call(handler, pending, "POST", "/v1/queues/inbox/poll", {
    token: TOKENS.poll,
    body: {},
  });
  assert.equal(first.json.messages.length, 2);

  // Past the first TTL and the visibility timeout: one dropped, one back.
  clock.advance(5_000);
  const second = await call(handler, pending, "POST", "/v1/queues/inbox/poll", {
    token: TOKENS.poll,
    body: {},
  });
  assert.equal(second.json.expiredDropped, 1);
  assert.deepEqual(
    second.json.messages.map((m: any) => m.payload),
    ["will-redeliver"],
  );
  assert.equal(second.json.messages[0].deliveries, 2);
  await Promise.all(pending);
});

test("unknown routes and wrong methods are classified", async () => {
  const { handler, pending } = makeHandler();
  const notFound = await call(handler, pending, "GET", "/v1/nope", { token: TOKENS.admin });
  assert.equal(notFound.status, 404);
  assert.equal(notFound.json.error.code, "NOT_FOUND");

  const wrongMethod = await call(handler, pending, "GET", "/v1/queues/inbox/poll", {
    token: TOKENS.poll,
  });
  assert.equal(wrongMethod.status, 405);
  assert.equal(wrongMethod.json.error.code, "METHOD_NOT_ALLOWED");
});
