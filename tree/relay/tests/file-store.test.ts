// I-09 slice 4: local file-backed durable store adapter — atomic write,
// restart recovery (new instance, and a child process killed after its
// commit), and corruption handling. Proves local-file semantics only;
// multi-process writers, power loss, and any real provider stay
// NOT TESTED.
import assert from "node:assert/strict";
import { execFile } from "node:child_process";
import { mkdtemp, readFile, readdir, rm, writeFile } from "node:fs/promises";
import { tmpdir } from "node:os";
import { join } from "node:path";
import test from "node:test";
import { fileURLToPath } from "node:url";

import { StoreConflictError, transactDurable } from "../src/durable-store.ts";
import { FileDurableStoreAdapter, StoreCorruptionError } from "../src/file-store.ts";
import { createRelayHandler } from "../src/handler.ts";
import { StaticTokenChecker } from "../src/token.ts";
import { ManualClock } from "../src/types.ts";

async function tempStore(t: { after: (fn: () => Promise<void>) => void }): Promise<string> {
  const dir = await mkdtemp(join(tmpdir(), "relay-file-store-"));
  t.after(async () => {
    await rm(dir, { recursive: true, force: true });
  });
  return join(dir, "nested", "store.json");
}

test("file adapter: empty load is null, CAS creates version 1 and increments on disk", async (t) => {
  const path = await tempStore(t);
  const adapter = new FileDurableStoreAdapter(path, { clock: new ManualClock(1_000) });
  assert.equal(await adapter.load(), null);

  const first = await adapter.compareAndSwap(null, '{"winner":1}');
  assert.equal(first.version, 1);
  assert.equal(first.updatedAt, 1_000);

  const second = await adapter.compareAndSwap(1, '{"winner":2}');
  assert.equal(second.version, 2);

  const onDisk = JSON.parse(await readFile(path, "utf8")) as Record<string, unknown>;
  assert.equal(onDisk.version, 2);
  assert.equal(onDisk.snapshotJson, '{"winner":2}');
  assert.equal(typeof onDisk.sha256, "string");
  // No temp files are left behind by a completed write.
  assert.deepEqual(await readdir(join(path, "..")), ["store.json"]);
});

test("file adapter: stale writer conflicts and the file is unchanged", async (t) => {
  const path = await tempStore(t);
  const adapter = new FileDurableStoreAdapter(path);
  await adapter.compareAndSwap(null, '{"winner":true}');
  const before = await readFile(path, "utf8");

  await assert.rejects(
    adapter.compareAndSwap(null, '{"loser":true}'),
    (error: unknown) =>
      error instanceof StoreConflictError &&
      error.expectedVersion === null &&
      error.actualVersion === 1,
  );
  await assert.rejects(adapter.compareAndSwap(7, '{"loser":true}'), StoreConflictError);
  assert.equal(await readFile(path, "utf8"), before);
});

test("file adapter: invalid snapshot, version, or path is a classified 400", async (t) => {
  const path = await tempStore(t);
  const adapter = new FileDurableStoreAdapter(path);
  await assert.rejects(adapter.compareAndSwap(null, ""), /non-empty/);
  await assert.rejects(adapter.compareAndSwap(null, "not json"), /valid JSON/);
  await assert.rejects(adapter.compareAndSwap(0, "{}"), /positive integer/);
  assert.throws(() => new FileDurableStoreAdapter("  "), /non-empty/);
  assert.equal(await adapter.load(), null);
});

test("file adapter: restart recovery — a new instance reloads queue, dedupe, and seq", async (t) => {
  const path = await tempStore(t);
  const clock = new ManualClock(5_000);

  const first = new FileDurableStoreAdapter(path, { clock });
  await transactDurable(first, (queue) => {
    queue.enqueue("inbox", { payload: "one", idempotencyKey: "op-1" });
    queue.enqueue("inbox", { payload: "two" });
  });

  // Simulated process restart: brand-new adapter instance, same file.
  const restarted = new FileDurableStoreAdapter(path, { clock });
  const { result } = await transactDurable(restarted, (queue) => {
    const retry = queue.enqueue("inbox", { payload: "one", idempotencyKey: "op-1" });
    const third = queue.enqueue("inbox", { payload: "three" });
    return { deduplicated: retry.deduplicated, thirdSeq: third.message.seq };
  });
  assert.equal(result.deduplicated, true);
  assert.equal(result.thirdSeq, 3);
  assert.equal((await restarted.load())?.version, 2);
});

test("file adapter: handler over the file store recovers after a simulated restart", async (t) => {
  const path = await tempStore(t);
  const tokenChecker = new StaticTokenChecker({
    enqueue: "enq",
    poll: "pol",
    ack: "ack",
    admin: "adm",
  });
  const makeHandler = () =>
    createRelayHandler({
      durable: { adapter: new FileDurableStoreAdapter(path) },
      tokenChecker,
    });
  const post = (handler: ReturnType<typeof makeHandler>, route: string, token: string, body: unknown) =>
    handler.fetch(
      new Request(`http://relay.test${route}`, {
        method: "POST",
        headers: { authorization: `Bearer ${token}`, "content-type": "application/json" },
        body: JSON.stringify(body),
      }),
      {},
      { waitUntil: () => undefined },
    );

  const before = makeHandler();
  const enqueued = await post(before, "/v1/queues/inbox/messages", "enq", {
    payload: "survives",
    idempotencyKey: "op-9",
  });
  assert.equal(enqueued.status, 201);

  const after = makeHandler();
  const polled = await post(after, "/v1/queues/inbox/poll", "pol", { maxBatch: 10 });
  assert.equal(polled.status, 200);
  const body = (await polled.json()) as { messages: Array<{ payload: string }> };
  assert.deepEqual(
    body.messages.map((m) => m.payload),
    ["survives"],
  );
});

test("file adapter: 20 concurrent writers via two instances lose nothing", async (t) => {
  const path = await tempStore(t);
  const adapters = [new FileDurableStoreAdapter(path), new FileDurableStoreAdapter(path)];
  await Promise.all(
    Array.from({ length: 20 }, (_, i) =>
      transactDurable(
        adapters[i % 2],
        (queue) => {
          queue.enqueue("inbox", { payload: `m-${i}`, idempotencyKey: `op-${i}` });
        },
        { maxAttempts: 64 },
      ),
    ),
  );
  const loaded = await adapters[0].load();
  assert.equal(loaded?.version, 20);
  const { result: stats } = await transactDurable(adapters[1], (queue) => queue.stats("inbox"));
  assert.equal(stats.ready + stats.inFlight, 20);
});

test("file adapter: corrupt files fail loudly and are never overwritten", async (t) => {
  const path = await tempStore(t);
  const adapter = new FileDurableStoreAdapter(path);
  await adapter.compareAndSwap(null, '{"good":true}');
  const good = await readFile(path, "utf8");

  const corruptions: Array<[string, string]> = [
    ["truncated JSON", good.slice(0, Math.floor(good.length / 2))],
    ["empty file", ""],
    ["not an envelope", '{"version":1}'],
    [
      "tampered snapshot (checksum mismatch)",
      good.replace('\\"good\\":true', '\\"good\\":false'),
    ],
    ["bad version", good.replace('"version":1', '"version":"one"')],
  ];
  for (const [label, content] of corruptions) {
    await writeFile(path, content, "utf8");
    await assert.rejects(adapter.load(), StoreCorruptionError, label);
    await assert.rejects(adapter.compareAndSwap(1, '{"new":true}'), StoreCorruptionError, label);
    // The corrupt file is left exactly as found for inspection/repair.
    assert.equal(await readFile(path, "utf8"), content, label);
  }
});

test("file adapter: a stray temp file from a crashed write is ignored", async (t) => {
  const path = await tempStore(t);
  const adapter = new FileDurableStoreAdapter(path);
  await adapter.compareAndSwap(null, '{"committed":true}');
  // Simulate a crash after the temp write but before the rename.
  await writeFile(`${path}.tmp-99999-deadbeef`, '{"version":2,"partial"', "utf8");

  const restarted = new FileDurableStoreAdapter(path);
  const loaded = await restarted.load();
  assert.equal(loaded?.version, 1);
  assert.equal(loaded?.snapshotJson, '{"committed":true}');
  const next = await restarted.compareAndSwap(1, '{"committed":2}');
  assert.equal(next.version, 2);
});

test("file adapter: a child process killed after its commit is recovered by the parent", async (t) => {
  const path = await tempStore(t);
  const moduleUrl = new URL("../src/file-store.ts", import.meta.url).href;
  const script = [
    `import { FileDurableStoreAdapter } from ${JSON.stringify(moduleUrl)};`,
    `const adapter = new FileDurableStoreAdapter(${JSON.stringify(path)});`,
    `await adapter.compareAndSwap(null, '{"fromChild":true}');`,
    // Hard kill right after the commit returns: no cleanup, no flush.
    `process.kill(process.pid, "SIGKILL");`,
  ].join("\n");

  const exit = await new Promise<{ code: number | null; signal: string | null }>((resolvePromise) => {
    execFile(
      process.execPath,
      ["--input-type=module", "-e", script],
      { timeout: 30_000 },
      (error) => {
        const err = error as (Error & { code?: number | null; signal?: string | null }) | null;
        resolvePromise({ code: err?.code ?? 0, signal: err?.signal ?? null });
      },
    );
  });
  assert.equal(exit.signal, "SIGKILL");

  const recovered = new FileDurableStoreAdapter(path);
  const loaded = await recovered.load();
  assert.equal(loaded?.version, 1);
  assert.equal(loaded?.snapshotJson, '{"fromChild":true}');
});

test("file adapter: store path is resolved and exposed", async (t) => {
  const path = await tempStore(t);
  const adapter = new FileDurableStoreAdapter(path);
  assert.equal(adapter.path, path);
  assert.equal(fileURLToPath(new URL("../src/file-store.ts", import.meta.url)).endsWith("file-store.ts"), true);
});

// ---- slice 5: cross-process lock -------------------------------------------

import { mkdir, stat, utimes } from "node:fs/promises";
import { dirname } from "node:path";

import { StoreLockTimeoutError } from "../src/file-store.ts";

async function plantLock(path: string, ageMs: number): Promise<string> {
  await mkdir(dirname(path), { recursive: true });
  const content = JSON.stringify({ pid: 999_999, token: "planted", acquiredAt: Date.now() - ageMs });
  await writeFile(`${path}.lock`, content, "utf8");
  const when = new Date(Date.now() - ageMs);
  await utimes(`${path}.lock`, when, when);
  return content;
}

test("file lock: a fresh foreign lock times out classified, stores nothing, lock untouched", async (t) => {
  const path = await tempStore(t);
  const planted = await plantLock(path, 0);
  const adapter = new FileDurableStoreAdapter(path, {
    lockTimeoutMs: 200,
    lockStaleMs: 30_000,
    lockRetryMs: 10,
  });
  await assert.rejects(
    adapter.compareAndSwap(null, '{"blocked":true}'),
    (error: unknown) =>
      error instanceof StoreLockTimeoutError && error.status === 503 && error.retryable === true,
  );
  assert.equal(await adapter.load(), null);
  assert.equal(await readFile(`${path}.lock`, "utf8"), planted);
});

test("file lock: a stale lock is broken and the write proceeds", async (t) => {
  const path = await tempStore(t);
  await plantLock(path, 60_000);
  const adapter = new FileDurableStoreAdapter(path, {
    lockTimeoutMs: 2_000,
    lockStaleMs: 1_000,
    lockRetryMs: 10,
  });
  const written = await adapter.compareAndSwap(null, '{"afterStale":true}');
  assert.equal(written.version, 1);
  // Our lock was released and no stale-aside files remain.
  assert.deepEqual(await readdir(dirname(path)), ["store.json"]);
});

test("file lock: a corrupt but fresh lock is never broken", async (t) => {
  const path = await tempStore(t);
  await mkdir(dirname(path), { recursive: true });
  await writeFile(`${path}.lock`, "not json at all", "utf8");
  const adapter = new FileDurableStoreAdapter(path, {
    lockTimeoutMs: 200,
    lockStaleMs: 30_000,
    lockRetryMs: 10,
  });
  await assert.rejects(adapter.compareAndSwap(null, "{}"), StoreLockTimeoutError);
  assert.equal(await readFile(`${path}.lock`, "utf8"), "not json at all");
});

test("file lock: released after conflict and after corruption refusal", async (t) => {
  const path = await tempStore(t);
  const adapter = new FileDurableStoreAdapter(path);
  await adapter.compareAndSwap(null, '{"v":1}');
  await assert.rejects(adapter.compareAndSwap(null, '{"v":2}'), StoreConflictError);
  assert.deepEqual(await readdir(dirname(path)), ["store.json"]);

  await writeFile(path, "corrupt", "utf8");
  await assert.rejects(adapter.compareAndSwap(1, '{"v":2}'), StoreCorruptionError);
  assert.deepEqual(await readdir(dirname(path)), ["store.json"]);
});

test("file lock: invalid lock options are a classified 400", async (t) => {
  const path = await tempStore(t);
  assert.throws(() => new FileDurableStoreAdapter(path, { lockTimeoutMs: 0 }), /positive/);
  assert.throws(() => new FileDurableStoreAdapter(path, { lockStaleMs: -1 }), /positive/);
  assert.throws(() => new FileDurableStoreAdapter(path, { lockRetryMs: Number.NaN }), /positive/);
});

test("file lock: writers in 4 child processes lose nothing (20 enqueues)", async (t) => {
  const path = await tempStore(t);
  const fileStoreUrl = new URL("../src/file-store.ts", import.meta.url).href;
  const durableUrl = new URL("../src/durable-store.ts", import.meta.url).href;
  const runChild = (child: number) =>
    new Promise<void>((resolvePromise, reject) => {
      const script = [
        `import { FileDurableStoreAdapter } from ${JSON.stringify(fileStoreUrl)};`,
        `import { transactDurable } from ${JSON.stringify(durableUrl)};`,
        `const adapter = new FileDurableStoreAdapter(${JSON.stringify(path)}, { lockTimeoutMs: 20000 });`,
        `for (let i = 0; i < 5; i += 1) {`,
        `  await transactDurable(adapter, (queue) => {`,
        `    queue.enqueue("inbox", { payload: "c${child}-" + i, idempotencyKey: "op-c${child}-" + i });`,
        `  }, { maxAttempts: 64 });`,
        `}`,
      ].join("\n");
      execFile(process.execPath, ["--input-type=module", "-e", script], { timeout: 60_000 }, (error) =>
        error ? reject(error) : resolvePromise(),
      );
    });
  await Promise.all([0, 1, 2, 3].map(runChild));

  const adapter = new FileDurableStoreAdapter(path);
  assert.equal((await adapter.load())?.version, 20);
  const { result: stats } = await transactDurable(adapter, (queue) => queue.stats("inbox"));
  assert.equal(stats.total, 20);
  assert.deepEqual(await readdir(dirname(path)), ["store.json"]);
});

test("file lock: a holder killed while holding the lock is recovered after the stale window", async (t) => {
  const path = await tempStore(t);
  await mkdir(dirname(path), { recursive: true });
  // Child plants a lock in the adapter's format, then is SIGKILLed
  // without releasing it — the crashed-holder case.
  const script = [
    `import { writeFileSync } from "node:fs";`,
    `writeFileSync(${JSON.stringify(`${path}.lock`)}, JSON.stringify({ pid: process.pid, token: "child", acquiredAt: Date.now() }));`,
    `process.kill(process.pid, "SIGKILL");`,
  ].join("\n");
  const exit = await new Promise<{ signal: string | null }>((resolvePromise) => {
    execFile(process.execPath, ["--input-type=module", "-e", script], { timeout: 30_000 }, (error) => {
      const err = error as (Error & { signal?: string | null }) | null;
      resolvePromise({ signal: err?.signal ?? null });
    });
  });
  assert.equal(exit.signal, "SIGKILL");
  assert.equal((await stat(`${path}.lock`)).isFile(), true);

  // Fresh lock: a short timeout fails safe instead of breaking it.
  const impatient = new FileDurableStoreAdapter(path, {
    lockTimeoutMs: 200,
    lockStaleMs: 60_000,
    lockRetryMs: 10,
  });
  await assert.rejects(impatient.compareAndSwap(null, "{}"), StoreLockTimeoutError);

  // Once the mtime ages past the stale window, the lock is broken.
  const patient = new FileDurableStoreAdapter(path, {
    lockTimeoutMs: 5_000,
    lockStaleMs: 300,
    lockRetryMs: 10,
  });
  const written = await patient.compareAndSwap(null, '{"recovered":true}');
  assert.equal(written.version, 1);
  assert.deepEqual(await readdir(dirname(path)), ["store.json"]);
});
