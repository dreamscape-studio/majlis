// I-09 slice 6: handler + locked file-store integration across real
// child processes — concurrent handler writers in separate processes,
// lock-timeout surfacing as 503 through the handler, and kill/restart
// recovery of poll/ack state. Proves local-file semantics only; a real
// provider, power loss, and network filesystems stay NOT TESTED.
import assert from "node:assert/strict";
import { execFile } from "node:child_process";
import { mkdir, readFile, readdir, rm, writeFile } from "node:fs/promises";
import { mkdtemp } from "node:fs/promises";
import { tmpdir } from "node:os";
import { dirname, join } from "node:path";
import test from "node:test";
import type { TestContext } from "node:test";

import { FileDurableStoreAdapter } from "../src/file-store.ts";
import type { FileDurableStoreAdapterOptions } from "../src/file-store.ts";
import { createRelayHandler } from "../src/handler.ts";
import type { RelayHandler } from "../src/handler.ts";
import { StaticTokenChecker } from "../src/token.ts";

const TOKENS = { enqueue: "enq", poll: "pol", ack: "ack", admin: "adm" };
const ctx = { waitUntil: () => undefined };

async function tempStore(t: TestContext): Promise<string> {
  const dir = await mkdtemp(join(tmpdir(), "relay-handler-file-"));
  t.after(async () => {
    await rm(dir, { recursive: true, force: true });
  });
  return join(dir, "nested", "store.json");
}

function makeHandler(
  path: string,
  lockOptions: FileDurableStoreAdapterOptions = {},
  visibilityTimeoutMs = 30_000,
): RelayHandler {
  return createRelayHandler({
    durable: {
      adapter: new FileDurableStoreAdapter(path, lockOptions),
      queueOptions: { config: { visibilityTimeoutMs } },
      maxAttempts: 64,
    },
    tokenChecker: new StaticTokenChecker(TOKENS),
  });
}

interface HandlerReply {
  status: number;
  body: Record<string, unknown>;
}

async function post(
  handler: RelayHandler,
  route: string,
  token: string,
  body: unknown,
): Promise<HandlerReply> {
  const response = await handler.fetch(
    new Request(`http://relay.test${route}`, {
      method: "POST",
      headers: { authorization: `Bearer ${token}`, "content-type": "application/json" },
      body: typeof body === "string" ? body : JSON.stringify(body),
    }),
    {},
    ctx,
  );
  return { status: response.status, body: (await response.json()) as Record<string, unknown> };
}

function messagesOf(reply: HandlerReply): Array<Record<string, unknown>> {
  return reply.body.messages as Array<Record<string, unknown>>;
}

interface ChildExit {
  code: number | null;
  signal: string | null;
  stdout: string;
  stderr: string;
}

function runChild(script: string): Promise<ChildExit> {
  return new Promise((resolvePromise) => {
    execFile(
      process.execPath,
      ["--input-type=module", "-e", script],
      { timeout: 60_000 },
      (error, stdout, stderr) => {
        const err = error as (Error & { code?: number | null; signal?: string | null }) | null;
        resolvePromise({
          code: err === null ? 0 : (err.code ?? null),
          signal: err?.signal ?? null,
          stdout,
          stderr,
        });
      },
    );
  });
}

/**
 * Child-process handler preamble: a real handler over the locked file
 * store at `path`, with a `call(route, token, body)` helper returning
 * { status, body }. Tokens and visibility match the parent helpers.
 */
function childPreamble(path: string, visibilityTimeoutMs = 30_000): string {
  const handlerUrl = new URL("../src/handler.ts", import.meta.url).href;
  const fileStoreUrl = new URL("../src/file-store.ts", import.meta.url).href;
  const tokenUrl = new URL("../src/token.ts", import.meta.url).href;
  return [
    `import { createRelayHandler } from ${JSON.stringify(handlerUrl)};`,
    `import { FileDurableStoreAdapter } from ${JSON.stringify(fileStoreUrl)};`,
    `import { StaticTokenChecker } from ${JSON.stringify(tokenUrl)};`,
    `const handler = createRelayHandler({`,
    `  durable: {`,
    `    adapter: new FileDurableStoreAdapter(${JSON.stringify(path)}, { lockTimeoutMs: 20000 }),`,
    `    queueOptions: { config: { visibilityTimeoutMs: ${visibilityTimeoutMs} } },`,
    `    maxAttempts: 64,`,
    `  },`,
    `  tokenChecker: new StaticTokenChecker(${JSON.stringify(TOKENS)}),`,
    `});`,
    `async function call(route, token, body) {`,
    `  const response = await handler.fetch(`,
    `    new Request("http://relay.test" + route, {`,
    `      method: "POST",`,
    `      headers: { authorization: "Bearer " + token, "content-type": "application/json" },`,
    `      body: JSON.stringify(body),`,
    `    }), {}, { waitUntil: () => undefined });`,
    `  return { status: response.status, body: await response.json() };`,
    `}`,
  ].join("\n");
}

test("handler+file: writers in 4 child processes lose nothing (20 enqueues)", async (t) => {
  const path = await tempStore(t);
  const runWriter = (child: number): Promise<ChildExit> =>
    runChild(
      [
        childPreamble(path),
        `for (let i = 0; i < 5; i += 1) {`,
        `  const reply = await call("/v1/queues/inbox/messages", "enq",`,
        `    { payload: "c${child}-" + i, idempotencyKey: "op-c${child}-" + i });`,
        `  if (reply.status !== 201) { console.error(JSON.stringify(reply)); process.exit(3); }`,
        `}`,
      ].join("\n"),
    );
  const exits = await Promise.all([0, 1, 2, 3].map(runWriter));
  for (const exit of exits) {
    assert.equal(exit.code, 0, exit.stderr);
  }

  // Exactly one committed version per accepted enqueue, no lock left.
  const adapter = new FileDurableStoreAdapter(path);
  assert.equal((await adapter.load())?.version, 20);
  assert.deepEqual(await readdir(dirname(path)), ["store.json"]);

  const handler = makeHandler(path);
  const polled = await post(handler, "/v1/queues/inbox/poll", "pol", { maxBatch: 50 });
  assert.equal(polled.status, 200);
  const payloads = messagesOf(polled).map((m) => m.payload as string).sort();
  const expected = [0, 1, 2, 3]
    .flatMap((child) => [0, 1, 2, 3, 4].map((i) => `c${child}-${i}`))
    .sort();
  assert.deepEqual(payloads, expected);

  const ids = messagesOf(polled).map((m) => m.id as string);
  const acked = await post(handler, "/v1/queues/inbox/ack", "ack", { ids });
  assert.equal(acked.status, 200);
  assert.deepEqual((acked.body.acked as string[]).sort(), [...ids].sort());
  assert.deepEqual(acked.body.missing, []);
  const empty = await post(handler, "/v1/queues/inbox/poll", "pol", { maxBatch: 50 });
  assert.deepEqual(messagesOf(empty), []);
});

test("handler+file: two child processes polling concurrently ack each message once", async (t) => {
  const path = await tempStore(t);
  const handler = makeHandler(path);
  for (let i = 0; i < 10; i += 1) {
    const reply = await post(handler, "/v1/queues/inbox/messages", "enq", {
      payload: `m-${i}`,
      idempotencyKey: `op-${i}`,
    });
    assert.equal(reply.status, 201);
  }

  // Both children poll the whole queue and ack whatever they received.
  // The lock + CAS retry must serialize the polls, so the second poll
  // sees the first poll's in-flight messages and cannot double-deliver.
  const pollAckChild = (): Promise<ChildExit> =>
    runChild(
      [
        childPreamble(path),
        `const polled = await call("/v1/queues/inbox/poll", "pol", { maxBatch: 10 });`,
        `if (polled.status !== 200) { console.error(JSON.stringify(polled)); process.exit(3); }`,
        `const ids = polled.body.messages.map((m) => m.id);`,
        // ack requires 1-50 ids, so a child that polled nothing skips it.
        `let ackedCount = 0; let missingCount = 0;`,
        `if (ids.length > 0) {`,
        `  const acked = await call("/v1/queues/inbox/ack", "ack", { ids });`,
        `  if (acked.status !== 200) { console.error(JSON.stringify(acked)); process.exit(4); }`,
        `  ackedCount = acked.body.acked.length; missingCount = acked.body.missing.length;`,
        `}`,
        `console.log(JSON.stringify({ polled: ids.length, acked: ackedCount, missing: missingCount }));`,
      ].join("\n"),
    );
  const exits = await Promise.all([pollAckChild(), pollAckChild()]);
  let totalPolled = 0;
  let totalAcked = 0;
  for (const exit of exits) {
    assert.equal(exit.code, 0, exit.stderr);
    const report = JSON.parse(exit.stdout.trim()) as {
      polled: number;
      acked: number;
      missing: number;
    };
    assert.equal(report.missing, 0);
    totalPolled += report.polled;
    totalAcked += report.acked;
  }
  assert.equal(totalPolled, 10);
  assert.equal(totalAcked, 10);

  const stats = await handler.fetch(
    new Request("http://relay.test/v1/queues/inbox/stats", {
      headers: { authorization: "Bearer adm" },
    }),
    {},
    ctx,
  );
  assert.equal(stats.status, 200);
  const statsBody = (await stats.json()) as { stats: { total: number } };
  assert.equal(statsBody.stats.total, 0);
});

test("handler+file: lock timeout is a classified 503, stores nothing, retry then succeeds", async (t) => {
  const path = await tempStore(t);
  await mkdir(dirname(path), { recursive: true });
  const planted = JSON.stringify({ pid: 999_999, token: "planted", acquiredAt: Date.now() });
  await writeFile(`${path}.lock`, planted, "utf8");

  const blocked = makeHandler(path, { lockTimeoutMs: 200, lockStaleMs: 30_000, lockRetryMs: 10 });
  const refused = await post(blocked, "/v1/queues/inbox/messages", "enq", {
    payload: "held",
    idempotencyKey: "op-held",
  });
  assert.equal(refused.status, 503);
  assert.deepEqual(refused.body.error, {
    code: "STORE_UNAVAILABLE",
    message: "durable store unavailable; nothing was accepted",
    retryable: true,
  });
  // Nothing was accepted and the holder's lock was not touched.
  assert.equal(await new FileDurableStoreAdapter(path).load(), null);
  assert.equal(await readFile(`${path}.lock`, "utf8"), planted);

  // Auth and body parsing run before the transaction: a rejected
  // request answers 401/400 immediately instead of waiting on the lock.
  const unauthorized = await post(blocked, "/v1/queues/inbox/messages", "wrong", {
    payload: "held",
  });
  assert.equal(unauthorized.status, 401);
  const malformed = await post(blocked, "/v1/queues/inbox/messages", "enq", "{not json");
  assert.equal(malformed.status, 400);
  assert.equal(await new FileDurableStoreAdapter(path).load(), null);

  // Once the holder releases, the same idempotent retry is accepted
  // exactly once; a second retry deduplicates.
  await rm(`${path}.lock`);
  const handler = makeHandler(path);
  const accepted = await post(handler, "/v1/queues/inbox/messages", "enq", {
    payload: "held",
    idempotencyKey: "op-held",
  });
  assert.equal(accepted.status, 201);
  const duplicate = await post(handler, "/v1/queues/inbox/messages", "enq", {
    payload: "held",
    idempotencyKey: "op-held",
  });
  assert.equal(duplicate.status, 200);
  assert.equal(duplicate.body.deduplicated, true);
  assert.equal(duplicate.body.id, accepted.body.id);
});

test("handler+file: kill after poll, restart redelivers un-acked and keeps acked deleted", async (t) => {
  const path = await tempStore(t);
  // Child enqueues two, polls both (in-flight), then is SIGKILLed
  // before any ack — the crashed-consumer case.
  const exit = await runChild(
    [
      childPreamble(path, 100),
      `for (const payload of ["one", "two"]) {`,
      `  const reply = await call("/v1/queues/inbox/messages", "enq",`,
      `    { payload, idempotencyKey: "op-" + payload });`,
      `  if (reply.status !== 201) { console.error(JSON.stringify(reply)); process.exit(3); }`,
      `}`,
      `const polled = await call("/v1/queues/inbox/poll", "pol", { maxBatch: 10 });`,
      `if (polled.status !== 200 || polled.body.messages.length !== 2) {`,
      `  console.error(JSON.stringify(polled)); process.exit(4);`,
      `}`,
      `process.kill(process.pid, "SIGKILL");`,
    ].join("\n"),
  );
  assert.equal(exit.signal, "SIGKILL", exit.stderr);

  // Restarted handler over the same file: after the visibility window
  // both messages redeliver with deliveries incremented, and the
  // idempotency memory survived the kill.
  await new Promise((resolvePromise) => setTimeout(resolvePromise, 200));
  const restarted = makeHandler(path, {}, 100);
  const retry = await post(restarted, "/v1/queues/inbox/messages", "enq", {
    payload: "one",
    idempotencyKey: "op-one",
  });
  assert.equal(retry.status, 200);
  assert.equal(retry.body.deduplicated, true);

  const redelivered = await post(restarted, "/v1/queues/inbox/poll", "pol", { maxBatch: 10 });
  assert.equal(redelivered.status, 200);
  assert.deepEqual(
    messagesOf(redelivered).map((m) => [m.payload, m.deliveries]),
    [
      ["one", 2],
      ["two", 2],
    ],
  );

  // Ack one, restart again: only the un-acked message comes back.
  const firstId = messagesOf(redelivered)[0].id as string;
  const acked = await post(restarted, "/v1/queues/inbox/ack", "ack", { ids: [firstId] });
  assert.deepEqual(acked.body.acked, [firstId]);

  await new Promise((resolvePromise) => setTimeout(resolvePromise, 200));
  const restartedAgain = makeHandler(path, {}, 100);
  const remaining = await post(restartedAgain, "/v1/queues/inbox/poll", "pol", { maxBatch: 10 });
  assert.deepEqual(
    messagesOf(remaining).map((m) => [m.payload, m.deliveries]),
    [["two", 3]],
  );
  const lastId = messagesOf(remaining)[0].id as string;
  await post(restartedAgain, "/v1/queues/inbox/ack", "ack", { ids: [lastId] });
  const empty = await post(restartedAgain, "/v1/queues/inbox/poll", "pol", { maxBatch: 10 });
  assert.deepEqual(messagesOf(empty), []);
  assert.deepEqual(await readdir(dirname(path)), ["store.json"]);
});

test("handler+file: lock holder killed mid-hold blocks as 503, then stale recovery serves", async (t) => {
  const path = await tempStore(t);
  await mkdir(dirname(path), { recursive: true });
  // Child plants a lock in the adapter's format and is SIGKILLed
  // without releasing it — the crashed-holder case, via the handler.
  const exit = await runChild(
    [
      `import { writeFileSync } from "node:fs";`,
      `writeFileSync(${JSON.stringify(`${path}.lock`)},`,
      `  JSON.stringify({ pid: process.pid, token: "child", acquiredAt: Date.now() }));`,
      `process.kill(process.pid, "SIGKILL");`,
    ].join("\n"),
  );
  assert.equal(exit.signal, "SIGKILL", exit.stderr);

  // Fresh lock: the handler fails safe with 503 instead of breaking it.
  const impatient = makeHandler(path, { lockTimeoutMs: 200, lockStaleMs: 60_000, lockRetryMs: 10 });
  const refused = await post(impatient, "/v1/queues/inbox/messages", "enq", {
    payload: "after-crash",
    idempotencyKey: "op-after-crash",
  });
  assert.equal(refused.status, 503);
  assert.equal((refused.body.error as Record<string, unknown>).code, "STORE_UNAVAILABLE");
  assert.equal(await new FileDurableStoreAdapter(path).load(), null);

  // After the stale window the same handler shape recovers and serves
  // enqueue + poll + ack end to end.
  await new Promise((resolvePromise) => setTimeout(resolvePromise, 400));
  const patient = makeHandler(path, { lockTimeoutMs: 5_000, lockStaleMs: 300, lockRetryMs: 10 });
  const accepted = await post(patient, "/v1/queues/inbox/messages", "enq", {
    payload: "after-crash",
    idempotencyKey: "op-after-crash",
  });
  assert.equal(accepted.status, 201);
  const polled = await post(patient, "/v1/queues/inbox/poll", "pol", { maxBatch: 10 });
  assert.deepEqual(
    messagesOf(polled).map((m) => m.payload),
    ["after-crash"],
  );
  const acked = await post(patient, "/v1/queues/inbox/ack", "ack", {
    ids: [messagesOf(polled)[0].id as string],
  });
  assert.equal(acked.status, 200);
  assert.deepEqual(await readdir(dirname(path)), ["store.json"]);
});
