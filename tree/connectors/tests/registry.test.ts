import { test } from "node:test";
import assert from "node:assert/strict";
import { ConnectorRegistry, validateDefinition } from "../src/registry.ts";
import { ConnectorError, type ConnectorDefinition } from "../src/types.ts";

const base: ConnectorDefinition = {
  id: "pachat",
  name: "Pachat",
  provider: "pachat.ai",
  version: "1.0.0",
  capabilities: ["read", "send"],
  hosts: ["pachat.ai"],
  auth: "api_key",
  ownerOnly: true,
};

test("registers and retrieves a valid definition", () => {
  const r = new ConnectorRegistry();
  const stored = r.register(base);
  assert.equal(r.size, 1);
  assert.equal(r.get("pachat")?.name, "Pachat");
  assert.equal(stored.hosts[0], "pachat.ai");
  assert.ok(Object.isFrozen(stored));
});

test("duplicate id is rejected unless replace is explicit", () => {
  const r = new ConnectorRegistry();
  r.register(base);
  assert.throws(
    () => r.register(base),
    (e: unknown) => e instanceof ConnectorError && e.code === "duplicate_connector",
  );
  r.register({ ...base, version: "1.1.0" }, { replace: true });
  assert.equal(r.get("pachat")?.version, "1.1.0");
  assert.equal(r.size, 1);
});

test("rejects bad ids, versions, capabilities and auth kinds", () => {
  assert.throws(() => validateDefinition({ ...base, id: "Pachat!" }), /slug/);
  assert.throws(() => validateDefinition({ ...base, version: "v1" }), /semver/);
  assert.throws(() => validateDefinition({ ...base, capabilities: [] }), /at least one/);
  assert.throws(
    () => validateDefinition({ ...base, capabilities: ["read", "read"] }),
    /duplicate capability/,
  );
  assert.throws(
    () => validateDefinition({ ...base, capabilities: ["teleport" as never] }),
    /unknown capability/,
  );
  assert.throws(() => validateDefinition({ ...base, auth: "magic" as never }), /auth/);
});

test("hosts must be exact bare hostnames: no wildcards, URLs or userinfo", () => {
  assert.throws(() => validateDefinition({ ...base, hosts: ["*.example.com"] }), /wildcard/);
  assert.throws(() => validateDefinition({ ...base, hosts: ["https://pachat.ai"] }), /bare hostname/);
  assert.throws(() => validateDefinition({ ...base, hosts: ["user@pachat.ai"] }), /bare hostname/);
  assert.throws(() => validateDefinition({ ...base, hosts: ["intranet"] }), /fully qualified/);
  const ok = validateDefinition({ ...base, hosts: ["API.Example.com.", "localhost:8080"] });
  assert.deepEqual(ok.hosts, ["api.example.com", "localhost:8080"]);
});

test("declared policy is validated", () => {
  assert.throws(
    () => validateDefinition({ ...base, policy: { read: "maybe" as never } }),
    /allow\/ask\/block/,
  );
  assert.throws(
    () => validateDefinition({ ...base, policy: { teleport: "allow" } as never }),
    /unknown capability/,
  );
});

test("list is sorted; finders filter by capability and host; unregister works", () => {
  const r = new ConnectorRegistry();
  r.register({ ...base, id: "zeta", hosts: ["z.example.com"], capabilities: ["read"] });
  r.register(base);
  r.register({ ...base, id: "alpha", hosts: ["a.example.com"], capabilities: ["read", "write"] });
  assert.deepEqual(r.list().map((d) => d.id), ["alpha", "pachat", "zeta"]);
  assert.deepEqual(r.findByCapability("write").map((d) => d.id), ["alpha"]);
  assert.deepEqual(r.findByHost("PACHAT.AI").map((d) => d.id), ["pachat"]);
  assert.equal(r.unregister("zeta"), true);
  assert.equal(r.unregister("zeta"), false);
  assert.equal(r.has("zeta"), false);
});

test("mutating the caller's object after registration cannot change the registry", () => {
  const r = new ConnectorRegistry();
  const def: ConnectorDefinition = { ...base, capabilities: ["read"], hosts: ["pachat.ai"] };
  r.register(def);
  def.capabilities.push("spend");
  def.hosts.push("evil.example.com");
  assert.deepEqual(r.get("pachat")?.capabilities, ["read"]);
  assert.deepEqual(r.get("pachat")?.hosts, ["pachat.ai"]);
});
