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
// What this is NOT (stated honestly, see docs/E2EE-ENVELOPE.md):
// - No sender authentication: anyone who knows a recipient public key
//   can seal a message to it. Sender identity/signatures are a later
//   slice and must not be claimed from this layer.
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
const HKDF_INFO = new TextEncoder().encode("majlis/e2ee/v1");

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
): Promise<CryptoKey> {
  const salt = new Uint8Array(ephemeralRaw.length + recipientRaw.length);
  salt.set(ephemeralRaw, 0);
  salt.set(recipientRaw, ephemeralRaw.length);
  const base = await crypto.subtle.importKey(
    "raw", sharedSecret, "HKDF", false, ["deriveKey"],
  );
  return crypto.subtle.deriveKey(
    { name: "HKDF", hash: "SHA-256", salt: salt as BufferSource, info: HKDF_INFO as BufferSource },
    base,
    { name: "AES-GCM", length: 256 },
    false,
    ["encrypt", "decrypt"],
  );
}

function aadBytes(to: string, id: string): Uint8Array {
  return new TextEncoder().encode(`majlis/e2ee/v${ENVELOPE_VERSION}:${to}:${id}`);
}

/** Seal UTF-8 plaintext to a recipient public key (base64url raw). */
export async function sealMessage(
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
  const key = await deriveMessageKey(shared, ephemeralRaw, recipientRaw);
  const to = await fingerprintOf(recipientRaw);
  const nonce = crypto.getRandomValues(new Uint8Array(12));
  const ct = new Uint8Array(await crypto.subtle.encrypt(
    {
      name: "AES-GCM",
      iv: nonce as BufferSource,
      additionalData: aadBytes(to, messageId) as BufferSource,
    },
    key,
    new TextEncoder().encode(plaintext) as BufferSource,
  ));
  return {
    v: ENVELOPE_VERSION,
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
  if (!envelope || envelope.v !== ENVELOPE_VERSION) {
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
  const key = await deriveMessageKey(shared, ephemeralRaw, recipientRaw);
  try {
    const plain = await crypto.subtle.decrypt(
      {
        name: "AES-GCM",
        iv: nonce as BufferSource,
        additionalData: aadBytes(envelope.to, envelope.id) as BufferSource,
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
  return e as SealedEnvelope;
}
