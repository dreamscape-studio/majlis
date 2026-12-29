// Token-check interface for the relay. No real secrets live in this code:
// a deployment injects its own checker (or env-provided tokens) and each
// scope (enqueue / poll / ack / admin) can be rotated or revoked on its own,
// per M-010 section 8 (separately scoped keys).
import type { TokenScope } from "./types.ts";

export interface TokenChecker {
  /**
   * Return true only if `token` may perform `scope` on `queue`.
   * Implementations must fail closed: unknown scope, missing token, or a
   * queue the token is not bound to all return false.
   */
  check(token: string | null, scope: TokenScope, queue: string): boolean;
}

const encoder = new TextEncoder();

/**
 * Constant-time string comparison. Always scans the longer input and folds
 * the length difference into the result, so timing does not reveal where
 * two tokens first differ. Empty/missing values never match.
 */
export function constantTimeEqual(a: string | null, b: string | null): boolean {
  if (a === null || b === null || a.length === 0 || b.length === 0) {
    return false;
  }
  const left = encoder.encode(a);
  const right = encoder.encode(b);
  let diff = left.length ^ right.length;
  const length = Math.max(left.length, right.length);
  for (let i = 0; i < length; i += 1) {
    const l = i < left.length ? left[i] : 0;
    const r = i < right.length ? right[i] : 0;
    diff |= l ^ r;
  }
  return diff === 0;
}

export type ScopedTokens = Partial<Record<TokenScope, string>>;

/**
 * Checker backed by one token per scope, supplied by the caller (in a real
 * deployment: from the platform's secret store, never from source). A scope
 * with no configured token is always denied. Every configured scope is
 * compared on every call so the work done does not depend on which scope
 * was requested.
 */
export class StaticTokenChecker implements TokenChecker {
  private readonly tokens: ScopedTokens;

  constructor(tokens: ScopedTokens) {
    this.tokens = { ...tokens };
  }

  check(token: string | null, scope: TokenScope, _queue: string): boolean {
    const scopes: TokenScope[] = ["enqueue", "poll", "ack", "admin"];
    let matched = false;
    for (const candidate of scopes) {
      const expected = this.tokens[candidate] ?? null;
      const equal = constantTimeEqual(token, expected);
      if (candidate === scope && equal) {
        matched = true;
      }
    }
    return matched;
  }
}

/** Denies everything; the fail-closed default when no tokens are configured. */
export const denyAllTokenChecker: TokenChecker = {
  check(): boolean {
    return false;
  },
};
