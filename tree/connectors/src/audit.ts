import { createHash } from "node:crypto";
import type { Capability, PolicyOutcome } from "./types.ts";

export interface AuditInput {
  actorId: string;
  connectorId: string;
  capability: Capability;
  outcome: PolicyOutcome;
  rule: string;
  reasons: string[];
  /**
   * Optional context. Only ALLOWED_DETAIL_KEYS with their closed value shapes are
   * stored (see sanitizeDetails); free-form details are dropped before
   * hashing so no secret value can reach the log under any key.
   */
  details?: Record<string, unknown>;
}

export interface AuditEntry extends AuditInput {
  seq: number;
  /** ISO timestamp from the log's clock. */
  at: string;
  prevHash: string;
  hash: string;
}

const SECRET_KEY =
  /(secret|token|password|passwd|credential|authorization|auth|cookie|api[_-]?key|private[_-]?key|session|bearer|key)/i;
const BEARER = /\bBearer\s+[A-Za-z0-9._~+/=-]+/gi;
export const GENESIS_HASH = "0".repeat(64);

const SENSITIVE_QUERY =
  /([?&](?:token|access_token|api[_-]?key|key|auth|secret|password|session|signature)=)[^&\s"']+/gi;
const KEY_LIKE =
  /\b(?:sk-[A-Za-z0-9_-]{8,}|ghp_[A-Za-z0-9]{20,}|AKIA[0-9A-Z]{16}|xox[baprs]-[A-Za-z0-9-]{10,})\b/g;
const LABELLED_SECRET =
  /\b(?:auth|bearer|token|secret|password|api[_-]?key|key)\s*[:=]\s*\S+/gi;

/** Scrub secret-shaped substrings out of a free-form string. */
export function scrubString(value: string): string {
  return value
    .replace(BEARER, "Bearer [REDACTED]")
    .replace(SENSITIVE_QUERY, "$1[REDACTED]")
    .replace(KEY_LIKE, "[REDACTED]")
    .replace(LABELLED_SECRET, "[REDACTED]");
}

/**
 * Recursively redact secret-looking keys and secret-shaped strings.
 * This is defence in depth for display/export paths; what the log itself
 * stores is narrower still (see sanitizeDetails).
 */
export function redactDetails(value: unknown): unknown {
  if (typeof value === "string") return scrubString(value);
  if (Array.isArray(value)) return value.map(redactDetails);
  if (value && typeof value === "object") {
    const out: Record<string, unknown> = {};
    for (const [key, v] of Object.entries(value as Record<string, unknown>)) {
      out[key] = SECRET_KEY.test(key) ? "[REDACTED]" : redactDetails(v);
    }
    return out;
  }
  return value;
}

/**
 * The only detail keys an audit entry may store. Free-form details are
 * not stored at all: a secret under an innocent key ("note"), inside
 * free text, or in a URL query would otherwise be hashed and kept
 * verbatim, breaking "no secret value in any log" (I-12 AC-13/AC-24).
 * The entry's own fields already record who did what and the verdict;
 * details may only add these known, non-secret measurements/labels.
 */
export const ALLOWED_DETAIL_KEYS = new Set([
  "amount",
  "bytes",
  "channel",
  "code",
  "count",
  "currency",
  "durationMs",
  "method",
  "status",
]);

/**
 * Closed value sets for the string-labelled detail keys. A short
 * enum-shaped string is NOT enough: a random-looking tag under an
 * allowed key (e.g. status: "x9f3ka") could itself be a secret or an
 * identifier, so only these known values may be stored, exactly as
 * written (case-sensitive). Extending a set is a code change reviewed
 * like any other, never a caller-supplied value. A value outside its
 * set is replaced with "[REDACTED]", so its presence is recorded
 * without its content reaching the log.
 */
export const ALLOWED_DETAIL_VALUES: Readonly<Record<string, ReadonlySet<string>>> = {
  status: new Set([
    "ok", "success", "succeeded", "sent", "delivered", "visible",
    "pending", "queued", "completed", "partial", "failed", "error",
    "blocked", "denied", "allowed", "asked", "cancelled", "canceled",
    "expired", "revoked",
  ]),
  code: new Set([
    "ok", "not_found", "unauthorized", "forbidden", "rate_limited",
    "timeout", "network_error", "validation_error", "conflict",
    "client_error", "server_error", "quota_exceeded", "expired",
    "revoked", "unavailable",
  ]),
  method: new Set([
    "GET", "POST", "PUT", "PATCH", "DELETE", "HEAD", "OPTIONS",
  ]),
  channel: new Set([
    "email", "sms", "push", "chat", "webhook", "voice", "in_app",
    "api", "cli", "web", "mobile", "system",
  ]),
  // Known ISO 4217 codes this lane records; an unlisted currency is
  // redacted rather than stored, so the amount survives without an
  // arbitrary three-letter tag riding along.
  currency: new Set([
    "EGP", "USD", "EUR", "GBP", "SAR", "AED", "KWD", "QAR", "BHD",
    "OMR", "JOD", "LBP", "SYP", "IQD", "YER", "LYD", "TND", "MAD",
    "DZD", "SDG", "CHF", "JPY", "CNY", "INR", "CAD", "AUD",
  ]),
};

/** Detail keys whose value is a measurement, stored as a finite number. */
const NUMERIC_DETAIL_KEYS = new Set(["amount", "bytes", "count", "durationMs"]);

/**
 * Reduce caller-supplied details to what may be stored: allowlisted keys
 * only, each with its own closed shape. Numeric keys take a finite
 * number; `code` also takes an integer HTTP status (100-599); the
 * string-labelled keys (status/code/method/channel/currency) take only
 * the known values in ALLOWED_DETAIL_VALUES, exactly as written.
 * Anything else under an allowed key — a random tag, free text, a
 * boolean, null — is replaced with "[REDACTED]", never stored; nested
 * objects and arrays are dropped. Every other key is dropped, not
 * placeholdered, so neither its name nor its value reaches the log.
 */
export function sanitizeDetails(
  details: Record<string, unknown>,
): Record<string, unknown> {
  const out: Record<string, unknown> = {};
  for (const [key, v] of Object.entries(details)) {
    if (!ALLOWED_DETAIL_KEYS.has(key)) continue;
    if (NUMERIC_DETAIL_KEYS.has(key)) {
      out[key] = typeof v === "number" && Number.isFinite(v) ? v : "[REDACTED]";
    } else if (key === "code" && typeof v === "number") {
      out[key] = Number.isInteger(v) && v >= 100 && v <= 599 ? v : "[REDACTED]";
    } else if (typeof v === "string" && ALLOWED_DETAIL_VALUES[key]?.has(v)) {
      out[key] = v;
    } else if (v !== undefined && typeof v !== "object" && typeof v !== "function") {
      // A primitive of the wrong shape/value for its key: record that
      // something was supplied, never what it was.
      out[key] = "[REDACTED]";
    }
    // Objects/arrays/undefined/functions under an allowed key: dropped.
  }
  return out;
}

/** Deterministic JSON: object keys sorted at every depth. */
export function canonicalJson(value: unknown): string {
  if (value === null || typeof value !== "object") return JSON.stringify(value) ?? "null";
  if (Array.isArray(value)) return `[${value.map(canonicalJson).join(",")}]`;
  const entries = Object.entries(value as Record<string, unknown>)
    .filter(([, v]) => v !== undefined)
    .sort(([a], [b]) => a.localeCompare(b));
  return `{${entries.map(([k, v]) => `${JSON.stringify(k)}:${canonicalJson(v)}`).join(",")}}`;
}

function hashEntry(entry: Omit<AuditEntry, "hash">): string {
  return createHash("sha256").update(canonicalJson(entry), "utf8").digest("hex");
}

export interface ChainVerdict {
  ok: boolean;
  /** First sequence number that failed verification, when not ok. */
  atSeq?: number;
  reason?: string;
}

/**
 * Append-only, hash-chained audit log. Each entry hashes its content plus
 * the previous entry's hash, so editing, deleting, or reordering history
 * breaks verification. The log holds no credentials: caller details are
 * reduced to an allowlist of known non-secret keys (sanitizeDetails)
 * before they are hashed or stored; free-form text is never stored.
 */
export class AuditLog {
  readonly #entries: AuditEntry[] = [];
  readonly #clock: () => Date;

  constructor(options: { clock?: () => Date } = {}) {
    this.#clock = options.clock ?? (() => new Date());
  }

  append(input: AuditInput): AuditEntry {
    const prev = this.#entries[this.#entries.length - 1];
    const base: Omit<AuditEntry, "hash"> = {
      seq: this.#entries.length + 1,
      at: this.#clock().toISOString(),
      actorId: input.actorId,
      connectorId: input.connectorId,
      capability: input.capability,
      outcome: input.outcome,
      rule: input.rule,
      reasons: [...input.reasons],
      ...(() => {
        if (!input.details) return {};
        const stored = sanitizeDetails(input.details);
        return Object.keys(stored).length > 0 ? { details: stored } : {};
      })(),
      prevHash: prev ? prev.hash : GENESIS_HASH,
    };
    const entry: AuditEntry = { ...base, hash: hashEntry(base) };
    this.#entries.push(entry);
    return structuredClone(entry);
  }

  /** Defensive copies; mutating them cannot rewrite the log. */
  entries(): AuditEntry[] {
    return structuredClone(this.#entries);
  }

  get length(): number {
    return this.#entries.length;
  }

  query(filter: {
    connectorId?: string;
    actorId?: string;
    outcome?: PolicyOutcome;
    sinceSeq?: number;
  } = {}): AuditEntry[] {
    return this.entries().filter(
      (e) =>
        (filter.connectorId === undefined || e.connectorId === filter.connectorId) &&
        (filter.actorId === undefined || e.actorId === filter.actorId) &&
        (filter.outcome === undefined || e.outcome === filter.outcome) &&
        (filter.sinceSeq === undefined || e.seq >= filter.sinceSeq),
    );
  }

  verify(): ChainVerdict {
    return AuditLog.verifyChain(this.#entries);
  }

  static verifyChain(entries: readonly AuditEntry[]): ChainVerdict {
    let prevHash = GENESIS_HASH;
    for (let i = 0; i < entries.length; i++) {
      const entry = entries[i] as AuditEntry;
      if (entry.seq !== i + 1) return { ok: false, atSeq: entry.seq, reason: "sequence_gap" };
      if (entry.prevHash !== prevHash) {
        return { ok: false, atSeq: entry.seq, reason: "prev_hash_mismatch" };
      }
      const { hash, ...rest } = entry;
      if (hashEntry(rest) !== hash) {
        return { ok: false, atSeq: entry.seq, reason: "hash_mismatch" };
      }
      prevHash = hash;
    }
    return { ok: true };
  }

  toJSONL(): string {
    return this.#entries.map((e) => JSON.stringify(e)).join("\n") + (this.#entries.length ? "\n" : "");
  }

  /** Parse JSONL produced by toJSONL; refuses a chain that does not verify. */
  static fromJSONL(text: string, options: { clock?: () => Date } = {}): AuditLog {
    const entries = text
      .split("\n")
      .filter((line) => line.trim().length > 0)
      .map((line) => JSON.parse(line) as AuditEntry);
    const verdict = AuditLog.verifyChain(entries);
    if (!verdict.ok) {
      throw new Error(`audit chain does not verify at seq ${verdict.atSeq}: ${verdict.reason}`);
    }
    const log = new AuditLog(options);
    log.#entries.push(...structuredClone(entries));
    return log;
  }
}
