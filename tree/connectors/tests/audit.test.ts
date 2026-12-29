import { test } from "node:test";
import assert from "node:assert/strict";
import { AuditLog, canonicalJson, redactDetails, sanitizeDetails } from "../src/audit.ts";
import { ConnectorRegistry } from "../src/registry.ts";
import { evaluateAndAudit } from "../src/policy.ts";

const fixedClock = () => new Date("2026-12-24T21:45:00Z");
const input = (outcome: "allow" | "ask" | "block") => ({
  actorId: "agent-3",
  connectorId: "chat",
  capability: "send" as const,
  outcome,
  rule: "soft_ask",
  reasons: ["send_needs_owner"],
});

test("append chains hashes and verifies", () => {
  const log = new AuditLog({ clock: fixedClock });
  const a = log.append(input("ask"));
  const b = log.append(input("allow"));
  assert.equal(a.seq, 1);
  assert.equal(b.seq, 2);
  assert.equal(b.prevHash, a.hash);
  assert.match(a.hash, /^[0-9a-f]{64}$/);
  assert.deepEqual(log.verify(), { ok: true });
  assert.equal(log.length, 2);
});

test("tampering, deletion and reordering break verification", () => {
  const log = new AuditLog({ clock: fixedClock });
  log.append(input("ask"));
  log.append(input("allow"));
  log.append(input("block"));
  const entries = log.entries();

  const edited = structuredClone(entries);
  edited[1]!.outcome = "block";
  assert.deepEqual(AuditLog.verifyChain(edited), { ok: false, atSeq: 2, reason: "hash_mismatch" });

  const deleted = [entries[0]!, entries[2]!];
  assert.equal(AuditLog.verifyChain(deleted).ok, false);

  const reordered = [entries[1]!, entries[0]!, entries[2]!];
  assert.equal(AuditLog.verifyChain(reordered).ok, false);

  // Mutating returned copies does not rewrite the log itself.
  entries[0]!.outcome = "allow";
  assert.equal(log.verify().ok, true);
  assert.equal(log.entries()[0]!.outcome, "ask");
});

test("secret-looking details are redacted before storage", () => {
  const log = new AuditLog({ clock: fixedClock });
  const entry = log.append({
    ...input("allow"),
    details: {
      api_key: "sk-live-123",
      nested: { Authorization: "Bearer abc.def", note: "sent with Bearer xyz.123 header" },
      status: "visible",
    },
  });
  const text = JSON.stringify(entry);
  assert.ok(!text.includes("sk-live-123"));
  assert.ok(!text.includes("abc.def"));
  assert.ok(!text.includes("xyz.123"));
  assert.ok(text.includes("visible"));
  assert.equal(log.verify().ok, true);
  assert.deepEqual(redactDetails({ token: "t", keep: 1 }), { token: "[REDACTED]", keep: 1 });
  // auth/key/bearer keys redact too, and secret shapes inside free text
  // and URL queries are scrubbed by the display-path redactor.
  const scrubbed = JSON.stringify(redactDetails({
    auth: "LEAK-AUTH", key: "LEAK-KEY", bearer: "LEAK-BEARER",
    note: "the key is " + "sk-" + "live-LEAKNOTE123456",
    url: "https://x.example/?token=LEAK-URL&ok=1",
  }));
  for (const marker of ["LEAK-AUTH", "LEAK-KEY", "LEAK-BEARER", "LEAKNOTE", "LEAK-URL"]) {
    assert.ok(!scrubbed.includes(marker), marker);
  }
});

test("R2: free-form details never reach storage; only allowlisted primitives do", () => {
  const log = new AuditLog({ clock: fixedClock });
  const entry = log.append({
    ...input("allow"),
    details: {
      note: "key is LEAK-NOTE-12345",
      url: "https://x.example/?token=LEAK-URL-12345",
      auth: "LEAK-AUTH-12345",
      key: "LEAK-KEY-12345",
      bearer: "LEAK-BEARER-12345",
      plain: "LEAK-PLAIN-12345",
      nested: { status: "LEAK-NESTED-12345" },
      status: "sent with LEAK-FREETEXT-12345 inside",
      amount: 10,
      currency: "EGP",
      count: 3,
    },
  });
  const jsonl = log.toJSONL();
  for (const marker of [
    "LEAK-NOTE", "LEAK-URL", "LEAK-AUTH", "LEAK-KEY", "LEAK-BEARER",
    "LEAK-PLAIN", "LEAK-NESTED", "LEAK-FREETEXT",
    "note", "url", "auth", "bearer", "plain", "nested",
  ]) {
    assert.ok(!jsonl.includes(marker), marker);
  }
  // Allowlisted primitives survive; a free-text value under an allowed
  // key is replaced, not stored.
  assert.deepEqual(entry.details, {
    status: "[REDACTED]", amount: 10, currency: "EGP", count: 3,
  });
  assert.equal(log.verify().ok, true);
  assert.deepEqual(sanitizeDetails({ amount: 1, note: "x", status: { a: 1 } }), { amount: 1 });
});

test("closed detail values: known tags pass, random tags are rejected", () => {
  // Legitimate known values for every string-labelled key survive.
  assert.deepEqual(
    sanitizeDetails({
      status: "delivered", code: "rate_limited", method: "POST",
      channel: "email", currency: "EGP",
      amount: 10, bytes: 512, count: 3, durationMs: 42,
    }),
    {
      status: "delivered", code: "rate_limited", method: "POST",
      channel: "email", currency: "EGP",
      amount: 10, bytes: 512, count: 3, durationMs: 42,
    },
  );
  // A random-looking short tag is not a known value under any of the
  // five keys, however enum-shaped it looks; nor are wrong-case forms
  // of known values. None of them reaches the stored log.
  const log = new AuditLog({ clock: fixedClock });
  const entry = log.append({
    ...input("allow"),
    details: {
      status: "x9f3ka7", code: "zz-9917", method: "FROBNICATE",
      channel: "q7x2", currency: "ZZZ",
    },
  });
  assert.deepEqual(entry.details, {
    status: "[REDACTED]", code: "[REDACTED]", method: "[REDACTED]",
    channel: "[REDACTED]", currency: "[REDACTED]",
  });
  for (const marker of ["x9f3ka7", "zz-9917", "FROBNICATE", "q7x2", "ZZZ"]) {
    assert.ok(!log.toJSONL().includes(marker), marker);
  }
  assert.equal(log.verify().ok, true);
  assert.deepEqual(
    sanitizeDetails({ status: "Delivered", method: "post", currency: "egp" }),
    { status: "[REDACTED]", method: "[REDACTED]", currency: "[REDACTED]" },
  );
});

test("closed detail shapes: numeric code and wrong-typed values", () => {
  // An integer HTTP status is a known code shape; other numbers are not.
  assert.deepEqual(sanitizeDetails({ code: 200 }), { code: 200 });
  assert.deepEqual(sanitizeDetails({ code: 429 }), { code: 429 });
  assert.deepEqual(sanitizeDetails({ code: 999 }), { code: "[REDACTED]" });
  assert.deepEqual(sanitizeDetails({ code: 20.5 }), { code: "[REDACTED]" });
  // Wrong types under known keys are replaced, never stored as-is;
  // nested values are still dropped outright.
  assert.deepEqual(
    sanitizeDetails({ status: true, amount: "10", count: null, channel: ["email"] }),
    { status: "[REDACTED]", amount: "[REDACTED]", count: "[REDACTED]" },
  );
  const log = new AuditLog({ clock: fixedClock });
  log.append({ ...input("allow"), details: { status: "ok", code: 200, method: "GET" } });
  log.append({ ...input("block"), details: { status: "r4nd0m", code: 12345 } });
  assert.equal(log.verify().ok, true);
  assert.ok(!log.toJSONL().includes("r4nd0m"));
  assert.ok(!log.toJSONL().includes("12345"));
});

test("query filters and JSONL round-trips; corrupted JSONL is refused", () => {
  const log = new AuditLog({ clock: fixedClock });
  log.append(input("ask"));
  log.append({ ...input("block"), connectorId: "mail", actorId: "agent-4" });
  assert.equal(log.query({ outcome: "block" }).length, 1);
  assert.equal(log.query({ connectorId: "chat" }).length, 1);
  assert.equal(log.query({ sinceSeq: 2 }).length, 1);

  const restored = AuditLog.fromJSONL(log.toJSONL(), { clock: fixedClock });
  assert.deepEqual(restored.entries(), log.entries());
  const next = restored.append(input("allow"));
  assert.equal(next.seq, 3);
  assert.equal(restored.verify().ok, true);

  const corrupted = log.toJSONL().replace('"ask"', '"allow"');
  assert.throws(() => AuditLog.fromJSONL(corrupted), /does not verify/);
});

test("canonicalJson is key-order independent", () => {
  assert.equal(canonicalJson({ b: 1, a: { d: 4, c: 3 } }), canonicalJson({ a: { c: 3, d: 4 }, b: 1 }));
});

test("evaluateAndAudit records the decision it returned", () => {
  const registry = new ConnectorRegistry();
  registry.register({
    id: "chat",
    name: "Chat",
    provider: "example",
    version: "1.0.0",
    capabilities: ["read", "spend"],
    hosts: ["api.example.com"],
    auth: "oauth",
    ownerOnly: true,
  });
  const log = new AuditLog({ clock: fixedClock });
  const agent = { id: "agent-3", role: "agent" as const, ownerId: "owner-1" };
  const allowed = evaluateAndAudit(
    registry, log,
    { connectorId: "chat", capability: "read", actor: agent },
    { ownerId: "owner-1" },
  );
  const asked = evaluateAndAudit(
    registry, log,
    { connectorId: "chat", capability: "spend", actor: agent },
    { ownerId: "owner-1" },
    { amount: 10, api_key: "never-store-me" },
  );
  assert.equal(allowed.outcome, "allow");
  assert.equal(asked.outcome, "ask");
  assert.deepEqual(log.entries().map((e) => e.outcome), ["allow", "ask"]);
  assert.ok(!log.toJSONL().includes("never-store-me"));
  assert.equal(log.verify().ok, true);
});
