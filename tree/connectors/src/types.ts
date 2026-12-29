/**
 * Core types for the Majlis connector registry / policy / audit lane (I-06).
 *
 * A connector is a declared capability surface (what it may do, which hosts
 * it may talk to, how it authenticates). Nothing in this package performs
 * network I/O, holds a credential, or talks to a real provider: it decides
 * whether an action may proceed (`allow` / `ask` / `block`) and records the
 * decision in a tamper-evident audit log.
 */

export const CAPABILITIES = [
  "read",
  "write",
  "send",
  "delete",
  "admin",
  "spend",
] as const;
export type Capability = (typeof CAPABILITIES)[number];

export type PolicyOutcome = "allow" | "ask" | "block";
export type RiskLevel = "low" | "medium" | "high" | "critical";
export type AuthKind = "none" | "api_key" | "oauth" | "session";

/**
 * Who is attempting an action.
 * - `owner`: the person who owns the workspace/connectors.
 * - `agent`: an agent acting for an owner; `ownerId` names that owner.
 * - `member`: another human in a shared space (not the owner).
 * - `external`: anyone/anything outside the owner's boundary.
 */
export type ActorRole = "owner" | "agent" | "member" | "external";
export interface Actor {
  id: string;
  role: ActorRole;
  /** For agents: the owner they act for. Required for containment checks. */
  ownerId?: string;
}

export interface ConnectorDefinition {
  /** Stable slug, e.g. "pachat", "gmail", "calendar". */
  id: string;
  name: string;
  provider: string;
  /** Semver-ish version of the connector definition itself. */
  version: string;
  capabilities: Capability[];
  /**
   * Exact hostnames (optionally host:port) this connector may contact.
   * Empty means it makes no outbound calls (local-only connector).
   * Wildcards are rejected on purpose: an allowlist you cannot enumerate
   * is not an allowlist.
   */
  hosts: string[];
  auth: AuthKind;
  /**
   * Owner-only containment: only the owner and the owner's own agents may
   * use this connector at all, whatever the capability.
   */
  ownerOnly?: boolean;
  /** `public` lets outsiders use `read` only; default is `private`. */
  visibility?: "private" | "public";
  /**
   * Per-capability tightening declared for the connector. Only "block"
   * and "ask" have effect; a declared "allow" is ignored and loosens
   * nothing, soft defaults included. Widening past the narrowest
   * default is the owner's explicit act (an approval grant or approving
   * an ask), so a definition a connector supplies about itself can
   * never grant itself wider access (I-12 AC-02/AC-09).
   */
  policy?: Partial<Record<Capability, PolicyOutcome>>;
  description?: string;
}

export interface ActionRequest {
  connectorId: string;
  capability: Capability;
  actor: Actor;
  /** Host the action would contact, bare or as an https:// URL. */
  targetHost?: string;
  /** The action destroys or irreversibly changes data. */
  destructive?: boolean;
  /** The action sends/publishes outside the owner's boundary. */
  externalSend?: boolean;
  /** The action spends money or commits the owner to pay. */
  spendsMoney?: boolean;
  /** The action would expose the owner's private data to someone else. */
  sharesPrivateData?: boolean;
}

export interface ApprovalGrant {
  connectorId: string;
  capability: Capability;
  actorId: string;
  /** ISO timestamp, epoch ms, or Date. Expired grants satisfy nothing. */
  expiresAt: string | number | Date;
}

export interface PolicyOptions {
  /** The owner whose boundary actions are evaluated against. */
  ownerId: string;
  grants?: ApprovalGrant[];
  /** Injectable clock for grant expiry; defaults to the real clock. */
  now?: string | number | Date;
}

export interface PolicyDecision {
  outcome: PolicyOutcome;
  connectorId: string;
  capability: Capability;
  actorId: string;
  /** Stable machine-readable reason codes, most significant first. */
  reasons: string[];
  /** The rule that decided the outcome. */
  rule: string;
  risk: RiskLevel;
}

export class ConnectorError extends Error {
  readonly code: string;
  constructor(code: string, message: string) {
    super(message);
    this.name = "ConnectorError";
    this.code = code;
  }
}
