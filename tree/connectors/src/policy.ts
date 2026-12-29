import { normalizeHost, type ConnectorRegistry } from "./registry.ts";
import type { AuditLog } from "./audit.ts";
import type {
  ActionRequest,
  ApprovalGrant,
  Capability,
  ConnectorDefinition,
  PolicyDecision,
  PolicyOptions,
  PolicyOutcome,
  RiskLevel,
} from "./types.ts";

const BASE_RISK: Record<Capability, RiskLevel> = {
  read: "low",
  write: "medium",
  send: "high",
  delete: "critical",
  admin: "critical",
  spend: "critical",
};
const RISK_ORDER: RiskLevel[] = ["low", "medium", "high", "critical"];

export function riskOf(request: ActionRequest): RiskLevel {
  let risk = BASE_RISK[request.capability];
  const raise = (floor: RiskLevel) => {
    if (RISK_ORDER.indexOf(floor) > RISK_ORDER.indexOf(risk)) risk = floor;
  };
  if (request.externalSend || request.sharesPrivateData) raise("high");
  if (request.destructive || request.spendsMoney) raise("critical");
  return risk;
}

function toTime(value: string | number | Date | undefined): number {
  if (value === undefined) return Date.now();
  const t = value instanceof Date ? value.getTime() : new Date(value).getTime();
  return Number.isNaN(t) ? Number.NaN : t;
}

/**
 * Extract a bare host from a bare host or https URL; flags plain http and
 * embedded userinfo. Userinfo is reported, never silently stripped into an
 * allow: "https://user:pass@api.example.com" carries a credential in the
 * URL and is blocked by the caller, and "https://expected@evil.example"
 * resolves to the real host after the last "@" so it cannot spoof.
 */
export function parseTargetHost(raw: string): {
  host: string;
  insecure: boolean;
  hasUserinfo: boolean;
} {
  const trimmed = raw.trim();
  if (/^http:\/\//i.test(trimmed)) {
    const authority = trimmed.slice(7).split(/[/?#]/)[0] ?? "";
    return {
      host: normalizeHost(authority.slice(authority.lastIndexOf("@") + 1)),
      insecure: true,
      hasUserinfo: authority.includes("@"),
    };
  }
  const withoutScheme = trimmed.replace(/^https:\/\//i, "");
  const authority = withoutScheme.split(/[/?#]/)[0] ?? "";
  const hasUserinfo = authority.includes("@");
  const host = hasUserinfo ? authority.slice(authority.lastIndexOf("@") + 1) : authority;
  return { host: normalizeHost(host), insecure: false, hasUserinfo };
}

function hasValidGrant(
  grants: ApprovalGrant[] | undefined,
  request: ActionRequest,
  now: number,
): boolean {
  if (!grants) return false;
  return grants.some(
    (g) =>
      g.connectorId === request.connectorId &&
      g.capability === request.capability &&
      g.actorId === request.actor.id &&
      toTime(g.expiresAt) > now,
  );
}

/**
 * Decide whether an action may proceed. Rule order is fixed and total:
 * hard blocks (unknown/undeclared/containment/host) beat everything,
 * hard asks (spend/delete/admin/external send/private data) beat grants
 * and connector-declared policy, and only then do soft defaults apply.
 * Connector-declared policy may tighten (block/ask) but never loosen:
 * a declared "allow" widens nothing. A connector definition or a grant
 * can therefore never widen the owner's boundary.
 */
export function evaluateAction(
  definition: ConnectorDefinition | undefined,
  request: ActionRequest,
  options: PolicyOptions,
): PolicyDecision {
  const now = toTime(options.now);
  const decide = (outcome: PolicyOutcome, rule: string, reasons: string[]): PolicyDecision => ({
    outcome,
    connectorId: request.connectorId,
    capability: request.capability,
    actorId: request.actor.id,
    reasons,
    rule,
    risk: riskOf(request),
  });

  if (!definition || definition.id !== request.connectorId) {
    return decide("block", "unknown_connector", ["connector_not_registered"]);
  }
  if (!definition.capabilities.includes(request.capability)) {
    return decide("block", "capability_not_declared", ["capability_not_declared"]);
  }

  const { actor } = request;
  const isOwner = actor.role === "owner" && actor.id === options.ownerId;
  const isOwnersAgent = actor.role === "agent" && actor.ownerId === options.ownerId;
  const onOwnerSide = isOwner || isOwnersAgent;

  // --- Owner-only containment -------------------------------------------
  if (actor.role === "agent" && actor.ownerId !== undefined && actor.ownerId !== options.ownerId) {
    return decide("block", "cross_owner_containment", ["agent_belongs_to_another_owner"]);
  }
  if (actor.role === "owner" && actor.id !== options.ownerId) {
    return decide("block", "cross_owner_containment", ["different_owner"]);
  }
  if (definition.ownerOnly && !onOwnerSide) {
    return decide("block", "owner_only_containment", ["connector_is_owner_only"]);
  }
  if (!onOwnerSide) {
    const publicRead =
      definition.visibility === "public" &&
      request.capability === "read" &&
      !request.sharesPrivateData &&
      !request.externalSend;
    if (!publicRead) {
      return decide("block", "outside_owner_boundary", ["actor_outside_owner_boundary"]);
    }
  }

  // --- Host allowlist ----------------------------------------------------
  // An external send must name a target host on the exact allowlist, always:
  // a local-only connector (hosts: []) makes no outbound calls, so an
  // external send from it with no target is a hard block, not an ask the
  // owner (or a grant) could approve into existence.
  if (request.targetHost !== undefined) {
    const { host, insecure, hasUserinfo } = parseTargetHost(request.targetHost);
    if (insecure) return decide("block", "insecure_host", ["plain_http_not_allowed"]);
    if (hasUserinfo) {
      return decide("block", "host_userinfo_not_allowed", ["target_host_carries_userinfo"]);
    }
    if (!definition.hosts.includes(host)) {
      return decide("block", "host_not_allowlisted", [`host_not_allowlisted:${host}`]);
    }
  } else if (request.externalSend) {
    return decide("block", "host_not_allowlisted", ["external_send_without_allowlisted_host"]);
  }

  // --- Connector-declared block -----------------------------------------
  const declared = definition.policy?.[request.capability];
  if (declared === "block") {
    return decide("block", "connector_policy", ["connector_policy_block"]);
  }

  // --- Hard asks: never satisfied by a grant or declared policy ---------
  const hardAsk: string[] = [];
  if (request.capability === "spend" || request.spendsMoney) hardAsk.push("spending_needs_owner");
  if (request.capability === "delete" || request.destructive) hardAsk.push("destructive_needs_owner");
  if (request.capability === "admin") hardAsk.push("admin_needs_owner");
  if (request.externalSend) hardAsk.push("external_send_needs_owner");
  if (request.sharesPrivateData) hardAsk.push("private_data_needs_owner");
  if (hardAsk.length > 0) {
    // The owner acting directly is the approver for admin/external/private,
    // but spending and destruction still ask, as a confirmation step.
    const ownerMustConfirm = hardAsk.some(
      (r) => r === "spending_needs_owner" || r === "destructive_needs_owner",
    );
    if (isOwner && !ownerMustConfirm) {
      return decide("allow", "owner_direct", ["owner_is_the_approver"]);
    }
    return decide("ask", "hard_ask", hardAsk);
  }

  // --- Soft asks: a valid, unexpired grant can satisfy these ------------
  const softAsk: string[] = [];
  if (request.capability === "send") softAsk.push("send_needs_owner");
  // Declared policy may only tighten (block/ask above); a declared "allow"
  // never loosens a soft default. Widening past the narrowest default is
  // the owner's explicit act (a grant, or approving the ask), never a
  // value a connector definition can assert about itself.
  if (request.capability === "write" && !isOwner) {
    softAsk.push("write_needs_owner");
  }
  if (declared === "ask") softAsk.push("connector_policy_ask");
  if (softAsk.length > 0) {
    if (hasValidGrant(options.grants, request, now)) {
      return decide("allow", "approval_grant", ["valid_approval_grant", ...softAsk]);
    }
    return decide("ask", declared === "ask" && softAsk.length === 1 ? "connector_policy" : "soft_ask", softAsk);
  }

  return decide("allow", "default", [
    request.capability === "read" ? "read_within_boundary" : "owner_write",
  ]);
}

export function evaluateWithRegistry(
  registry: ConnectorRegistry,
  request: ActionRequest,
  options: PolicyOptions,
): PolicyDecision {
  return evaluateAction(registry.get(request.connectorId), request, options);
}

/** Evaluate and append the decision to the audit log in one step. */
export function evaluateAndAudit(
  registry: ConnectorRegistry,
  audit: AuditLog,
  request: ActionRequest,
  options: PolicyOptions,
  details?: Record<string, unknown>,
): PolicyDecision {
  const decision = evaluateWithRegistry(registry, request, options);
  audit.append({
    actorId: request.actor.id,
    connectorId: request.connectorId,
    capability: request.capability,
    outcome: decision.outcome,
    rule: decision.rule,
    reasons: decision.reasons,
    ...(details ? { details } : {}),
  });
  return decision;
}
