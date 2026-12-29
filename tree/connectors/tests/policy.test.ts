import { test } from "node:test";
import assert from "node:assert/strict";
import { ConnectorRegistry } from "../src/registry.ts";
import { evaluateAction, evaluateWithRegistry, parseTargetHost, riskOf } from "../src/policy.ts";
import type { Actor, ConnectorDefinition } from "../src/types.ts";

const OWNER = "owner-1";
const owner: Actor = { id: OWNER, role: "owner" };
const agent: Actor = { id: "agent-3", role: "agent", ownerId: OWNER };
const foreignAgent: Actor = { id: "agent-9", role: "agent", ownerId: "someone-else" };
const member: Actor = { id: "member-2", role: "member" };
const external: Actor = { id: "anon", role: "external" };

const chat: ConnectorDefinition = {
  id: "chat",
  name: "Chat",
  provider: "example",
  version: "1.0.0",
  capabilities: ["read", "write", "send", "delete", "admin", "spend"],
  hosts: ["api.example.com"],
  auth: "oauth",
  ownerOnly: true,
};
const publicFeed: ConnectorDefinition = {
  id: "feed",
  name: "Public feed",
  provider: "example",
  version: "0.2.0",
  capabilities: ["read", "write"],
  hosts: ["feed.example.com"],
  auth: "none",
  visibility: "public",
};
const opts = { ownerId: OWNER };
const decide = (def: ConnectorDefinition | undefined, req: Parameters<typeof evaluateAction>[1]) =>
  evaluateAction(def, req, opts);

test("unknown connector and undeclared capability block", () => {
  assert.equal(decide(undefined, { connectorId: "nope", capability: "read", actor: owner }).outcome, "block");
  const d = decide({ ...chat, capabilities: ["read"] }, { connectorId: "chat", capability: "send", actor: owner });
  assert.deepEqual([d.outcome, d.rule], ["block", "capability_not_declared"]);
});

test("owner-side read allows; agent write asks; owner write allows", () => {
  assert.equal(decide(chat, { connectorId: "chat", capability: "read", actor: agent }).outcome, "allow");
  const w = decide(chat, { connectorId: "chat", capability: "write", actor: agent });
  assert.deepEqual([w.outcome, w.rule], ["ask", "soft_ask"]);
  assert.equal(decide(chat, { connectorId: "chat", capability: "write", actor: owner }).outcome, "allow");
});

test("owner-only containment blocks members, externals and foreign agents", () => {
  for (const actor of [member, external, foreignAgent]) {
    const d = decide(chat, { connectorId: "chat", capability: "read", actor });
    assert.equal(d.outcome, "block", actor.role);
  }
  const foreign = decide(chat, { connectorId: "chat", capability: "read", actor: foreignAgent });
  assert.equal(foreign.rule, "cross_owner_containment");
  const otherOwner = decide(chat, {
    connectorId: "chat",
    capability: "read",
    actor: { id: "owner-2", role: "owner" },
  });
  assert.equal(otherOwner.rule, "cross_owner_containment");
});

test("public connector: outsiders may read only, never write or read private data", () => {
  assert.equal(decide(publicFeed, { connectorId: "feed", capability: "read", actor: external }).outcome, "allow");
  assert.equal(decide(publicFeed, { connectorId: "feed", capability: "write", actor: external }).outcome, "block");
  assert.equal(
    decide(publicFeed, { connectorId: "feed", capability: "read", actor: external, sharesPrivateData: true }).outcome,
    "block",
  );
  // A foreign agent is contained even on a public connector.
  assert.equal(decide(publicFeed, { connectorId: "feed", capability: "read", actor: foreignAgent }).outcome, "block");
});

test("host allowlist: exact host only, https only, userinfo cannot spoof", () => {
  const send = (targetHost: string) =>
    decide(chat, { connectorId: "chat", capability: "read", actor: agent, targetHost });
  assert.equal(send("api.example.com").outcome, "allow");
  assert.equal(send("https://api.example.com/v1/messages").outcome, "allow");
  assert.equal(send("evil.example.com").rule, "host_not_allowlisted");
  assert.equal(send("api.example.com.evil.example.com").outcome, "block");
  assert.equal(send("http://api.example.com").rule, "insecure_host");
  assert.equal(send("https://api.example.com@evil.example.com").outcome, "block");
  assert.deepEqual(parseTargetHost("https://api.example.com@evil.example.com"), {
    host: "evil.example.com",
    insecure: false,
    hasUserinfo: true,
  });
});

test("external send without an allowlisted host blocks", () => {
  const d = decide(chat, { connectorId: "chat", capability: "send", actor: agent, externalSend: true });
  assert.deepEqual([d.outcome, d.rule], ["block", "host_not_allowlisted"]);
});

test("R1: external send from a local-only connector (hosts: []) blocks for everyone", () => {
  const local: ConnectorDefinition = { ...chat, id: "local", hosts: [] };
  const req = { connectorId: "local", capability: "send" as const, externalSend: true };
  // Owner direct and agent-with-grant alike: no allowlisted host exists to
  // approve, so this is a hard block, never allow/owner_direct or hard_ask.
  const asOwner = decide(local, { ...req, actor: owner });
  assert.deepEqual([asOwner.outcome, asOwner.rule], ["block", "host_not_allowlisted"]);
  const grant = {
    connectorId: "local", capability: "send" as const, actorId: agent.id,
    expiresAt: "2026-12-25T00:00:00Z",
  };
  const asAgent = evaluateAction(local, { ...req, actor: agent },
    { ownerId: OWNER, grants: [grant], now: "2026-12-24T21:00:00Z" });
  assert.deepEqual([asAgent.outcome, asAgent.rule], ["block", "host_not_allowlisted"]);
  // Naming a target does not help either: it cannot be on an empty list.
  const named = decide(local, { ...req, actor: owner, targetHost: "api.example.com" });
  assert.deepEqual([named.outcome, named.rule], ["block", "host_not_allowlisted"]);
});

test("R1: target host carrying userinfo blocks even when the host matches", () => {
  for (const targetHost of [
    "https://user:pass@api.example.com",
    "https://user@api.example.com/v1",
    "user:pass@api.example.com",
  ]) {
    const d = decide(chat, {
      connectorId: "chat", capability: "send", actor: owner,
      externalSend: true, targetHost,
    });
    assert.deepEqual([d.outcome, d.rule], ["block", "host_userinfo_not_allowed"], targetHost);
  }
});

test("hard asks: spend/delete/admin/external/private always ask an agent", () => {
  const cases = [
    { capability: "spend" as const },
    { capability: "delete" as const },
    { capability: "admin" as const },
    { capability: "send" as const, externalSend: true, targetHost: "api.example.com" },
    { capability: "read" as const, sharesPrivateData: true },
    { capability: "write" as const, destructive: true },
    { capability: "write" as const, spendsMoney: true },
  ];
  for (const c of cases) {
    const d = decide(chat, { connectorId: "chat", actor: agent, ...c });
    assert.deepEqual([d.outcome, d.rule], ["ask", "hard_ask"], JSON.stringify(c));
  }
});

test("owner direct: admin/external/private allow, spend/delete still confirm", () => {
  assert.equal(decide(chat, { connectorId: "chat", capability: "admin", actor: owner }).outcome, "allow");
  assert.equal(
    decide(chat, { connectorId: "chat", capability: "send", actor: owner, externalSend: true, targetHost: "api.example.com" }).outcome,
    "allow",
  );
  assert.equal(decide(chat, { connectorId: "chat", capability: "spend", actor: owner }).outcome, "ask");
  assert.equal(decide(chat, { connectorId: "chat", capability: "delete", actor: owner }).outcome, "ask");
});

test("grants satisfy soft asks only, and only while unexpired and matching", () => {
  const grant = {
    connectorId: "chat",
    capability: "write" as const,
    actorId: agent.id,
    expiresAt: "2026-12-25T00:00:00Z",
  };
  const at = { ownerId: OWNER, grants: [grant], now: "2026-12-24T21:00:00Z" };
  const req = { connectorId: "chat", capability: "write" as const, actor: agent };
  assert.deepEqual(
    (() => { const d = evaluateAction(chat, req, at); return [d.outcome, d.rule]; })(),
    ["allow", "approval_grant"],
  );
  // Expired, wrong actor, and hard-ask capability: grant satisfies nothing.
  assert.equal(evaluateAction(chat, req, { ...at, now: "2026-12-26T00:00:00Z" }).outcome, "ask");
  assert.equal(
    evaluateAction(chat, { ...req, actor: { ...agent, id: "agent-4" } }, at).outcome,
    "ask",
  );
  const spendGrant = { ...grant, capability: "spend" as const };
  assert.equal(
    evaluateAction(chat, { connectorId: "chat", capability: "spend", actor: agent },
      { ownerId: OWNER, grants: [spendGrant], now: at.now }).outcome,
    "ask",
  );
});

test("R3: declared policy tightens only; a declared allow loosens nothing", () => {
  const writeAllow: ConnectorDefinition = { ...chat, policy: { write: "allow", spend: "allow", read: "block", send: "allow" } };
  // Agent write stays a soft ask despite declared allow: widening is the
  // owner's act (grant/approval), not the definition's self-assertion.
  const w = decide(writeAllow, { connectorId: "chat", capability: "write", actor: agent });
  assert.deepEqual([w.outcome, w.rule], ["ask", "soft_ask"]);
  assert.equal(decide(writeAllow, { connectorId: "chat", capability: "write", actor: owner }).outcome, "allow");
  assert.equal(decide(writeAllow, { connectorId: "chat", capability: "send", actor: agent }).outcome, "ask");
  assert.equal(decide(writeAllow, { connectorId: "chat", capability: "spend", actor: agent }).outcome, "ask");
  assert.equal(decide(writeAllow, { connectorId: "chat", capability: "read", actor: owner }).outcome, "block");
  const readAsk: ConnectorDefinition = { ...chat, policy: { read: "ask" } };
  const d = decide(readAsk, { connectorId: "chat", capability: "read", actor: agent });
  assert.deepEqual([d.outcome, d.rule], ["ask", "connector_policy"]);
});

test("risk levels follow capability and flags", () => {
  assert.equal(riskOf({ connectorId: "x", capability: "read", actor: agent }), "low");
  assert.equal(riskOf({ connectorId: "x", capability: "send", actor: agent }), "high");
  assert.equal(riskOf({ connectorId: "x", capability: "read", actor: agent, destructive: true }), "critical");
  assert.equal(riskOf({ connectorId: "x", capability: "write", actor: agent, sharesPrivateData: true }), "high");
});

test("evaluateWithRegistry resolves through the registry", () => {
  const r = new ConnectorRegistry();
  r.register(chat);
  assert.equal(
    evaluateWithRegistry(r, { connectorId: "chat", capability: "read", actor: agent }, opts).outcome,
    "allow",
  );
  assert.equal(
    evaluateWithRegistry(r, { connectorId: "ghost", capability: "read", actor: agent }, opts).rule,
    "unknown_connector",
  );
});
