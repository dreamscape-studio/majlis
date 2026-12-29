import assert from "node:assert/strict";
import { test } from "node:test";

import { StaticTokenChecker, constantTimeEqual, denyAllTokenChecker } from "../src/token.ts";

test("constantTimeEqual matches only identical non-empty strings", () => {
  assert.equal(constantTimeEqual("abc", "abc"), true);
  assert.equal(constantTimeEqual("abc", "abd"), false);
  assert.equal(constantTimeEqual("abc", "abcd"), false);
  assert.equal(constantTimeEqual("abcd", "abc"), false);
  assert.equal(constantTimeEqual("", ""), false);
  assert.equal(constantTimeEqual(null, "abc"), false);
  assert.equal(constantTimeEqual("abc", null), false);
  assert.equal(constantTimeEqual(null, null), false);
});

test("StaticTokenChecker enforces scope separation and fails closed", () => {
  const checker = new StaticTokenChecker({ enqueue: "enq", poll: "pol" });
  assert.equal(checker.check("enq", "enqueue", "inbox"), true);
  assert.equal(checker.check("enq", "poll", "inbox"), false);
  assert.equal(checker.check("pol", "poll", "inbox"), true);
  // Unconfigured scopes are always denied, even with a valid other token.
  assert.equal(checker.check("enq", "admin", "inbox"), false);
  assert.equal(checker.check(null, "enqueue", "inbox"), false);
  assert.equal(checker.check("", "enqueue", "inbox"), false);
});

test("denyAllTokenChecker denies every scope", () => {
  for (const scope of ["enqueue", "poll", "ack", "admin"] as const) {
    assert.equal(denyAllTokenChecker.check("anything", scope, "inbox"), false);
  }
});
