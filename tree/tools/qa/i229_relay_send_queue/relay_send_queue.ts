// I-229 — Relay send/retry queue for the author-facing UI.
//
// Scope: an in-memory, deterministic state machine only. This module does
// not open a network connection, does not sign anything, and never claims a
// sender signature: every item carries signatureStatus "not-claimed" until a
// separate, reviewed signing layer exists. Transport, persistence storage,
// and UI rendering live outside this exclusive path; the queue exposes
// snapshots the author UI can render and a serialize/restore pair the host
// can store wherever it already stores local state.

export type RelaySendState = "queued" | "sending" | "retry" | "failed" | "sent";

export interface RelaySendItem {
  /** Caller-supplied idempotency key; unique within the queue. */
  id: string;
  /** Opaque relay payload reference (already-encrypted envelope id or body). */
  payload: string;
  state: RelaySendState;
  /** Number of send attempts started so far. */
  attempts: number;
  enqueuedAt: number;
  updatedAt: number;
  /** Earliest time a "retry" item may be claimed again; null otherwise. */
  nextAttemptAt: number | null;
  sentAt: number | null;
  lastError: string | null;
  /** This layer never asserts who signed the payload. */
  signatureStatus: "not-claimed";
}

export interface RelaySendQueueOptions {
  /** Attempts allowed before an item lands in terminal "failed". Default 5. */
  maxAttempts?: number;
  /** First retry delay in ms; doubles per attempt. Default 1000. */
  baseDelayMs?: number;
  /** Upper bound for the retry delay in ms. Default 60000. */
  maxDelayMs?: number;
}

export interface RelaySendSnapshot {
  counts: Record<RelaySendState, number>;
  items: RelaySendItem[];
}

export class RelaySendQueueError extends Error {
  readonly code: string;
  constructor(code: string, message: string) {
    super(message);
    this.name = "RelaySendQueueError";
    this.code = code;
  }
}

const STATES: RelaySendState[] = ["queued", "sending", "retry", "failed", "sent"];

function requireFiniteTime(now: number): void {
  if (!Number.isFinite(now)) {
    throw new RelaySendQueueError("invalid-time", "now must be a finite number");
  }
}

export class RelaySendQueue {
  readonly #items = new Map<string, RelaySendItem>();
  readonly #maxAttempts: number;
  readonly #baseDelayMs: number;
  readonly #maxDelayMs: number;

  constructor(options: RelaySendQueueOptions = {}) {
    this.#maxAttempts = options.maxAttempts ?? 5;
    this.#baseDelayMs = options.baseDelayMs ?? 1000;
    this.#maxDelayMs = options.maxDelayMs ?? 60000;
    if (!Number.isInteger(this.#maxAttempts) || this.#maxAttempts < 1) {
      throw new RelaySendQueueError("invalid-options", "maxAttempts must be an integer >= 1");
    }
    if (!(this.#baseDelayMs > 0) || !(this.#maxDelayMs >= this.#baseDelayMs)) {
      throw new RelaySendQueueError(
        "invalid-options",
        "delays must satisfy 0 < baseDelayMs <= maxDelayMs",
      );
    }
  }

  /** Add an item in "queued". Duplicate ids are rejected, never merged. */
  enqueue(id: string, payload: string, now: number): RelaySendItem {
    requireFiniteTime(now);
    if (!id) throw new RelaySendQueueError("invalid-id", "id must be non-empty");
    if (!payload) throw new RelaySendQueueError("invalid-payload", "payload must be non-empty");
    if (this.#items.has(id)) {
      throw new RelaySendQueueError("duplicate-id", `id already queued: ${id}`);
    }
    const item: RelaySendItem = {
      id,
      payload,
      state: "queued",
      attempts: 0,
      enqueuedAt: now,
      updatedAt: now,
      nextAttemptAt: null,
      sentAt: null,
      lastError: null,
      signatureStatus: "not-claimed",
    };
    this.#items.set(id, item);
    return { ...item };
  }

  /**
   * Claim the oldest due item ("queued", or "retry" whose delay elapsed) and
   * move it to "sending". Returns null when nothing is due. FIFO order is by
   * enqueuedAt, then insertion order for equal timestamps.
   */
  claimNext(now: number): RelaySendItem | null {
    requireFiniteTime(now);
    let best: RelaySendItem | null = null;
    for (const item of this.#items.values()) {
      const due =
        item.state === "queued" ||
        (item.state === "retry" && item.nextAttemptAt !== null && item.nextAttemptAt <= now);
      if (!due) continue;
      if (best === null || item.enqueuedAt < best.enqueuedAt) best = item;
    }
    if (best === null) return null;
    best.state = "sending";
    best.attempts += 1;
    best.nextAttemptAt = null;
    best.updatedAt = now;
    return { ...best };
  }

  /** Mark a "sending" item as delivered by the transport. Terminal. */
  markSent(id: string, now: number): RelaySendItem {
    const item = this.#require(id, "sending");
    requireFiniteTime(now);
    item.state = "sent";
    item.sentAt = now;
    item.updatedAt = now;
    item.lastError = null;
    return { ...item };
  }

  /**
   * Record a failed attempt. While attempts remain the item moves to "retry"
   * with exponential backoff; once maxAttempts is reached it is terminally
   * "failed" and stays visible to the author until manually retried/removed.
   */
  markAttemptFailed(id: string, error: string, now: number): RelaySendItem {
    const item = this.#require(id, "sending");
    requireFiniteTime(now);
    item.lastError = error || "unknown-error";
    item.updatedAt = now;
    if (item.attempts >= this.#maxAttempts) {
      item.state = "failed";
      item.nextAttemptAt = null;
    } else {
      const delay = Math.min(
        this.#maxDelayMs,
        this.#baseDelayMs * 2 ** (item.attempts - 1),
      );
      item.state = "retry";
      item.nextAttemptAt = now + delay;
    }
    return { ...item };
  }

  /** Author action: requeue a terminally "failed" item with a fresh budget. */
  retryFailed(id: string, now: number): RelaySendItem {
    const item = this.#require(id, "failed");
    requireFiniteTime(now);
    item.state = "queued";
    item.attempts = 0;
    item.nextAttemptAt = null;
    item.updatedAt = now;
    return { ...item };
  }

  /** Author action: drop an item that is not in flight. */
  remove(id: string): boolean {
    const item = this.#items.get(id);
    if (!item) return false;
    if (item.state === "sending") {
      throw new RelaySendQueueError("invalid-transition", "cannot remove a sending item");
    }
    return this.#items.delete(id);
  }

  get(id: string): RelaySendItem | null {
    const item = this.#items.get(id);
    return item ? { ...item } : null;
  }

  /** Render-ready snapshot for the author UI, oldest first. */
  snapshot(): RelaySendSnapshot {
    const counts = Object.fromEntries(STATES.map((s) => [s, 0])) as Record<
      RelaySendState,
      number
    >;
    const items = [...this.#items.values()]
      .sort((a, b) => a.enqueuedAt - b.enqueuedAt)
      .map((item) => {
        counts[item.state] += 1;
        return { ...item };
      });
    return { counts, items };
  }

  /** JSON-safe state for host-side persistence. */
  serialize(): { version: 1; items: RelaySendItem[] } {
    return { version: 1, items: this.snapshot().items };
  }

  /**
   * Restore a serialized queue. An item left in "sending" by a crash is
   * recovered to "retry" due immediately (its attempt is already counted),
   * or to "failed" if that attempt exhausted the budget — never silently
   * dropped and never claimed as sent.
   */
  static restore(
    data: { version: number; items: RelaySendItem[] },
    options: RelaySendQueueOptions = {},
    now: number,
  ): RelaySendQueue {
    requireFiniteTime(now);
    if (!data || data.version !== 1 || !Array.isArray(data.items)) {
      throw new RelaySendQueueError("invalid-snapshot", "expected {version:1, items:[...]}");
    }
    const queue = new RelaySendQueue(options);
    for (const raw of data.items) {
      if (
        !raw ||
        typeof raw.id !== "string" ||
        !raw.id ||
        typeof raw.payload !== "string" ||
        !raw.payload ||
        !STATES.includes(raw.state) ||
        !Number.isInteger(raw.attempts) ||
        raw.attempts < 0
      ) {
        throw new RelaySendQueueError("invalid-snapshot", "malformed item in snapshot");
      }
      if (queue.#items.has(raw.id)) {
        throw new RelaySendQueueError("invalid-snapshot", `duplicate id in snapshot: ${raw.id}`);
      }
      const item: RelaySendItem = {
        id: raw.id,
        payload: raw.payload,
        state: raw.state,
        attempts: raw.attempts,
        enqueuedAt: raw.enqueuedAt,
        updatedAt: raw.updatedAt,
        nextAttemptAt: raw.nextAttemptAt ?? null,
        sentAt: raw.sentAt ?? null,
        lastError: raw.lastError ?? null,
        signatureStatus: "not-claimed",
      };
      if (item.state === "sending") {
        if (item.attempts >= queue.#maxAttempts) {
          item.state = "failed";
          item.nextAttemptAt = null;
        } else {
          item.state = "retry";
          item.nextAttemptAt = now;
        }
        item.updatedAt = now;
        item.lastError = item.lastError ?? "recovered-while-sending";
      }
      queue.#items.set(item.id, item);
    }
    return queue;
  }

  #require(id: string, state: RelaySendState): RelaySendItem {
    const item = this.#items.get(id);
    if (!item) throw new RelaySendQueueError("unknown-id", `unknown id: ${id}`);
    if (item.state !== state) {
      throw new RelaySendQueueError(
        "invalid-transition",
        `item ${id} is ${item.state}, expected ${state}`,
      );
    }
    return item;
  }
}
