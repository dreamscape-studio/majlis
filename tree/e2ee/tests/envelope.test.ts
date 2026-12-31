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

import {
  openAuthenticatedMessage,
  sealAuthenticatedMessage,
} from "../src/envelope.ts";

test("v2: authenticated roundtrip, sender key not on the wire", async () => {
  const alice = await generateRecipientKeyPair();
  const bob = await generateRecipientKeyPair();
  const env = await sealAuthenticatedMessage(alice, bob.publicKeyB64, "a-1", "سلام موثّق");
  assert.equal(env.v, 2);
  assert.ok(env.auth);
  const wire = serializeEnvelope(env);
  assert.ok(!wire.includes(alice.publicKeyB64), "relay must not learn sender key");
  assert.ok(!wire.includes("سلام"));
  const opened = await openAuthenticatedMessage(bob, parseEnvelope(wire), alice.publicKeyB64);
  assert.equal(opened.text, "سلام موثّق");
  assert.equal(opened.senderFingerprint, alice.fingerprint);
});

test("v2: impersonator who knows both public keys cannot forge as sender", async () => {
  const alice = await generateRecipientKeyPair();
  const bob = await generateRecipientKeyPair();
  const mallory = await generateRecipientKeyPair();
  // Mallory seals as herself but Bob expects Alice.
  const forged = await sealAuthenticatedMessage(mallory, bob.publicKeyB64, "a-2", "أنا أليس");
  await assert.rejects(
    openAuthenticatedMessage(bob, forged, alice.publicKeyB64),
    (e: unknown) => e instanceof EnvelopeError && e.code === "SENDER_AUTH_FAILED",
  );
  // Mallory replays Alice's auth tag onto her own envelope.
  const real = await sealAuthenticatedMessage(alice, bob.publicKeyB64, "a-3", "حقيقي");
  await assert.rejects(
    openAuthenticatedMessage(bob, { ...forged, auth: real.auth }, alice.publicKeyB64),
    EnvelopeError,
  );
  // Tampered auth tag / stripped auth / v1 downgrade all rejected.
  const badAuth = (real.auth![0] === "A" ? "B" : "A") + real.auth!.slice(1);
  await assert.rejects(openAuthenticatedMessage(bob, { ...real, auth: badAuth }), EnvelopeError);
  const { auth: _drop, ...stripped } = real;
  await assert.rejects(openAuthenticatedMessage(bob, stripped), EnvelopeError);
  const v1 = await sealMessage(bob.publicKeyB64, "a-4", "downgrade");
  await assert.rejects(openAuthenticatedMessage(bob, v1, alice.publicKeyB64), EnvelopeError);
});

test("v2: reflection A->B does not verify when replayed to A as B", async () => {
  const alice = await generateRecipientKeyPair();
  const bob = await generateRecipientKeyPair();
  const env = await sealAuthenticatedMessage(alice, bob.publicKeyB64, "a-5", "انعكاس");
  // Addressed to Bob; Alice opening it (even expecting Bob) must fail.
  await assert.rejects(
    openAuthenticatedMessage(alice, env, bob.publicKeyB64),
    EnvelopeError,
  );
  // Self-send (loopback) verifies as self.
  const self = await sealAuthenticatedMessage(alice, alice.publicKeyB64, "a-6", "لنفسي");
  const opened = await openAuthenticatedMessage(alice, self, alice.publicKeyB64);
  assert.equal(opened.text, "لنفسي");
});

test("v2 interop: envelope sealed by the Dart app opens here", async () => {
  // Fixture generated 2026-12-30 by tree/app sealed_envelope.dart
  // sealAuthenticatedMessage, id "interop-v2-dart-1". Test-only keys.
  const bobPriv = await crypto.subtle.importKey(
    "jwk",
    { kty: "OKP", crv: "X25519", d: "kHAMxDmFaYBcs7DtNNTfwT3gb3hfB2cncsCk81SM9kQ",
      x: "ez5MLGu-FKs-FT1CkM_tzOM98udEUMGG4UEeGDpwIEE" },
    { name: "X25519" }, true, ["deriveBits"],
  );
  const bobPub = await crypto.subtle.importKey(
    "jwk",
    { kty: "OKP", crv: "X25519", x: "ez5MLGu-FKs-FT1CkM_tzOM98udEUMGG4UEeGDpwIEE" },
    { name: "X25519" }, true, [],
  );
  const bob = {
    publicKey: bobPub, privateKey: bobPriv,
    publicKeyB64: "ez5MLGu-FKs-FT1CkM_tzOM98udEUMGG4UEeGDpwIEE",
    fingerprint: "39a17f1a798358b81b3cbc792db3007989364420ed86005a07a61e92eb1133bf",
  };
  const env = parseEnvelope(
    '{"v":2,"to":"39a17f1a798358b81b3cbc792db3007989364420ed86005a07a61e92eb1133bf",'
    + '"id":"interop-v2-dart-1","epk":"6xdEFFC_FlKjFzHfXEIwgtoQSH7yyK4GjbEkOzhf3hg",'
    + '"nonce":"3Yqo8E6cV3Spyg4v",'
    + '"ct":"zFW7V9OjtEqPFmU_AKNg3dvArryNFSphQ_Dsq_r_pG7kPB-cobRXAi9Es7H7TdaVoXT8HCZiFr_YT5ypkTTKI8yqNTO0Y--lnYhVf5JnrF9PsI3HCPS5Y_e6b9YXahkg0gQbOv1Zj_uVpwYPeO19v4PGstnRGCGnT74doNQp",'
    + '"auth":"AsCzkErcxTHTwJUe249BqeppgUeTYV1T_jIVTJJJyKw"}',
  );
  const opened = await openAuthenticatedMessage(
    bob, env, "x5HSL7ar_-WZ6oOfLUBbFy6YqPszKGH0UO3lhVvd_Ws",
  );
  assert.equal(opened.text, "من دارت إلى تايب سكريبت ✓");
  assert.equal(
    opened.senderFingerprint,
    "1d483c010db6e5e5016f1ce42d9cc0fc98eb5020428fadad696ffbcf185f00e5",
  );
});
