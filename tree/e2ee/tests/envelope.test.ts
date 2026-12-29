import { test } from "node:test";
import assert from "node:assert/strict";
import {
  EnvelopeError,
  generateRecipientKeyPair,
  openMessage,
  parseEnvelope,
  sealMessage,
  serializeEnvelope,
} from "../src/envelope.ts";

test("roundtrip: Arabic plaintext seals and opens", async () => {
  const recipient = await generateRecipientKeyPair();
  const env = await sealMessage(recipient.publicKeyB64, "m-1", "مجلس مشفر من الطرف للطرف");
  assert.equal(env.v, 1);
  assert.equal(env.to, recipient.fingerprint);
  assert.ok(!serializeEnvelope(env).includes("مجلس"), "ciphertext must not contain plaintext");
  assert.equal(await openMessage(recipient, env), "مجلس مشفر من الطرف للطرف");
});

test("serialize/parse roundtrip", async () => {
  const recipient = await generateRecipientKeyPair();
  const env = await sealMessage(recipient.publicKeyB64, "m-2", "hello");
  assert.equal(await openMessage(recipient, parseEnvelope(serializeEnvelope(env))), "hello");
});

test("tampered ciphertext fails authentication", async () => {
  const recipient = await generateRecipientKeyPair();
  const env = await sealMessage(recipient.publicKeyB64, "m-3", "secret");
  const ct = env.ct.split("");
  ct[0] = ct[0] === "A" ? "B" : "A";
  await assert.rejects(
    openMessage(recipient, { ...env, ct: ct.join("") }),
    (e: unknown) => e instanceof EnvelopeError && e.code === "AUTH_FAILED",
  );
});

test("tampered header (message id, AAD) fails authentication", async () => {
  const recipient = await generateRecipientKeyPair();
  const env = await sealMessage(recipient.publicKeyB64, "m-4", "secret");
  await assert.rejects(
    openMessage(recipient, { ...env, id: "m-4-replayed-as-other" }),
    (e: unknown) => e instanceof EnvelopeError && e.code === "AUTH_FAILED",
  );
});

test("wrong recipient key cannot open", async () => {
  const alice = await generateRecipientKeyPair();
  const mallory = await generateRecipientKeyPair();
  const env = await sealMessage(alice.publicKeyB64, "m-5", "for alice only");
  await assert.rejects(
    openMessage(mallory, env),
    (e: unknown) => e instanceof EnvelopeError && e.code === "WRONG_RECIPIENT",
  );
  // Even with the fingerprint field forged to Mallory's, GCM fails.
  await assert.rejects(
    openMessage(mallory, { ...env, to: mallory.fingerprint }),
    (e: unknown) => e instanceof EnvelopeError && e.code === "AUTH_FAILED",
  );
});

test("each seal uses a fresh ephemeral key and nonce", async () => {
  const recipient = await generateRecipientKeyPair();
  const a = await sealMessage(recipient.publicKeyB64, "m-6", "same");
  const b = await sealMessage(recipient.publicKeyB64, "m-6", "same");
  assert.notEqual(a.epk, b.epk);
  assert.notEqual(a.nonce, b.nonce);
  assert.notEqual(a.ct, b.ct);
});

test("malformed inputs are rejected, not decrypted", async () => {
  const recipient = await generateRecipientKeyPair();
  await assert.rejects(sealMessage("not!base64", "m-7", "x"), EnvelopeError);
  await assert.rejects(sealMessage(recipient.publicKeyB64, "", "x"), EnvelopeError);
  assert.throws(() => parseEnvelope("{}"), EnvelopeError);
  assert.throws(() => parseEnvelope("nope"), EnvelopeError);
  const env = await sealMessage(recipient.publicKeyB64, "m-7", "x");
  await assert.rejects(openMessage(recipient, { ...env, v: 2 }), EnvelopeError);
});

test("fingerprint is stable SHA-256 hex of the public key", async () => {
  const recipient = await generateRecipientKeyPair();
  assert.match(recipient.fingerprint, /^[0-9a-f]{64}$/);
  const env = await sealMessage(recipient.publicKeyB64, "m-8", "x");
  assert.equal(env.to, recipient.fingerprint);
});
