// Shared types for the Majlis optional relay (lane I-09).
// Erasable TypeScript only: no enums, namespaces, or parameter properties,
// so Node >= 24 can run these files directly via type stripping.

export type TokenScope = "enqueue" | "poll" | "ack" | "admin";

export type RelayErrorCode =
  | "INVALID_QUEUE"
  | "INVALID_PAYLOAD"
  | "INVALID_REQUEST"
  | "MALFORMED_JSON"
  | "PAYLOAD_TOO_LARGE"
  | "BATCH_TOO_LARGE"
  | "QUEUE_FULL"
  | "TOO_MANY_QUEUES"
  | "UNAUTHORIZED"
  | "NOT_FOUND"
  | "METHOD_NOT_ALLOWED"
  | "STORE_CONFLICT"
  | "STORE_UNAVAILABLE";

export class RelayError extends Error {
  code: RelayErrorCode;
  status: number;
  retryable: boolean;

  constructor(code: RelayErrorCode, status: number, message: string, retryable: boolean = false) {
    super(message);
    this.name = "RelayError";
    this.code = code;
    this.status = status;
    this.retryable = retryable;
  }
}

/** Logical clock, injected so tests control time without sleeping. */
export interface Clock {
  now(): number;
}

export const systemClock: Clock = {
  now(): number {
    return Date.now();
  },
};

export class ManualClock implements Clock {
  private current: number;

  constructor(startMs: number = 0) {
    this.current = startMs;
  }

  now(): number {
    return this.current;
  }

  advance(ms: number): number {
    if (!Number.isFinite(ms) || ms < 0) {
      throw new RelayError("INVALID_REQUEST", 400, "clock advance must be a non-negative number");
    }
    this.current += ms;
    return this.current;
  }

  set(ms: number): void {
    this.current = ms;
  }
}

export interface IdGenerator {
  next(): string;
}

/** Default ids: opaque random identifiers, never derived from names. */
export const randomIdGenerator: IdGenerator = {
  next(): string {
    return globalThis.crypto.randomUUID();
  },
};

export interface QueueConfig {
  /** Max stored (ready + in-flight) messages per queue. Backpressure beyond this. */
  maxMessagesPerQueue: number;
  /** Max summed payload bytes per queue. */
  maxBytesPerQueue: number;
  /** Max payload bytes for one envelope (M-010 provisional default: 256 KiB). */
  maxPayloadBytes: number;
  /** Default retention for an un-acked message (M-010 provisional: 7 days). */
  defaultTtlMs: number;
  /** Hard ceiling for a caller-requested TTL (M-010 pro ceiling: 30 days). */
  maxTtlMs: number;
  /** How long a polled message stays invisible before redelivery. */
  visibilityTimeoutMs: number;
  /** Max messages returned by one poll and accepted by one batch enqueue. */
  maxBatchSize: number;
  /** Max distinct queues held by this relay instance. */
  maxQueues: number;
}

export const DEFAULT_CONFIG: QueueConfig = {
  maxMessagesPerQueue: 1000,
  maxBytesPerQueue: 64 * 1024 * 1024,
  maxPayloadBytes: 256 * 1024,
  defaultTtlMs: 7 * 24 * 60 * 60 * 1000,
  maxTtlMs: 30 * 24 * 60 * 60 * 1000,
  visibilityTimeoutMs: 30_000,
  maxBatchSize: 50,
  maxQueues: 256,
};

export interface StoredMessage {
  id: string;
  queue: string;
  /** Opaque (end-to-end encrypted) envelope. The relay never inspects it. */
  payload: string;
  payloadBytes: number;
  idempotencyKey: string | null;
  /** Monotonic per-queue transport sequence; not a conversation order. */
  seq: number;
  enqueuedAt: number;
  expiresAt: number;
  /** Message is deliverable when visibleAt <= now. */
  visibleAt: number;
  deliveries: number;
}

export interface EnqueueInput {
  payload: string;
  idempotencyKey?: string;
  ttlMs?: number;
}

export interface EnqueueResult {
  message: StoredMessage;
  /** True when an existing message with the same idempotency key was returned. */
  deduplicated: boolean;
}

export interface PollResult {
  messages: StoredMessage[];
  /** Messages dropped by TTL expiry during this poll's sweep. */
  expiredDropped: number;
}

export interface AckResult {
  acked: string[];
  missing: string[];
}

export interface QueueStats {
  queue: string;
  ready: number;
  inFlight: number;
  total: number;
  bytes: number;
  expiredDroppedTotal: number;
  nextSeq: number;
}
