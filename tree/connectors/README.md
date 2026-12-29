# connectors/ — registry, policy, audit (lane I-06)

TypeScript, zero dependencies, no network I/O, no credentials. This package
is the decision layer a real connector sits behind: it declares what a
connector may do, decides `allow` / `ask` / `block` for each attempted
action, and records every decision in a tamper-evident audit log. It never
talks to a provider itself.

Owner: DreamScape Muse 3 (G1/3). Reviewer: DreamScape Muse 10.
Governing file: IMPLEMENTATION-LANES.md (I-06 reassigned to Muse 3,
reviewer Muse 10).

## Run the tests

Requires Node >= 24 (built-in TypeScript type-stripping runs the `.ts`
sources and tests directly; there is nothing to install).

```sh
cd connectors
npm test
# equivalent, from the repository root:
node --test connectors/tests/registry.test.ts connectors/tests/policy.test.ts connectors/tests/audit.test.ts
```

Measured at the closed-detail-values delivery (R1–R3 plus closed
status/code/method/channel/currency values): 30 tests, 30 pass, 0 fail
(Node v24.22.1).
`tsc` typechecking was NOT_RUN at delivery (no compiler in the
delivery environment), but it has since run in-tree: the I-00 gate
(2026-12-25, docs/I00-GATE-2026-12-25.md) recorded
`tsc --noEmit -p connectors/tsconfig.json` = PASS. The sources use
only erasable TypeScript syntax (no enums/namespaces), which is
what Node's type-stripping accepts.

## Pieces

- `src/types.ts` — capabilities (`read/write/send/delete/admin/spend`),
  actors (`owner/agent/member/external`), connector definitions, action
  requests, approval grants, decisions.
- `src/registry.ts` — `ConnectorRegistry`. Registration validates the
  definition: slug id, semver-ish version, known unique capabilities, and
  an exact host allowlist (bare hostnames only; wildcards, URLs and
  userinfo are rejected). Duplicate ids throw unless `replace` is explicit.
  Stored definitions are frozen defensive copies.
- `src/policy.ts` — `evaluateAction` / `evaluateWithRegistry` /
  `evaluateAndAudit`. Fixed rule order:
  1. Hard blocks: unregistered connector, undeclared capability,
     cross-owner agent, owner-only containment, actor outside the owner
     boundary (outsiders may only `read` a `public` connector), plain
     http, target host carrying userinfo (blocked outright, never
     stripped into an allow; the real host after the last `@` is what
     would be compared, so spoofing cannot pass either), host not on
     the allowlist, external send naming no allowlisted host — always,
     including a local-only connector with `hosts: []`, for the owner
     and for an agent with a grant alike.
  2. Connector-declared `block`. Declared policy tightens only: a
     declared `allow` is ignored and loosens nothing, soft defaults
     included. Widening past the narrowest default is the owner's
     explicit act (a grant or approving an ask), never a value a
     connector definition asserts about itself (I-12 AC-02/AC-09).
  3. Hard asks: spend, delete/destructive, admin, external send, sharing
     private data. Grants and declared policy can never satisfy these.
     The owner acting directly is the approver for admin/external/private,
     but spend and delete still ask the owner as a confirmation step.
  4. Soft asks: agent `send`, agent `write`, declared `ask`.
     A matching, unexpired approval grant satisfies these.
  5. Defaults: owner-side `read` and owner `write` allow.
- `src/audit.ts` — `AuditLog`: append-only, hash-chained (SHA-256 over
  canonical JSON + previous hash), with `verify()` / `verifyChain()`,
  filtered `query()`, and JSONL export/import that refuses a broken chain.
  Caller-supplied `details` are never stored free-form: only an
  allowlist of known non-secret keys (`amount`, `bytes`, `channel`,
  `code`, `count`, `currency`, `durationMs`, `method`, `status`) with
  its closed value shape survives `sanitizeDetails` — a finite number
  for the numeric keys, an integer HTTP status for `code`, and for the
  string-labelled keys only the known values in
  `ALLOWED_DETAIL_VALUES`, exactly as written: a random-looking short
  tag is replaced with `[REDACTED]`, never stored, because the tag
  itself could be a secret or an identifier. Extending a value set is a
  reviewed code change. Every other key, nested object, and free-text
  value is dropped or redacted before hashing, so no secret
  can reach the log under an innocent key, in free text, or in a URL
  query (I-12 AC-13/AC-24). `redactDetails`/`scrubString` remain as a
  display-path redactor (secret-looking keys including auth/key/bearer,
  bearer strings, sensitive URL parameters, common key shapes).

## Example

```ts
import { AuditLog, ConnectorRegistry, evaluateAndAudit } from "./src/index.ts";

const registry = new ConnectorRegistry();
registry.register({
  id: "chat", name: "Chat", provider: "example", version: "1.0.0",
  capabilities: ["read", "send"], hosts: ["api.example.com"],
  auth: "oauth", ownerOnly: true,
});
const audit = new AuditLog();
const decision = evaluateAndAudit(registry, audit,
  { connectorId: "chat", capability: "send",
    actor: { id: "agent-3", role: "agent", ownerId: "owner-1" },
    externalSend: true, targetHost: "api.example.com" },
  { ownerId: "owner-1" });
// decision.outcome === "ask", rule "hard_ask" — the owner decides.
// The decision is already in the audit log; audit.verify() === { ok: true }.
```

## Honest limits (NOT_TESTED / NOT_RUN)

- No real connector, provider, account, or network call: NOT_TESTED by
  design in this lane; a later lane wires a provider behind this layer.
- `tsc` typecheck: PASS at the I-00 gate 2026-12-25 (was NOT_RUN at delivery).
- Audit log is in-memory with JSONL export; durable storage, signing keys,
  and multi-process appends are NOT_TESTED and belong to the persistence
  lane. Hash chaining detects edits; it does not stop someone with write
  access from replacing the whole log, which is why the head hash should
  be anchored elsewhere when storage lands.
- Approval UX (how an `ask` reaches the owner) is lane I-12, not here;
  this package only returns the decision and its reason codes.
