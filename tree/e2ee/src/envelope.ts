// Majlis E2EE sealed-envelope core, v1 (reference implementation).
//
// What this is: confidentiality + integrity for one message to one
// recipient device, using only platform WebCrypto (no new dependency):
//   ephemeral X25519 keypair per message
//   -> X25519 shared secret with the recipient's static public key
//   -> HKDF-SHA256 (salt = ephemeralPub || recipientPub,
//      info = "majlis/e2ee/v1") -> AES-256-GCM key
//   -> AES-256-GCM with a random 96-bit nonce; the envelope header
//      (version, recipient fingerprint, message id) is bound as AAD.
//
// Envelope v2 (sealAuthenticatedMessage/openAuthenticatedMessage,
// A46 2026-12-30) adds DENIABLE sender authentication without a new
// key type or non-repudiation decision: the sender public key travels
// inside the ciphertext (relay never learns who sent it) and an
// HMAC-SHA256 over the full transcript is keyed by
// HKDF(X25519(senderStatic, recipientStatic)). Only the holder of
// the sender private key (or the recipient, who can compute the same
// DH secret -- that is the deniability) can produce it, so a third
// party who knows both public keys cannot forge as the sender.
// v1 remains for interop/back-compat and is UNAUTHENTICATED: callers
// that know the expected peer must use the v2 open path, which
// rejects v1 (no silent downgrade).
//
// What this is NOT (stated honestly, see docs/E2EE-ENVELOPE.md):
// - No forward secrecy against recipient-key compromise: the recipient
//   key is static, so a leaked recipient private key decrypts past
//   envelopes. A ratcheting session protocol is a later slice.
// - No replay protection: message ids are bound in AAD, but remembering
//   seen ids is the caller's job.
//
// The relay/transport only ever sees the serialized envelope; plaintext
// and private keys never leave the endpoints. Erasable TypeScript only,
// so Node >= 24 runs this file directly via type stripping.

export const ENVELOPE_VERSION = 1;
export const AUTHENTICATED_ENVELOPE_VERSION = 2;

export interface RecipientKeyPair {
  publicKey: CryptoKey;
  privateKey: CryptoKey;
  /** Raw 32-byte X25519 public key, base64url. Safe to share (QR/link). */
  publicKeyB64: string;
  /** SHA-256 of the raw public key, lowercase hex. For pairing checks. */
  fingerprint: string;
}

export interface SealedEnvelope {
  v: number;
  /** Recipient fingerprint (hex), bound as AAD. */
  to: string;
  /** Caller-supplied unique message id, bound as AAD. */
  id: string;
  /** Ephemeral X25519 public key, base64url (32 bytes). */
  epk: string;
  /** AES-GCM nonce, base64url (12 bytes). */
  nonce: string;
  /** Ciphertext including the 16-byte GCM tag, base64url. */
  ct: string;
  /** v2 only: sender-auth HMAC-SHA256 (32 bytes), base64url. The
   * sender public key itself is inside the ciphertext, not here. */
  auth?: string;
}

export interface AuthenticatedMessage {
  text: string;
  senderPublicKeyB64: string;
  senderFingerprint: string;
}

export class EnvelopeError extends Error {
  code: string;
  constructor(code: string, message: string) {
    super(message);
    this.name = "EnvelopeError";
    this.code = code;
  }
}

function b64urlEncode(bytes: Uint8Array): string {
  let bin = "";
  for (const b of bytes) bin += String.fromCharCode(b);
  return btoa(bin).replaceAll("+", "-").replaceAll("/", "_").replaceAll("=", "");
}

function b64urlDecode(text: string, field: string): Uint8Array {
  if (typeof text !== "string" || !/^[A-Za-z0-9_-]+$/.test(text)) {
    throw new EnvelopeError("MALFORMED", `field ${field} is not base64url`);
  }
  const padded = text.replaceAll("-", "+").replaceAll("_", "/")
    + "=".repeat((4 - (text.length % 4)) % 4);
  let bin: string;
  try {
    bin = atob(padded);
  } catch {
    throw new EnvelopeError("MALFORMED", `field ${field} is not base64url`);
  }
  const out = new Uint8Array(bin.length);
  for (let i = 0; i < bin.length; i++) out[i] = bin.charCodeAt(i);
  return out;
}

async function fingerprintOf(rawPublicKey: Uint8Array): Promise<string> {
  const digest = new Uint8Array(
    await crypto.subtle.digest("SHA-256", rawPublicKey as BufferSource),
  );
  return [...digest].map((b) => b.toString(16).padStart(2, "0")).join("");
}

/** Generate a recipient device keypair. Private key stays on device. */
export async function generateRecipientKeyPair(): Promise<RecipientKeyPair> {
  const pair = await crypto.subtle.generateKey(
    { name: "X25519" }, true, ["deriveBits"],
  ) as CryptoKeyPair;
  const raw = new Uint8Array(
    await crypto.subtle.exportKey("raw", pair.publicKey),
  );
  return {
    publicKey: pair.publicKey,
    privateKey: pair.privateKey,
    publicKeyB64: b64urlEncode(raw),
    fingerprint: await fingerprintOf(raw),
  };
}

async function deriveMessageKey(
  sharedSecret: ArrayBuffer,
  ephemeralRaw: Uint8Array,
  recipientRaw: Uint8Array,
  version: number = ENVELOPE_VERSION,
): Promise<CryptoKey> {
  const salt = new Uint8Array(ephemeralRaw.length + recipientRaw.length);
  salt.set(ephemeralRaw, 0);
  salt.set(recipientRaw, ephemeralRaw.length);
  const base = await crypto.subtle.importKey(
    "raw", sharedSecret, "HKDF", false, ["deriveKey"],
  );
  return crypto.subtle.deriveKey(
    { name: "HKDF", hash: "SHA-256", salt: salt as BufferSource, info: new TextEncoder().encode(`majlis/e2ee/v${version}`) as BufferSource },
    base,
    { name: "AES-GCM", length: 256 },
    false,
    ["encrypt", "decrypt"],
  );
}

function aadBytes(to: string, id: string, version: number = ENVELOPE_VERSION): Uint8Array {
  return new TextEncoder().encode(`majlis/e2ee/v${version}:${to}:${id}`);
}

function authTranscript(env: Omit<SealedEnvelope, "auth">, senderFingerprint: string): Uint8Array {
  return new TextEncoder().encode(
    ["majlis/e2ee/v2-auth", env.to, env.id, env.epk, env.nonce, env.ct,
     senderFingerprint].join("\n"),
  );
}

/** HMAC keyed by HKDF over the static-static DH secret. Direction is
 * bound by salt order (ephemeral || sender || recipient), so an
 * A->B envelope reflected back to A does not verify as B->A. */
async function senderAuthMac(
  myPrivateKey: CryptoKey,
  peerRaw: Uint8Array,
  ephemeralRaw: Uint8Array,
  senderRaw: Uint8Array,
  recipientRaw: Uint8Array,
  transcript: Uint8Array,
): Promise<Uint8Array> {
  const peerKey = await crypto.subtle.importKey(
    "raw", peerRaw as BufferSource, { name: "X25519" }, false, [],
  );
  let dh: ArrayBuffer;
  try {
    dh = await crypto.subtle.deriveBits(
      { name: "X25519", public: peerKey }, myPrivateKey, 256,
    );
  } catch {
    throw new EnvelopeError("SENDER_AUTH_FAILED", "sender key agreement failed");
  }
  if (new Uint8Array(dh).every((b) => b === 0)) {
    throw new EnvelopeError("SENDER_AUTH_FAILED", "small-order peer key");
  }
  const salt = new Uint8Array(96);
  salt.set(ephemeralRaw, 0); salt.set(senderRaw, 32); salt.set(recipientRaw, 64);
  const base = await crypto.subtle.importKey("raw", dh, "HKDF", false, ["deriveBits"]);
  const macKeyBits = await crypto.subtle.deriveBits(
    { name: "HKDF", hash: "SHA-256", salt: salt as BufferSource,
      info: new TextEncoder().encode("majlis/e2ee/v2/sender-auth") as BufferSource },
    base, 256,
  );
  const macKey = await crypto.subtle.importKey(
    "raw", macKeyBits, { name: "HMAC", hash: "SHA-256" }, false, ["sign"],
  );
  return new Uint8Array(await crypto.subtle.sign("HMAC", macKey, transcript as BufferSource));
}

function constantTimeEqual(a: Uint8Array, b: Uint8Array): boolean {
  if (a.length !== b.length) return false;
  let diff = 0;
  for (let i = 0; i < a.length; i++) diff |= a[i] ^ b[i];
  return diff === 0;
}

/** Seal UTF-8 plaintext to a recipient public key (base64url raw).
 * v1: UNAUTHENTICATED sender. Prefer sealAuthenticatedMessage. */
export async function sealMessage(
  recipientPublicKeyB64: string,
  messageId: string,
  plaintext: string,
): Promise<SealedEnvelope> {
  return sealCore(ENVELOPE_VERSION, recipientPublicKeyB64, messageId, plaintext);
}

async function sealCore(
  version: number,
  recipientPublicKeyB64: string,
  messageId: string,
  plaintext: string,
): Promise<SealedEnvelope> {
  if (!messageId) throw new EnvelopeError("MALFORMED", "message id required");
  const recipientRaw = b64urlDecode(recipientPublicKeyB64, "recipientPublicKey");
  if (recipientRaw.length !== 32) {
    throw new EnvelopeError("MALFORMED", "recipient public key must be 32 bytes");
  }
  const recipientKey = await crypto.subtle.importKey(
    "raw", recipientRaw as BufferSource, { name: "X25519" }, false, [],
  );
  const ephemeral = await crypto.subtle.generateKey(
    { name: "X25519" }, true, ["deriveBits"],
  ) as CryptoKeyPair;
  const ephemeralRaw = new Uint8Array(
    await crypto.subtle.exportKey("raw", ephemeral.publicKey),
  );
  const shared = await crypto.subtle.deriveBits(
    { name: "X25519", public: recipientKey }, ephemeral.privateKey, 256,
  );
  const key = await deriveMessageKey(shared, ephemeralRaw, recipientRaw, version);
  const to = await fingerprintOf(recipientRaw);
  const nonce = crypto.getRandomValues(new Uint8Array(12));
  const ct = new Uint8Array(await crypto.subtle.encrypt(
    {
      name: "AES-GCM",
      iv: nonce as BufferSource,
      additionalData: aadBytes(to, messageId, version) as BufferSource,
    },
    key,
    new TextEncoder().encode(plaintext) as BufferSource,
  ));
  return {
    v: version,
    to,
    id: messageId,
    epk: b64urlEncode(ephemeralRaw),
    nonce: b64urlEncode(nonce),
    ct: b64urlEncode(ct),
  };
}

/**
 * Open an envelope with the recipient private key. Any tampering with
 * header, ephemeral key, nonce, or ciphertext fails authentication and
 * throws EnvelopeError("AUTH_FAILED"); plaintext is never returned for
 * an unauthenticated envelope.
 */
export async function openMessage(
  recipient: RecipientKeyPair,
  envelope: SealedEnvelope,
): Promise<string> {
  return openCore(recipient, envelope, ENVELOPE_VERSION);
}

async function openCore(
  recipient: RecipientKeyPair,
  envelope: SealedEnvelope,
  version: number,
): Promise<string> {
  if (!envelope || envelope.v !== version) {
    throw new EnvelopeError("UNSUPPORTED_VERSION", "envelope version not supported");
  }
  if (envelope.to !== recipient.fingerprint) {
    throw new EnvelopeError("WRONG_RECIPIENT", "envelope is not addressed to this key");
  }
  if (!envelope.id) throw new EnvelopeError("MALFORMED", "message id required");
  const ephemeralRaw = b64urlDecode(envelope.epk, "epk");
  const nonce = b64urlDecode(envelope.nonce, "nonce");
  const ct = b64urlDecode(envelope.ct, "ct");
  if (ephemeralRaw.length !== 32 || nonce.length !== 12 || ct.length < 16) {
    throw new EnvelopeError("MALFORMED", "envelope field lengths invalid");
  }
  const ephemeralKey = await crypto.subtle.importKey(
    "raw", ephemeralRaw as BufferSource, { name: "X25519" }, false, [],
  );
  const recipientRaw = b64urlDecode(recipient.publicKeyB64, "recipientPublicKey");
  let shared: ArrayBuffer;
  try {
    shared = await crypto.subtle.deriveBits(
      { name: "X25519", public: ephemeralKey }, recipient.privateKey, 256,
    );
  } catch {
    throw new EnvelopeError("AUTH_FAILED", "key agreement failed");
  }
  const key = await deriveMessageKey(shared, ephemeralRaw, recipientRaw, version);
  try {
    const plain = await crypto.subtle.decrypt(
      {
        name: "AES-GCM",
        iv: nonce as BufferSource,
        additionalData: aadBytes(envelope.to, envelope.id, version) as BufferSource,
      },
      key,
      ct as BufferSource,
    );
    return new TextDecoder().decode(plain);
  } catch {
    throw new EnvelopeError("AUTH_FAILED", "envelope authentication failed");
  }
}

export function serializeEnvelope(envelope: SealedEnvelope): string {
  return JSON.stringify(envelope);
}

export function parseEnvelope(text: string): SealedEnvelope {
  let value: unknown;
  try {
    value = JSON.parse(text);
  } catch {
    throw new EnvelopeError("MALFORMED", "envelope is not JSON");
  }
  const e = value as Partial<SealedEnvelope>;
  if (
    typeof e?.v !== "number" || typeof e?.to !== "string"
    || typeof e?.id !== "string" || typeof e?.epk !== "string"
    || typeof e?.nonce !== "string" || typeof e?.ct !== "string"
  ) {
    throw new EnvelopeError("MALFORMED", "envelope fields missing");
  }
  if (e.auth !== undefined && typeof e.auth !== "string") {
    throw new EnvelopeError("MALFORMED", "envelope fields missing");
  }
  return e as SealedEnvelope;
}

/** v2 seal: sender-authenticated (deniable), sender key hidden in ct. */
export async function sealAuthenticatedMessage(
  sender: RecipientKeyPair,
  recipientPublicKeyB64: string,
  messageId: string,
  plaintext: string,
): Promise<SealedEnvelope> {
  const recipientRaw = b64urlDecode(recipientPublicKeyB64, "recipientPublicKey");
  if (recipientRaw.length !== 32) {
    throw new EnvelopeError("MALFORMED", "recipient public key must be 32 bytes");
  }
  const senderRaw = b64urlDecode(sender.publicKeyB64, "senderPublicKey");
  const wrapper = JSON.stringify({ from: sender.publicKeyB64, text: plaintext });
  const env = await sealCore(
    AUTHENTICATED_ENVELOPE_VERSION, recipientPublicKeyB64, messageId, wrapper,
  );
  const mac = await senderAuthMac(
    sender.privateKey, recipientRaw, b64urlDecode(env.epk, "epk"),
    senderRaw, recipientRaw, authTranscript(env, sender.fingerprint),
  );
  return { ...env, auth: b64urlEncode(mac) };
}

/** v2 open. Rejects v1 (no downgrade) and, when expectedSenderPublicKeyB64
 * is given, any sender other than the paired peer. Plaintext is never
 * returned before the sender MAC verifies. */
export async function openAuthenticatedMessage(
  recipient: RecipientKeyPair,
  envelope: SealedEnvelope,
  expectedSenderPublicKeyB64?: string,
): Promise<AuthenticatedMessage> {
  if (!envelope || envelope.v !== AUTHENTICATED_ENVELOPE_VERSION) {
    throw new EnvelopeError("UNSUPPORTED_VERSION", "authenticated envelope v2 required");
  }
  if (typeof envelope.auth !== "string") {
    throw new EnvelopeError("SENDER_AUTH_FAILED", "missing sender authentication");
  }
  const givenMac = b64urlDecode(envelope.auth, "auth");
  if (givenMac.length !== 32) {
    throw new EnvelopeError("SENDER_AUTH_FAILED", "sender authentication malformed");
  }
  const wrapperText = await openCore(recipient, envelope, AUTHENTICATED_ENVELOPE_VERSION);
  let wrapper: { from?: unknown; text?: unknown };
  try { wrapper = JSON.parse(wrapperText); } catch {
    throw new EnvelopeError("SENDER_AUTH_FAILED", "sender wrapper malformed");
  }
  if (typeof wrapper.from !== "string" || typeof wrapper.text !== "string") {
    throw new EnvelopeError("SENDER_AUTH_FAILED", "sender wrapper malformed");
  }
  const senderRaw = b64urlDecode(wrapper.from, "from");
  if (senderRaw.length !== 32 || b64urlEncode(senderRaw) !== wrapper.from) {
    throw new EnvelopeError("SENDER_AUTH_FAILED", "sender key malformed");
  }
  if (expectedSenderPublicKeyB64 !== undefined
      && wrapper.from !== expectedSenderPublicKeyB64) {
    throw new EnvelopeError("SENDER_AUTH_FAILED", "sender is not the expected peer");
  }
  const senderFingerprint = await fingerprintOf(senderRaw);
  const recipientRaw = b64urlDecode(recipient.publicKeyB64, "recipientPublicKey");
  const mac = await senderAuthMac(
    recipient.privateKey, senderRaw, b64urlDecode(envelope.epk, "epk"),
    senderRaw, recipientRaw, authTranscript(envelope, senderFingerprint),
  );
  if (!constantTimeEqual(mac, givenMac)) {
    throw new EnvelopeError("SENDER_AUTH_FAILED", "sender authentication failed");
  }
  return { text: wrapper.text, senderPublicKeyB64: wrapper.from, senderFingerprint };
}
