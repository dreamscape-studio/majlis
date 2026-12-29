// Local file-backed durable store adapter (lane I-09, slice 4).
//
// Implements the slice 2 DurableStoreAdapter contract on one local JSON
// file, for local/self-hosted runs and restart-recovery testing. This is
// Node-only (node:fs); the Workers handler shape is unchanged and a
// deployment still injects whatever adapter fits its platform.
//
// On-disk envelope: { version, updatedAt, snapshotJson, sha256 } where
// sha256 covers the snapshotJson string. load() validates the whole
// envelope; a truncated, tampered, or otherwise corrupt file throws
// StoreCorruptionError and is never silently treated as empty, and
// compareAndSwap refuses to overwrite a corrupt file, so an operator can
// inspect/repair it instead of losing the queue by accident.
//
// Writes are atomic with respect to a process crash: the new envelope is
// written to a unique temp file in the same directory, fsynced, renamed
// over the target (atomic on POSIX), and the directory is fsynced. A
// crash before the rename leaves the previous snapshot intact (plus a
// stray temp file, which load() ignores); a crash after it leaves the
// new snapshot. There is no window where the target holds a partial
// envelope from this adapter.
//
// CAS atomicity: operations on the same resolved path are serialized by
// an in-process mutex shared across adapter instances, and each
// compareAndSwap additionally holds a cross-process lock file
// (`<path>.lock`, created O_EXCL with an owner token) while it re-reads
// the version and writes, so writers in different processes on the same
// file cannot lose an update either. The holder heartbeats the lock
// file's mtime; a lock whose mtime is older than lockStaleMs is treated
// as abandoned (holder killed/crashed) and broken by renaming it aside
// (only one breaker wins the rename). If the lock cannot be acquired
// within lockTimeoutMs, compareAndSwap fails safe with a classified,
// retryable StoreLockTimeoutError (503 STORE_UNAVAILABLE) and stores
// nothing. load() needs no lock: the atomic rename means it always
// reads a complete old or new envelope. Power-loss durability depends
// on the filesystem honoring fsync; that, network filesystems (where
// O_EXCL/mtime semantics may differ), and any real provider remain
// NOT TESTED.
//
// Erasable TypeScript only, standard library only, zero dependencies.
import { createHash, randomUUID } from "node:crypto";
import { mkdir, open, readFile, rename, rm, stat, utimes } from "node:fs/promises";
import { dirname, resolve } from "node:path";

import { StoreConflictError } from "./durable-store.ts";
import type { DurableSnapshot, DurableStoreAdapter } from "./durable-store.ts";
import { RelayError, systemClock } from "./types.ts";
import type { Clock } from "./types.ts";

/** Thrown when the store file exists but is not a valid envelope. */
export class StoreCorruptionError extends Error {
  readonly path: string;

  constructor(path: string, detail: string) {
    super(`durable store file is corrupt (${detail}): ${path}; refusing to use or overwrite it`);
    this.name = "StoreCorruptionError";
    this.path = path;
  }
}

export interface FileDurableStoreAdapterOptions {
  clock?: Clock;
  /** Max wait for the cross-process lock before failing safe. Default 5000. */
  lockTimeoutMs?: number;
  /** Lock mtime age after which the holder is presumed dead. Default 30000. */
  lockStaleMs?: number;
  /** Delay between lock acquisition attempts. Default 25. */
  lockRetryMs?: number;
}

/**
 * Thrown when the cross-process lock cannot be acquired in time.
 * Classified 503 STORE_UNAVAILABLE and retryable; nothing was stored
 * and the other holder's lock was left untouched.
 */
export class StoreLockTimeoutError extends RelayError {
  readonly path: string;

  constructor(path: string, timeoutMs: number) {
    super(
      "STORE_UNAVAILABLE",
      503,
      `durable store lock not acquired within ${timeoutMs}ms: ${path}; retry`,
      true,
    );
    this.name = "StoreLockTimeoutError";
    this.path = path;
  }
}

interface Envelope {
  version: number;
  updatedAt: number;
  snapshotJson: string;
  sha256: string;
}

function sha256Hex(text: string): string {
  return createHash("sha256").update(text, "utf8").digest("hex");
}

function validateSnapshotJson(snapshotJson: string): void {
  if (typeof snapshotJson !== "string" || snapshotJson.length === 0) {
    throw new RelayError("INVALID_REQUEST", 400, "snapshotJson must be a non-empty string");
  }
  try {
    JSON.parse(snapshotJson);
  } catch {
    throw new RelayError("INVALID_REQUEST", 400, "snapshotJson must be valid JSON");
  }
}

function validateExpectedVersion(expectedVersion: number | null): void {
  if (
    expectedVersion !== null &&
    (!Number.isInteger(expectedVersion) || expectedVersion < 1)
  ) {
    throw new RelayError(
      "INVALID_REQUEST",
      400,
      "expectedVersion must be null or a positive integer",
    );
  }
}

function parseEnvelope(path: string, raw: string): Envelope {
  if (raw.trim().length === 0) {
    throw new StoreCorruptionError(path, "file is empty");
  }
  let parsed: unknown;
  try {
    parsed = JSON.parse(raw);
  } catch {
    throw new StoreCorruptionError(path, "not valid JSON (truncated or overwritten)");
  }
  if (typeof parsed !== "object" || parsed === null || Array.isArray(parsed)) {
    throw new StoreCorruptionError(path, "envelope is not an object");
  }
  const env = parsed as Record<string, unknown>;
  if (!Number.isInteger(env.version) || (env.version as number) < 1) {
    throw new StoreCorruptionError(path, "version is not a positive integer");
  }
  if (typeof env.updatedAt !== "number" || !Number.isFinite(env.updatedAt)) {
    throw new StoreCorruptionError(path, "updatedAt is not a finite number");
  }
  if (typeof env.snapshotJson !== "string" || env.snapshotJson.length === 0) {
    throw new StoreCorruptionError(path, "snapshotJson is missing");
  }
  try {
    JSON.parse(env.snapshotJson);
  } catch {
    throw new StoreCorruptionError(path, "snapshotJson is not valid JSON");
  }
  if (typeof env.sha256 !== "string" || env.sha256 !== sha256Hex(env.snapshotJson)) {
    throw new StoreCorruptionError(path, "sha256 does not match snapshotJson");
  }
  return {
    version: env.version as number,
    updatedAt: env.updatedAt,
    snapshotJson: env.snapshotJson,
    sha256: env.sha256,
  };
}

// One promise chain per resolved path, shared by every adapter instance
// in this process, so two instances over the same file still serialize.
const pathChains = new Map<string, Promise<unknown>>();

function serialized<T>(path: string, run: () => Promise<T>): Promise<T> {
  const previous = pathChains.get(path) ?? Promise.resolve();
  const result = previous.then(run, run);
  // Keep the chain alive without leaking rejections into later callers.
  pathChains.set(
    path,
    result.then(
      () => undefined,
      () => undefined,
    ),
  );
  return result;
}

export class FileDurableStoreAdapter implements DurableStoreAdapter {
  readonly path: string;
  private readonly clock: Clock;
  private readonly lockTimeoutMs: number;
  private readonly lockStaleMs: number;
  private readonly lockRetryMs: number;

  constructor(path: string, options: FileDurableStoreAdapterOptions = {}) {
    if (typeof path !== "string" || path.trim().length === 0) {
      throw new RelayError("INVALID_REQUEST", 400, "store path must be a non-empty string");
    }
    this.path = resolve(path);
    this.clock = options.clock ?? systemClock;
    this.lockTimeoutMs = options.lockTimeoutMs ?? 5_000;
    this.lockStaleMs = options.lockStaleMs ?? 30_000;
    this.lockRetryMs = options.lockRetryMs ?? 25;
    for (const [name, value] of [
      ["lockTimeoutMs", this.lockTimeoutMs],
      ["lockStaleMs", this.lockStaleMs],
      ["lockRetryMs", this.lockRetryMs],
    ] as const) {
      if (!Number.isFinite(value) || value <= 0) {
        throw new RelayError("INVALID_REQUEST", 400, `${name} must be a positive number`);
      }
    }
  }

  private get lockPath(): string {
    return `${this.path}.lock`;
  }

  async load(): Promise<DurableSnapshot | null> {
    return serialized(this.path, async () => {
      const env = await this.readEnvelope();
      return env === null
        ? null
        : { version: env.version, snapshotJson: env.snapshotJson, updatedAt: env.updatedAt };
    });
  }

  async compareAndSwap(
    expectedVersion: number | null,
    snapshotJson: string,
  ): Promise<DurableSnapshot> {
    validateExpectedVersion(expectedVersion);
    validateSnapshotJson(snapshotJson);
    return serialized(this.path, async () => {
      // In-process mutex first (cheap), then the cross-process lock
      // file, so same-process writers never contend on the lock file.
      const release = await this.acquireLock();
      try {
        return await this.compareAndSwapLocked(expectedVersion, snapshotJson);
      } finally {
        await release();
      }
    });
  }

  private async compareAndSwapLocked(
    expectedVersion: number | null,
    snapshotJson: string,
  ): Promise<DurableSnapshot> {
      // Re-read inside both locks: the version check and the write are
      // one atomic step for writers in any process on this file. A
      // corrupt file throws here, before anything is written over it.
      const current = await this.readEnvelope();
      const actualVersion = current === null ? null : current.version;
      if (actualVersion !== expectedVersion) {
        throw new StoreConflictError(expectedVersion, actualVersion);
      }
      const envelope: Envelope = {
        version: (actualVersion ?? 0) + 1,
        updatedAt: this.clock.now(),
        snapshotJson,
        sha256: sha256Hex(snapshotJson),
      };
      await this.writeEnvelopeAtomically(envelope);
      return {
        version: envelope.version,
        snapshotJson: envelope.snapshotJson,
        updatedAt: envelope.updatedAt,
      };
  }

  /**
   * Acquire `<path>.lock` exclusively (O_EXCL). The lock file holds a
   * JSON owner record { pid, token, acquiredAt }; the token lets the
   * holder release only its own lock. While held, a heartbeat refreshes
   * the lock mtime so a live holder is never mistaken for stale; a
   * killed holder stops heartbeating and its lock becomes breakable
   * after lockStaleMs. Returns the release function.
   */
  private async acquireLock(): Promise<() => Promise<void>> {
    await mkdir(dirname(this.path), { recursive: true });
    const token = randomUUID();
    const deadline = Date.now() + this.lockTimeoutMs;
    for (;;) {
      try {
        const handle = await open(this.lockPath, "wx");
        try {
          await handle.writeFile(
            JSON.stringify({ pid: process.pid, token, acquiredAt: Date.now() }),
            "utf8",
          );
          await handle.sync();
        } finally {
          await handle.close();
        }
        const heartbeat = setInterval(() => {
          const now = new Date();
          utimes(this.lockPath, now, now).catch(() => undefined);
        }, Math.max(10, Math.floor(this.lockStaleMs / 3)));
        heartbeat.unref();
        return async () => {
          clearInterval(heartbeat);
          // Remove only our own lock: if it was broken as stale and a
          // new holder took over, their lock must survive our release.
          try {
            const raw = await readFile(this.lockPath, "utf8");
            const owner = JSON.parse(raw) as { token?: unknown };
            if (owner.token === token) {
              await rm(this.lockPath, { force: true });
            }
          } catch {
            // Already gone or unreadable: nothing safe to remove.
          }
        };
      } catch (error) {
        if ((error as NodeJS.ErrnoException).code !== "EEXIST") {
          throw error;
        }
      }
      // Someone else holds it. Break it only if it looks abandoned.
      if (await this.breakStaleLock()) {
        continue;
      }
      if (Date.now() >= deadline) {
        throw new StoreLockTimeoutError(this.path, this.lockTimeoutMs);
      }
      await new Promise((resolvePromise) => setTimeout(resolvePromise, this.lockRetryMs));
    }
  }

  /**
   * If the lock file's mtime is older than lockStaleMs, rename it aside
   * (atomic: exactly one breaker wins) and remove the renamed file.
   * Returns true when the way is clear to retry acquisition. A fresh
   * lock — including one with unreadable/corrupt content — is never
   * broken; mtime, kept alive by the holder's heartbeat, is the signal.
   */
  private async breakStaleLock(): Promise<boolean> {
    let before;
    try {
      before = await stat(this.lockPath);
    } catch (error) {
      // Vanished between attempts: retry acquisition immediately.
      return (error as NodeJS.ErrnoException).code === "ENOENT";
    }
    if (Date.now() - before.mtimeMs <= this.lockStaleMs) {
      return false;
    }
    const aside = `${this.lockPath}.stale-${process.pid}-${randomUUID()}`;
    try {
      await rename(this.lockPath, aside);
    } catch (error) {
      // Another breaker (or the holder releasing) got there first.
      return (error as NodeJS.ErrnoException).code === "ENOENT";
    }
    const moved = await stat(aside).catch(() => null);
    if (moved !== null && moved.ino !== before.ino) {
      // We renamed a different (newer) lock than the stale one we
      // statted: put it back if the slot is still free, so its holder
      // keeps exclusivity, and do not treat the way as clear.
      await rename(aside, this.lockPath).catch(async () => {
        await rm(aside, { force: true }).catch(() => undefined);
      });
      return false;
    }
    await rm(aside, { force: true }).catch(() => undefined);
    return true;
  }

  private async readEnvelope(): Promise<Envelope | null> {
    let raw: string;
    try {
      raw = await readFile(this.path, "utf8");
    } catch (error) {
      if ((error as NodeJS.ErrnoException).code === "ENOENT") {
        return null;
      }
      throw error;
    }
    return parseEnvelope(this.path, raw);
  }

  private async writeEnvelopeAtomically(envelope: Envelope): Promise<void> {
    const dir = dirname(this.path);
    await mkdir(dir, { recursive: true });
    const tempPath = `${this.path}.tmp-${process.pid}-${randomUUID()}`;
    try {
      const handle = await open(tempPath, "wx");
      try {
        await handle.writeFile(JSON.stringify(envelope), "utf8");
        await handle.sync();
      } finally {
        await handle.close();
      }
      await rename(tempPath, this.path);
    } catch (error) {
      await rm(tempPath, { force: true }).catch(() => undefined);
      throw error;
    }
    // Fsync the directory so the rename itself survives a crash. Some
    // filesystems/platforms reject directory fsync; the rename has
    // already happened, so a failure here must not report the write as
    // lost — it only weakens power-loss durability (NOT TESTED).
    try {
      const dirHandle = await open(dir, "r");
      try {
        await dirHandle.sync();
      } finally {
        await dirHandle.close();
      }
    } catch {
      // Best effort only; see above.
    }
  }
}
