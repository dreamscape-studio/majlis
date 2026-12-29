import {
  CAPABILITIES,
  ConnectorError,
  type Capability,
  type ConnectorDefinition,
  type PolicyOutcome,
} from "./types.ts";

const ID_RE = /^[a-z][a-z0-9_-]{1,63}$/;
const VERSION_RE = /^\d+\.\d+\.\d+(?:[-+][0-9A-Za-z-.]+)?$/;
const HOST_RE =
  /^(?=.{1,253}$)(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)*[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?(?::\d{1,5})?$/i;
const AUTH_KINDS = new Set(["none", "api_key", "oauth", "session"]);
const OUTCOMES = new Set<PolicyOutcome>(["allow", "ask", "block"]);

function fail(code: string, message: string): never {
  throw new ConnectorError(code, message);
}

export function normalizeHost(raw: string): string {
  return raw.trim().toLowerCase().replace(/\.$/, "");
}

/** Validate a definition; returns a frozen defensive copy. */
export function validateDefinition(
  def: ConnectorDefinition,
): ConnectorDefinition {
  if (!def || typeof def !== "object") fail("invalid_definition", "definition must be an object");
  if (!ID_RE.test(def.id ?? "")) fail("invalid_id", `connector id must be a slug: ${String(def.id)}`);
  if (!def.name?.trim()) fail("invalid_name", "connector name is required");
  if (!def.provider?.trim()) fail("invalid_provider", "connector provider is required");
  if (!VERSION_RE.test(def.version ?? "")) fail("invalid_version", `version must be semver-ish: ${String(def.version)}`);
  if (!Array.isArray(def.capabilities) || def.capabilities.length === 0) {
    fail("invalid_capabilities", "at least one capability is required");
  }
  const seen = new Set<string>();
  for (const cap of def.capabilities) {
    if (!(CAPABILITIES as readonly string[]).includes(cap)) {
      fail("invalid_capability", `unknown capability: ${String(cap)}`);
    }
    if (seen.has(cap)) fail("duplicate_capability", `duplicate capability: ${cap}`);
    seen.add(cap);
  }
  if (!Array.isArray(def.hosts)) fail("invalid_hosts", "hosts must be an array");
  const hosts: string[] = [];
  for (const raw of def.hosts) {
    if (typeof raw !== "string") fail("invalid_host", "host must be a string");
    const host = normalizeHost(raw);
    if (host.includes("*")) fail("wildcard_host", `wildcard hosts are not allowed: ${raw}`);
    if (host.includes("://") || host.includes("/") || host.includes("@")) {
      fail("invalid_host", `host must be a bare hostname, not a URL: ${raw}`);
    }
    if (!HOST_RE.test(host)) fail("invalid_host", `invalid hostname: ${raw}`);
    if (!host.includes(".") && host !== "localhost" && !host.startsWith("localhost:")) {
      fail("invalid_host", `hostname must be fully qualified or localhost: ${raw}`);
    }
    if (!hosts.includes(host)) hosts.push(host);
  }
  if (!AUTH_KINDS.has(def.auth)) fail("invalid_auth", `unknown auth kind: ${String(def.auth)}`);
  if (def.visibility !== undefined && def.visibility !== "private" && def.visibility !== "public") {
    fail("invalid_visibility", `unknown visibility: ${String(def.visibility)}`);
  }
  let policy: ConnectorDefinition["policy"];
  if (def.policy !== undefined) {
    policy = {};
    for (const [cap, outcome] of Object.entries(def.policy)) {
      if (!(CAPABILITIES as readonly string[]).includes(cap)) {
        fail("invalid_policy_capability", `policy for unknown capability: ${cap}`);
      }
      if (!OUTCOMES.has(outcome as PolicyOutcome)) {
        fail("invalid_policy_outcome", `policy outcome must be allow/ask/block: ${String(outcome)}`);
      }
      policy[cap as Capability] = outcome as PolicyOutcome;
    }
    Object.freeze(policy);
  }
  const copy: ConnectorDefinition = {
    ...def,
    capabilities: Object.freeze([...def.capabilities]) as Capability[],
    hosts: Object.freeze(hosts) as string[],
    ...(policy ? { policy } : {}),
  };
  return Object.freeze(copy);
}

/**
 * In-memory registry of connector definitions. Registration is explicit:
 * an unregistered connector can do nothing (policy blocks it), and a
 * duplicate id is an error unless the caller asks to replace, so one
 * connector cannot silently shadow another.
 */
export class ConnectorRegistry {
  readonly #byId = new Map<string, ConnectorDefinition>();

  register(def: ConnectorDefinition, options: { replace?: boolean } = {}): ConnectorDefinition {
    const validated = validateDefinition(def);
    if (this.#byId.has(validated.id) && !options.replace) {
      fail("duplicate_connector", `connector already registered: ${validated.id}`);
    }
    this.#byId.set(validated.id, validated);
    return validated;
  }

  unregister(id: string): boolean {
    return this.#byId.delete(id);
  }

  get(id: string): ConnectorDefinition | undefined {
    return this.#byId.get(id);
  }

  has(id: string): boolean {
    return this.#byId.has(id);
  }

  /** All definitions, sorted by id for deterministic output. */
  list(): ConnectorDefinition[] {
    return [...this.#byId.values()].sort((a, b) => a.id.localeCompare(b.id));
  }

  findByCapability(capability: Capability): ConnectorDefinition[] {
    return this.list().filter((d) => d.capabilities.includes(capability));
  }

  findByHost(host: string): ConnectorDefinition[] {
    const wanted = normalizeHost(host);
    return this.list().filter((d) => d.hosts.includes(wanted));
  }

  get size(): number {
    return this.#byId.size;
  }
}
