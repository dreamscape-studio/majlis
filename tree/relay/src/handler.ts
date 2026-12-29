// Workers-compatible fetch handler shape: `fetch(request, env, ctx)` using
// only the standard Request/Response globals, so the same module runs in a
// Cloudflare-Workers-style runtime and under Node for tests. No account, no
// deploy, and no provider SDK are involved here (NOT TESTED: real deploy).
import { StoreConflictError, transactDurable } from "./durable-store.ts";
import type { DurableQueueSessionOptions, DurableStoreAdapter } from "./durable-store.ts";
import { StoredQueue } from "./queue.ts";
import { StaticTokenChecker, denyAllTokenChecker } from "./token.ts";
import type { TokenChecker } from "./token.ts";
import { RelayError } from "./types.ts";
import type { EnqueueInput, TokenScope } from "./types.ts";

export const CONTRACT_VERSION = "1";

/** Minimal structural shape of a Workers ExecutionContext. */
export interface ExecutionContextLike {
  waitUntil(promise: Promise<unknown>): void;
  passThroughOnException?(): void;
}

/** Environment bindings a deployment may provide. All optional, fail closed. */
export interface RelayEnv {
  RELAY_ENQUEUE_TOKEN?: string;
  RELAY_POLL_TOKEN?: string;
  RELAY_ACK_TOKEN?: string;
  RELAY_ADMIN_TOKEN?: string;
}

/**
 * Durable wiring (slice 3): every queue route runs inside
 * transactDurable, so a response is only produced after the mutation has
 * been compare-and-swapped into the durable store. A CAS conflict retries
 * the whole unit on the winning snapshot; exhausted retries answer
 * 409 STORE_CONFLICT and a failing adapter answers 503
 * STORE_UNAVAILABLE, in both cases with nothing accepted. Auth and body
 * parsing happen before the transaction, so rejected requests never
 * commit a version bump.
 */
export interface DurableHandlerDeps {
  adapter: DurableStoreAdapter;
  /** Queue construction options (config/clock/idGenerator) per transaction. */
  queueOptions?: DurableQueueSessionOptions;
  /** Bounded CAS retry attempts per request (default 8). */
  maxAttempts?: number;
}

export interface RelayHandlerDeps {
  /** Legacy in-memory wiring: mutations live in this queue only. */
  queue?: StoredQueue;
  /** Durable wiring: exactly one of `queue` / `durable` must be given. */
  durable?: DurableHandlerDeps;
  tokenChecker: TokenChecker;
}

export interface RelayHandler {
  fetch(request: Request, env: RelayEnv, ctx: ExecutionContextLike): Promise<Response>;
}

const ROUTE = /^\/v1\/queues\/([^/]+)\/(messages\/batch|messages|poll|ack|nack|stats)$/;

function jsonResponse(status: number, body: Record<string, unknown>): Response {
  return new Response(JSON.stringify(body), {
    status,
    headers: { "content-type": "application/json; charset=utf-8" },
  });
}

function errorResponse(error: RelayError): Response {
  const headers: Record<string, string> = {
    "content-type": "application/json; charset=utf-8",
  };
  if (error.status === 429) {
    headers["retry-after"] = "1";
  }
  return new Response(
    JSON.stringify({
      contractVersion: CONTRACT_VERSION,
      error: { code: error.code, message: error.message, retryable: error.retryable },
    }),
    { status: error.status, headers },
  );
}

function bearerToken(request: Request): string | null {
  const header = request.headers.get("authorization");
  if (header !== null) {
    const match = /^Bearer\s+(.+)$/i.exec(header.trim());
    return match === null ? null : match[1].trim();
  }
  return request.headers.get("x-relay-token");
}

async function readJsonBody(request: Request): Promise<Record<string, unknown>> {
  const text = await request.text();
  if (text.length === 0) {
    return {};
  }
  let parsed: unknown;
  try {
    parsed = JSON.parse(text);
  } catch {
    throw new RelayError("MALFORMED_JSON", 400, "request body is not valid JSON");
  }
  if (parsed === null || typeof parsed !== "object" || Array.isArray(parsed)) {
    throw new RelayError("INVALID_REQUEST", 400, "request body must be a JSON object");
  }
  return parsed as Record<string, unknown>;
}

function asEnqueueInput(value: unknown): EnqueueInput {
  if (value === null || typeof value !== "object" || Array.isArray(value)) {
    throw new RelayError("INVALID_PAYLOAD", 400, "message must be a JSON object");
  }
  const record = value as Record<string, unknown>;
  // Field types are validated by StoredQueue; pass through only known keys.
  return {
    payload: record.payload as string,
    idempotencyKey: record.idempotencyKey as string | undefined,
    ttlMs: record.ttlMs as number | undefined,
  };
}

function asIds(value: unknown): string[] {
  return value as string[];
}

interface QueueOutcome {
  status: number;
  body: Record<string, unknown>;
}

export function createRelayHandler(deps: RelayHandlerDeps): RelayHandler {
  const { tokenChecker } = deps;
  if ((deps.queue === undefined) === (deps.durable === undefined)) {
    throw new RelayError(
      "INVALID_REQUEST",
      500,
      "relay handler needs exactly one of queue / durable",
    );
  }
  const legacyQueue = deps.queue ?? null;
  const durable = deps.durable ?? null;

  function requireScope(request: Request, scope: TokenScope, queueName: string): void {
    if (!tokenChecker.check(bearerToken(request), scope, queueName)) {
      throw new RelayError("UNAUTHORIZED", 401, "missing or invalid token for this scope");
    }
  }


  /** One queue operation as a pure mutation + outcome; safe to re-run. */
  function execute(
    queue: StoredQueue,
    action: string,
    queueName: string,
    body: Record<string, unknown> | null,
  ): QueueOutcome {
    if (action === "stats") {
      return { status: 200, body: { contractVersion: CONTRACT_VERSION, stats: queue.stats(queueName) } };
    }
    const input = body ?? {};
    if (action === "messages") {
      const result = queue.enqueue(queueName, asEnqueueInput(input));
      return {
        status: result.deduplicated ? 200 : 201,
        body: {
          contractVersion: CONTRACT_VERSION,
          id: result.message.id,
          seq: result.message.seq,
          deduplicated: result.deduplicated,
          expiresAt: result.message.expiresAt,
        },
      };
    }
    if (action === "messages/batch") {
      if (!Array.isArray(input.messages)) {
        throw new RelayError("INVALID_PAYLOAD", 400, "batch body must carry a messages array");
      }
      const results = queue.enqueueBatch(
        queueName,
        input.messages.map((item: unknown) => asEnqueueInput(item)),
      );
      return {
        status: 201,
        body: {
          contractVersion: CONTRACT_VERSION,
          results: results.map((result) => ({
            id: result.message.id,
            seq: result.message.seq,
            deduplicated: result.deduplicated,
            expiresAt: result.message.expiresAt,
          })),
        },
      };
    }
    if (action === "poll") {
      const result = queue.poll(queueName, input.maxBatch as number | undefined);
      return {
        status: 200,
        body: {
          contractVersion: CONTRACT_VERSION,
          messages: result.messages.map((message) => ({
            id: message.id,
            seq: message.seq,
            payload: message.payload,
            idempotencyKey: message.idempotencyKey,
            enqueuedAt: message.enqueuedAt,
            expiresAt: message.expiresAt,
            deliveries: message.deliveries,
          })),
          expiredDropped: result.expiredDropped,
        },
      };
    }
    if (action === "ack" || action === "nack") {
      const result =
        action === "ack"
          ? queue.ack(queueName, asIds(input.ids))
          : queue.nack(queueName, asIds(input.ids), (input.delayMs as number | undefined) ?? 0);
      return {
        status: 200,
        body: {
          contractVersion: CONTRACT_VERSION,
          [action === "ack" ? "acked" : "nacked"]: result.acked,
          missing: result.missing,
        },
      };
    }
    throw new RelayError("NOT_FOUND", 404, "unknown route");
  }

  /**
   * Run one operation. Legacy mode mutates the injected queue. Durable
   * mode commits through transactDurable first and only then returns the
   * outcome: no state change is ever accepted without a durable commit,
   * and a discarded (conflicted) attempt's outcome is never returned.
   */
  async function run(
    action: string,
    queueName: string,
    body: Record<string, unknown> | null,
    ctx: ExecutionContextLike,
  ): Promise<Response> {
    if (legacyQueue !== null) {
      const outcome = execute(legacyQueue, action, queueName, body);
      if (action === "poll") {
        // Opportunistic expiry sweep off the response path, Workers-style.
        ctx.waitUntil(Promise.resolve().then(() => legacyQueue.sweepAll()));
      }
      return jsonResponse(outcome.status, outcome.body);
    }
    const wiring = durable as DurableHandlerDeps;
    try {
      const { result } = await transactDurable(
        wiring.adapter,
        (queue) => execute(queue, action, queueName, body),
        { ...(wiring.queueOptions ?? {}), maxAttempts: wiring.maxAttempts },
      );
      return jsonResponse(result.status, result.body);
    } catch (error) {
      if (error instanceof StoreConflictError) {
        throw new RelayError(
          "STORE_CONFLICT",
          409,
          "durable store conflict; retry the request",
          true,
        );
      }
      if (error instanceof RelayError && error.code === "STORE_UNAVAILABLE") {
        // Adapter-classified unavailability (e.g. a file-store lock
        // timeout, whose message carries a local filesystem path) is
        // normalized to the generic client message: status, code, and
        // retryability are preserved, internals are not leaked.
        throw new RelayError(
          "STORE_UNAVAILABLE",
          503,
          "durable store unavailable; nothing was accepted",
          true,
        );
      }
      if (error instanceof RelayError) {
        throw error;
      }
      throw new RelayError(
        "STORE_UNAVAILABLE",
        503,
        "durable store unavailable; nothing was accepted",
        true,
      );
    }
  }

  async function handle(request: Request, ctx: ExecutionContextLike): Promise<Response> {
    const url = new URL(request.url);

    // Public health: success/failure only, no fill level, no exact version
    // (M-010 R4). Everything else requires a scoped token.
    if (url.pathname === "/health") {
      if (request.method !== "GET") {
        throw new RelayError("METHOD_NOT_ALLOWED", 405, "health requires GET");
      }
      return jsonResponse(200, { ok: true });
    }

    const match = ROUTE.exec(url.pathname);
    if (match === null) {
      throw new RelayError("NOT_FOUND", 404, "unknown route");
    }
    const queueName = decodeURIComponent(match[1]);
    const action = match[2];

    if (action === "stats") {
      if (request.method !== "GET") {
        throw new RelayError("METHOD_NOT_ALLOWED", 405, "stats requires GET");
      }
      requireScope(request, "admin", queueName);
      return run(action, queueName, null, ctx);
    }

    if (request.method !== "POST") {
      throw new RelayError("METHOD_NOT_ALLOWED", 405, `${action} requires POST`);
    }

    const scope: TokenScope =
      action === "poll" ? "poll" : action === "ack" || action === "nack" ? "ack" : "enqueue";
    requireScope(request, scope, queueName);
    const body = await readJsonBody(request);
    return run(action, queueName, body, ctx);

    throw new RelayError("NOT_FOUND", 404, "unknown route");
  }

  return {
    async fetch(request: Request, _env: RelayEnv, ctx: ExecutionContextLike): Promise<Response> {
      try {
        return await handle(request, ctx);
      } catch (error) {
        if (error instanceof RelayError) {
          return errorResponse(error);
        }
        return errorResponse(new RelayError("INVALID_REQUEST", 500, "internal relay error"));
      }
    },
  };
}

/**
 * Default Workers-style entry point. Tokens come from env bindings; with no
 * tokens configured every protected route denies (fail closed). The queue
 * is in-memory per isolate: a real deployment injects a
 * DurableStoreAdapter via createRelayHandler({ durable }) so every
 * mutation commits before it is accepted (provider durability itself
 * remains NOT TESTED here).
 */
let defaultHandler: RelayHandler | null = null;
let defaultEnvKey = "";

export default {
  async fetch(request: Request, env: RelayEnv, ctx: ExecutionContextLike): Promise<Response> {
    const envKey = [
      env.RELAY_ENQUEUE_TOKEN ?? "",
      env.RELAY_POLL_TOKEN ?? "",
      env.RELAY_ACK_TOKEN ?? "",
      env.RELAY_ADMIN_TOKEN ?? "",
    ].join("\u0000");
    if (defaultHandler === null || envKey !== defaultEnvKey) {
      const hasAnyToken = envKey.replaceAll("\u0000", "").length > 0;
      defaultHandler = createRelayHandler({
        queue: new StoredQueue(),
        tokenChecker: hasAnyToken
          ? new StaticTokenChecker({
              enqueue: env.RELAY_ENQUEUE_TOKEN,
              poll: env.RELAY_POLL_TOKEN,
              ack: env.RELAY_ACK_TOKEN,
              admin: env.RELAY_ADMIN_TOKEN,
            })
          : denyAllTokenChecker,
      });
      defaultEnvKey = envKey;
    }
    return defaultHandler.fetch(request, env, ctx);
  },
};
