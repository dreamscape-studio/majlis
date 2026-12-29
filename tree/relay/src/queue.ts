// Stored queue for the optional relay: opaque envelopes held until ack or
// TTL expiry, with visibility-timeout redelivery, idempotency-key dedupe,
// batching, and per-queue caps (backpressure instead of silent drops).
//
// Persistence is behind a small store interface: the in-memory store below
// can snapshot to / restore from JSON. A real deployment would back the
// same interface with its platform storage; durability of that backend is
// NOT TESTED here (see README).
import {
  DEFAULT_CONFIG,
  RelayError,
  randomIdGenerator,
  systemClock,
} from "./types.ts";
import type {
  AckResult,
  Clock,
  EnqueueInput,
  EnqueueResult,
  IdGenerator,
  PollResult,
  QueueConfig,
  QueueStats,
  StoredMessage,
} from "./types.ts";

const QUEUE_NAME = /^[A-Za-z0-9_-]{1,64}$/;
const encoder = new TextEncoder();

interface DedupeEntry {
  messageId: string;
  seq: number;
  expiresAt: number;
}

interface QueueState {
  messages: Map<string, StoredMessage>;
  dedupe: Map<string, DedupeEntry>;
  bytes: number;
  nextSeq: number;
  expiredDroppedTotal: number;
}

export interface QueueSnapshot {
  version: 1;
  queues: Array<{
    name: string;
    nextSeq: number;
    expiredDroppedTotal: number;
    messages: StoredMessage[];
    dedupe: Array<{ key: string; entry: DedupeEntry }>;
  }>;
}

/** Storage boundary: load/save a whole-queue snapshot as JSON text. */
export interface SnapshotStore {
  load(): string | null;
  save(snapshotJson: string): void;
}

export class InMemorySnapshotStore implements SnapshotStore {
  private snapshot: string | null;

  constructor(initial: string | null = null) {
    this.snapshot = initial;
  }

  load(): string | null {
    return this.snapshot;
  }

  save(snapshotJson: string): void {
    this.snapshot = snapshotJson;
  }
}

export interface StoredQueueOptions {
  config?: Partial<QueueConfig>;
  clock?: Clock;
  idGenerator?: IdGenerator;
  store?: SnapshotStore;
}

function cloneMessage(message: StoredMessage): StoredMessage {
  return { ...message };
}

export class StoredQueue {
  private readonly config: QueueConfig;
  private readonly clock: Clock;
  private readonly ids: IdGenerator;
  private readonly store: SnapshotStore | null;
  private readonly queues: Map<string, QueueState>;

  constructor(options: StoredQueueOptions = {}) {
    this.config = { ...DEFAULT_CONFIG, ...(options.config ?? {}) };
    this.clock = options.clock ?? systemClock;
    this.ids = options.idGenerator ?? randomIdGenerator;
    this.store = options.store ?? null;
    this.queues = new Map();
    const saved = this.store?.load() ?? null;
    if (saved !== null) {
      this.restore(saved);
    }
  }

  // ---- validation helpers -------------------------------------------------

  private requireQueueName(queue: string): void {
    if (typeof queue !== "string" || !QUEUE_NAME.test(queue)) {
      throw new RelayError(
        "INVALID_QUEUE",
        400,
        "queue name must be 1-64 characters of [A-Za-z0-9_-]",
      );
    }
  }

  private validateInput(input: EnqueueInput): { payloadBytes: number; ttlMs: number } {
    if (input === null || typeof input !== "object") {
      throw new RelayError("INVALID_PAYLOAD", 400, "message must be an object");
    }
    if (typeof input.payload !== "string" || input.payload.length === 0) {
      throw new RelayError("INVALID_PAYLOAD", 400, "payload must be a non-empty string");
    }
    const payloadBytes = encoder.encode(input.payload).length;
    if (payloadBytes > this.config.maxPayloadBytes) {
      throw new RelayError(
        "PAYLOAD_TOO_LARGE",
        413,
        `payload is ${payloadBytes} bytes; limit is ${this.config.maxPayloadBytes}`,
      );
    }
    if (
      input.idempotencyKey !== undefined &&
      (typeof input.idempotencyKey !== "string" ||
        input.idempotencyKey.length === 0 ||
        input.idempotencyKey.length > 128)
    ) {
      throw new RelayError(
        "INVALID_PAYLOAD",
        400,
        "idempotencyKey must be a string of 1-128 characters",
      );
    }
    let ttlMs = this.config.defaultTtlMs;
    if (input.ttlMs !== undefined) {
      if (
        typeof input.ttlMs !== "number" ||
        !Number.isFinite(input.ttlMs) ||
        input.ttlMs <= 0 ||
        input.ttlMs > this.config.maxTtlMs
      ) {
        throw new RelayError(
          "INVALID_PAYLOAD",
          400,
          `ttlMs must be in (0, ${this.config.maxTtlMs}]`,
        );
      }
      ttlMs = input.ttlMs;
    }
    return { payloadBytes, ttlMs };
  }

  private stateFor(queue: string, create: boolean): QueueState | null {
    const existing = this.queues.get(queue);
    if (existing !== undefined) {
      return existing;
    }
    if (!create) {
      return null;
    }
    if (this.queues.size >= this.config.maxQueues) {
      throw new RelayError("TOO_MANY_QUEUES", 429, "relay queue limit reached", true);
    }
    const state: QueueState = {
      messages: new Map(),
      dedupe: new Map(),
      bytes: 0,
      nextSeq: 1,
      expiredDroppedTotal: 0,
    };
    this.queues.set(queue, state);
    return state;
  }

  // ---- expiry -------------------------------------------------------------

  /** Drop TTL-expired messages (and stale dedupe entries). Returns drop count. */
  private sweepState(state: QueueState, now: number): number {
    let dropped = 0;
    for (const message of state.messages.values()) {
      if (message.expiresAt <= now) {
        state.messages.delete(message.id);
        state.bytes -= message.payloadBytes;
        dropped += 1;
      }
    }
    for (const [key, entry] of state.dedupe.entries()) {
      if (entry.expiresAt <= now && !state.messages.has(entry.messageId)) {
        state.dedupe.delete(key);
      }
    }
    state.expiredDroppedTotal += dropped;
    return dropped;
  }

  /** Sweep every queue; returns total expired messages dropped. */
  sweepAll(): number {
    const now = this.clock.now();
    let dropped = 0;
    for (const state of this.queues.values()) {
      dropped += this.sweepState(state, now);
    }
    if (dropped > 0) {
      this.persist();
    }
    return dropped;
  }

  // ---- enqueue ------------------------------------------------------------

  enqueue(queue: string, input: EnqueueInput): EnqueueResult {
    return this.enqueueBatch(queue, [input])[0];
  }

  /**
   * Atomic batch enqueue: every item is validated and capacity for the
   * whole batch is checked before anything is stored, so a rejected batch
   * stores nothing. Items whose idempotency key is already known (stored
   * or acked-but-not-yet-expired, including earlier in this batch) return
   * the original message with deduplicated=true and consume no capacity.
   */
  enqueueBatch(queue: string, inputs: EnqueueInput[]): EnqueueResult[] {
    this.requireQueueName(queue);
    if (!Array.isArray(inputs) || inputs.length === 0) {
      throw new RelayError("INVALID_PAYLOAD", 400, "batch must contain at least one message");
    }
    if (inputs.length > this.config.maxBatchSize) {
      throw new RelayError(
        "BATCH_TOO_LARGE",
        413,
        `batch has ${inputs.length} messages; limit is ${this.config.maxBatchSize}`,
      );
    }
    const validated = inputs.map((input) => this.validateInput(input));
    const now = this.clock.now();
    const state = this.stateFor(queue, true) as QueueState;
    this.sweepState(state, now);

    // Plan first (dedupe + capacity), mutate only once the plan succeeds.
    const seenInBatch = new Map<string, number>();
    let newCount = 0;
    let newBytes = 0;
    const plan: Array<{ dedupeOf: number | null; existing: StoredMessage | null }> = [];
    inputs.forEach((input, index) => {
      const key = input.idempotencyKey ?? null;
      if (key !== null) {
        const priorIndex = seenInBatch.get(key);
        if (priorIndex !== undefined) {
          plan.push({ dedupeOf: priorIndex, existing: null });
          return;
        }
        const entry = state.dedupe.get(key);
        if (entry !== undefined) {
          const existing = state.messages.get(entry.messageId) ?? null;
          // Even if the original was already acked, the key is remembered
          // until its TTL so an ambiguous retry cannot double-deliver.
          plan.push({
            dedupeOf: null,
            existing:
              existing ??
              ({
                id: entry.messageId,
                queue,
                payload: "",
                payloadBytes: 0,
                idempotencyKey: key,
                seq: entry.seq,
                enqueuedAt: 0,
                expiresAt: entry.expiresAt,
                visibleAt: 0,
                deliveries: 0,
              } as StoredMessage),
          });
          seenInBatch.set(key, index);
          return;
        }
        seenInBatch.set(key, index);
      }
      plan.push({ dedupeOf: null, existing: null });
      newCount += 1;
      newBytes += validated[index].payloadBytes;
    });

    if (state.messages.size + newCount > this.config.maxMessagesPerQueue) {
      throw new RelayError(
        "QUEUE_FULL",
        429,
        `queue holds ${state.messages.size} messages; limit is ${this.config.maxMessagesPerQueue}`,
        true,
      );
    }
    if (state.bytes + newBytes > this.config.maxBytesPerQueue) {
      throw new RelayError(
        "QUEUE_FULL",
        429,
        `queue holds ${state.bytes} bytes; limit is ${this.config.maxBytesPerQueue}`,
        true,
      );
    }

    const results: EnqueueResult[] = [];
    inputs.forEach((input, index) => {
      const step = plan[index];
      if (step.dedupeOf !== null) {
        results.push({ message: cloneMessage(results[step.dedupeOf].message), deduplicated: true });
        return;
      }
      if (step.existing !== null) {
        results.push({ message: cloneMessage(step.existing), deduplicated: true });
        return;
      }
      const message: StoredMessage = {
        id: this.ids.next(),
        queue,
        payload: input.payload,
        payloadBytes: validated[index].payloadBytes,
        idempotencyKey: input.idempotencyKey ?? null,
        seq: state.nextSeq,
        enqueuedAt: now,
        expiresAt: now + validated[index].ttlMs,
        visibleAt: now,
        deliveries: 0,
      };
      state.nextSeq += 1;
      state.messages.set(message.id, message);
      state.bytes += message.payloadBytes;
      if (message.idempotencyKey !== null) {
        state.dedupe.set(message.idempotencyKey, {
          messageId: message.id,
          seq: message.seq,
          expiresAt: message.expiresAt,
        });
      }
      results.push({ message: cloneMessage(message), deduplicated: false });
    });
    this.persist();
    return results;
  }

  // ---- poll / ack / nack ----------------------------------------------------

  /**
   * Return up to maxBatch ready messages (clamped to the configured batch
   * limit), oldest transport sequence first, and hide each for the
   * visibility timeout. Un-acked messages become ready again when that
   * timeout passes (redelivery); acked messages are deleted for good.
   */
  poll(queue: string, maxBatch?: number): PollResult {
    this.requireQueueName(queue);
    let limit = this.config.maxBatchSize;
    if (maxBatch !== undefined) {
      if (typeof maxBatch !== "number" || !Number.isInteger(maxBatch) || maxBatch <= 0) {
        throw new RelayError("INVALID_REQUEST", 400, "maxBatch must be a positive integer");
      }
      limit = Math.min(maxBatch, this.config.maxBatchSize);
    }
    const now = this.clock.now();
    const state = this.stateFor(queue, false);
    if (state === null) {
      return { messages: [], expiredDropped: 0 };
    }
    const expiredDropped = this.sweepState(state, now);
    const ready = [...state.messages.values()]
      .filter((message) => message.visibleAt <= now)
      .sort((a, b) => a.seq - b.seq)
      .slice(0, limit);
    for (const message of ready) {
      message.visibleAt = now + this.config.visibilityTimeoutMs;
      message.deliveries += 1;
    }
    if (ready.length > 0 || expiredDropped > 0) {
      this.persist();
    }
    return { messages: ready.map(cloneMessage), expiredDropped };
  }

  /** Delete acked messages. Unknown ids are reported, not an error. */
  ack(queue: string, ids: string[]): AckResult {
    this.requireQueueName(queue);
    const checked = this.requireIds(ids);
    const state = this.stateFor(queue, false);
    const acked: string[] = [];
    const missing: string[] = [];
    for (const id of checked) {
      const message = state?.messages.get(id);
      if (state !== null && message !== undefined) {
        state.messages.delete(id);
        state.bytes -= message.payloadBytes;
        acked.push(id);
      } else {
        missing.push(id);
      }
    }
    if (acked.length > 0) {
      this.persist();
    }
    return { acked, missing };
  }

  /** Make messages visible again after delayMs (default: immediately). */
  nack(queue: string, ids: string[], delayMs: number = 0): AckResult {
    this.requireQueueName(queue);
    const checked = this.requireIds(ids);
    if (typeof delayMs !== "number" || !Number.isFinite(delayMs) || delayMs < 0) {
      throw new RelayError("INVALID_REQUEST", 400, "delayMs must be a non-negative number");
    }
    const now = this.clock.now();
    const state = this.stateFor(queue, false);
    const acked: string[] = [];
    const missing: string[] = [];
    for (const id of checked) {
      const message = state?.messages.get(id);
      if (state !== null && message !== undefined) {
        message.visibleAt = now + delayMs;
        acked.push(id);
      } else {
        missing.push(id);
      }
    }
    if (acked.length > 0) {
      this.persist();
    }
    return { acked, missing };
  }

  private requireIds(ids: string[]): string[] {
    if (
      !Array.isArray(ids) ||
      ids.length === 0 ||
      ids.length > this.config.maxBatchSize ||
      ids.some((id) => typeof id !== "string" || id.length === 0)
    ) {
      throw new RelayError(
        "INVALID_REQUEST",
        400,
        `ids must be 1-${this.config.maxBatchSize} non-empty strings`,
      );
    }
    return [...new Set(ids)];
  }

  // ---- stats / snapshot -----------------------------------------------------

  stats(queue: string): QueueStats {
    this.requireQueueName(queue);
    const now = this.clock.now();
    const state = this.stateFor(queue, false);
    if (state === null) {
      return {
        queue,
        ready: 0,
        inFlight: 0,
        total: 0,
        bytes: 0,
        expiredDroppedTotal: 0,
        nextSeq: 1,
      };
    }
    this.sweepState(state, now);
    let ready = 0;
    for (const message of state.messages.values()) {
      if (message.visibleAt <= now) {
        ready += 1;
      }
    }
    return {
      queue,
      ready,
      inFlight: state.messages.size - ready,
      total: state.messages.size,
      bytes: state.bytes,
      expiredDroppedTotal: state.expiredDroppedTotal,
      nextSeq: state.nextSeq,
    };
  }

  serialize(): string {
    const snapshot: QueueSnapshot = {
      version: 1,
      queues: [...this.queues.entries()].map(([name, state]) => ({
        name,
        nextSeq: state.nextSeq,
        expiredDroppedTotal: state.expiredDroppedTotal,
        messages: [...state.messages.values()].map(cloneMessage),
        dedupe: [...state.dedupe.entries()].map(([key, entry]) => ({
          key,
          entry: { ...entry },
        })),
      })),
    };
    return JSON.stringify(snapshot);
  }

  private restore(snapshotJson: string): void {
    let parsed: QueueSnapshot;
    try {
      parsed = JSON.parse(snapshotJson) as QueueSnapshot;
    } catch {
      throw new RelayError("INVALID_REQUEST", 500, "stored queue snapshot is not valid JSON");
    }
    if (parsed === null || typeof parsed !== "object" || parsed.version !== 1 || !Array.isArray(parsed.queues)) {
      throw new RelayError("INVALID_REQUEST", 500, "stored queue snapshot has an unsupported shape");
    }
    for (const saved of parsed.queues) {
      this.requireQueueName(saved.name);
      const state: QueueState = {
        messages: new Map(),
        dedupe: new Map(),
        bytes: 0,
        nextSeq: saved.nextSeq,
        expiredDroppedTotal: saved.expiredDroppedTotal,
      };
      for (const message of saved.messages) {
        state.messages.set(message.id, { ...message });
        state.bytes += message.payloadBytes;
      }
      for (const { key, entry } of saved.dedupe) {
        state.dedupe.set(key, { ...entry });
      }
      this.queues.set(saved.name, state);
    }
  }

  private persist(): void {
    this.store?.save(this.serialize());
  }
}
