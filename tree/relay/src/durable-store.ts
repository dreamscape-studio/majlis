// Durable store adapter boundary for the relay (lane I-09, slice 2).
//
// Slice 1 shipped a synchronous SnapshotStore (load/save of a JSON snapshot)
// with an in-memory implementation. A real durable backend (platform KV,
// object storage, a database row) is asynchronous and shared between
// isolates, so two writers can race: both load version N, both mutate, and
// the second save silently overwrites the first (lost update). This module
// defines the adapter contract a deployment must implement to avoid that:
//
// - load() returns the stored snapshot plus a monotonically increasing
//   version, or null when nothing was ever stored.
// - compareAndSwap(expectedVersion, snapshotJson) stores the new snapshot
//   only if the current version still equals expectedVersion (null means
//   "must not exist yet"). On mismatch it throws StoreConflictError and
//   stores nothing, so the caller can reload and retry instead of
//   clobbering a concurrent writer.
//
// DurableQueueSession bridges the async adapter to the synchronous
// StoredQueue: open() loads once, mutations happen in memory, flush()
// compare-and-swaps the serialized snapshot. transactDurable() wraps
// open/mutate/flush with bounded retry on conflict; its callback may run
// more than once, so it must be a pure queue mutation (or use idempotency
// keys) with no external side effects.
//
// InMemoryDurableStoreAdapter is a reference implementation for tests and
// local development. It is NOT durable: it keeps the snapshot in process
// memory, exactly like slice 1. Real provider durability (fsync, quorum,
// replication) remains NOT TESTED here; no account or provider is involved.
//
// Erasable TypeScript only, standard library only, zero dependencies.
import { InMemorySnapshotStore, StoredQueue } from "./queue.ts";
import type { StoredQueueOptions } from "./queue.ts";
import { RelayError, systemClock } from "./types.ts";
import type { Clock } from "./types.ts";

/** A stored snapshot and the version that identifies this exact write. */
export interface DurableSnapshot {
  /** Monotonic write version; the first successful write is version 1. */
  version: number;
  /** Whole-queue JSON snapshot, as produced by StoredQueue.serialize(). */
  snapshotJson: string;
  /** Adapter clock time of the write, milliseconds since epoch. */
  updatedAt: number;
}

/**
 * Contract for a durable snapshot backend. Implementations must make
 * compareAndSwap atomic with respect to concurrent callers (a conditional
 * write / CAS in the underlying store); a load-then-save pair without that
 * atomicity does not satisfy this interface.
 */
export interface DurableStoreAdapter {
  load(): Promise<DurableSnapshot | null>;
  compareAndSwap(
    expectedVersion: number | null,
    snapshotJson: string,
  ): Promise<DurableSnapshot>;
}

/** Thrown when a compare-and-swap loses a race; nothing was stored. */
export class StoreConflictError extends Error {
  readonly expectedVersion: number | null;
  readonly actualVersion: number | null;

  constructor(expectedVersion: number | null, actualVersion: number | null) {
    super(
      `durable snapshot conflict: expected version ${expectedVersion ?? "none"}, ` +
        `found ${actualVersion ?? "none"}; reload and retry`,
    );
    this.name = "StoreConflictError";
    this.expectedVersion = expectedVersion;
    this.actualVersion = actualVersion;
  }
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

/**
 * Reference adapter with correct CAS semantics, backed by process memory.
 * The async boundary and version checks mirror a real durable store, which
 * is what the concurrency tests exercise; the storage itself is not durable.
 */
export class InMemoryDurableStoreAdapter implements DurableStoreAdapter {
  private current: DurableSnapshot | null;
  private readonly clock: Clock;

  constructor(clock: Clock = systemClock) {
    this.current = null;
    this.clock = clock;
  }

  async load(): Promise<DurableSnapshot | null> {
    return this.current === null ? null : { ...this.current };
  }

  async compareAndSwap(
    expectedVersion: number | null,
    snapshotJson: string,
  ): Promise<DurableSnapshot> {
    validateExpectedVersion(expectedVersion);
    validateSnapshotJson(snapshotJson);
    const actualVersion = this.current === null ? null : this.current.version;
    if (actualVersion !== expectedVersion) {
      throw new StoreConflictError(expectedVersion, actualVersion);
    }
    this.current = {
      version: (actualVersion ?? 0) + 1,
      snapshotJson,
      updatedAt: this.clock.now(),
    };
    return { ...this.current };
  }
}

export interface DurableQueueSessionOptions extends Omit<StoredQueueOptions, "store"> {}

/**
 * One loaded queue plus the version it was loaded from. Mutate `queue`,
 * then flush(). If another writer flushed first, flush() throws
 * StoreConflictError and stores nothing; reopen (or use transactDurable)
 * to retry on top of the winning snapshot. A session is single-use after a
 * successful flush only in the sense that its version advances: further
 * mutations and flushes keep working and keep compare-and-swapping.
 */
export class DurableQueueSession {
  readonly queue: StoredQueue;
  private readonly adapter: DurableStoreAdapter;
  private version: number | null;

  private constructor(
    adapter: DurableStoreAdapter,
    queue: StoredQueue,
    version: number | null,
  ) {
    this.adapter = adapter;
    this.queue = queue;
    this.version = version;
  }

  static async open(
    adapter: DurableStoreAdapter,
    options: DurableQueueSessionOptions = {},
  ): Promise<DurableQueueSession> {
    const stored = await adapter.load();
    // A corrupt stored snapshot fails loudly here (StoredQueue restore),
    // never silently starts empty over existing data.
    const queue = new StoredQueue({
      ...options,
      store: new InMemorySnapshotStore(stored === null ? null : stored.snapshotJson),
    });
    return new DurableQueueSession(adapter, queue, stored === null ? null : stored.version);
  }

  /** Version this session last loaded or flushed; null before any write. */
  get loadedVersion(): number | null {
    return this.version;
  }

  async flush(): Promise<DurableSnapshot> {
    const written = await this.adapter.compareAndSwap(this.version, this.queue.serialize());
    this.version = written.version;
    return written;
  }
}

/**
 * Open, mutate, and flush, retrying the whole unit on StoreConflictError
 * up to maxAttempts times. The callback receives a fresh queue loaded from
 * the winning snapshot on each attempt and may therefore run more than
 * once: keep it a pure queue mutation, or guard enqueues with idempotency
 * keys, and do not perform external side effects inside it.
 */
export async function transactDurable<T>(
  adapter: DurableStoreAdapter,
  mutate: (queue: StoredQueue) => T,
  options: DurableQueueSessionOptions & { maxAttempts?: number } = {},
): Promise<{ result: T; version: number; attempts: number }> {
  const { maxAttempts = 8, ...sessionOptions } = options;
  if (!Number.isInteger(maxAttempts) || maxAttempts < 1) {
    throw new RelayError("INVALID_REQUEST", 400, "maxAttempts must be a positive integer");
  }
  let lastConflict: StoreConflictError | null = null;
  for (let attempt = 1; attempt <= maxAttempts; attempt += 1) {
    const session = await DurableQueueSession.open(adapter, sessionOptions);
    const result = mutate(session.queue);
    try {
      const written = await session.flush();
      return { result, version: written.version, attempts: attempt };
    } catch (error) {
      if (!(error instanceof StoreConflictError)) {
        throw error;
      }
      lastConflict = error;
    }
  }
  // Attempts exhausted: surface the conflict, never overwrite blindly.
  throw lastConflict ?? new StoreConflictError(null, null);
}
