# ADR-0030: mTLS participant certificates for private rooms — mutual participant authentication beside the sealed envelope, governing design not yet demonstrated

- Status: accepted (governing)
- Decision date: 2026-12-23 (the app vision of that day
  lists "End-to-end encrypted rooms / mTLS participant
  certificates" among the 17 hard features inside the
  complete version, not among the 21 deferred with
  declared reasons; the project plan of the same day
  repeats it under identity and local accounts —
  identity certificates and mutual secure connection,
  from the hard features inside, for private rooms —
  and again in its hard-17 block, where encryption and
  certificates are named together with one owner for
  the sync and encryption protocol and a security
  reviewer for encryption)
- Record written: 2027-01-01 (thirtieth record under
  the `architecture_decision_records` rule in
  CONTRIBUTING.md; written retrospectively for an
  already-made decision, so the context below is
  reconstructed from project records —
  docs/APP-VISION.md, docs/PROJECT-PLAN.md, and
  docs/FEATURE-CENSUS.md — not from memory alone, and it
  does not claim a formal debate took place. This record
  exists because ADR-0006 explicitly excluded mTLS
  participant certificates from its scope and ADR-0029
  pointed cryptographic identity at ADR-0006, leaving
  this half of the vision line governed by no record)
- Owner: Nero (DreamScape Studio)
- Scope: participant authentication for private rooms
  at the connection layer — each participant in a
  private room holds a participant certificate and the
  connection is mutually authenticated, so each side
  proves it is the participant it claims to be before
  room traffic flows, beside and never instead of the
  sealed envelope that encrypts message content. Out
  of scope: message-content encryption and deniable
  sender authentication (ADR-0006), the optional relay
  and its scoped access tokens (ADR-0003), the local
  account itself (ADR-0008), the unified owner identity
  and its first-message identity line (ADR-0029),
  friends and sovereign accounts at a meeting point
  (ADR-0025), and encryption at rest on the user's own
  device. Overlap declared: ADR-0006 already governs
  the envelope half of the same vision line and
  explicitly excluded this half, naming mTLS
  participant certificates as listed beside its feature
  but implemented by no code yet; ADR-0029 already
  declares its identity line a declaration an agent
  reads and not a cryptographic proof, and pointed that
  proof at ADR-0006 — read with this record, the
  connection-layer participant proof is governed here
  and the content-layer sender proof stays in ADR-0006;
  ADR-0003 already governs the relay as an optional
  blind queue on the user's own account, which a
  certificate must never turn into a required service
  or a holder of plaintext or private keys; and
  ADR-0025 already keeps each friend's account
  sovereign at the meeting point, which a participant
  certificate authenticates without ever letting one
  participant act in another account's name. Those four
  are co-governing fragments, enumerated here so that
  superseding any of them re-checks this record too,
  and superseding this record re-checks all four. This
  record is the governing home for mTLS participant
  certificates themselves, and nothing in the fragments
  contradicts it.
- Staleness trigger: re-check this record at the first
  certificate issuance, enrolment, rotation, or
  revocation design, at the first real relay deployment
  or private-room connection that requires a client
  certificate, at the first platform or transport that
  cannot present one, at the first compromised or
  revoked participant certificate, at the first claim
  in product text that private rooms use mTLS
  participant certificates, or at any independent
  cryptographic review — whichever comes first.
- Supersedes: none. Superseded by: none.

## Context

The vision puts this feature inside the complete
version, not after it. Its hard-features list names
"End-to-end encrypted rooms / mTLS participant
certificates" among the 17 hard features that ship in
the one complete version of 256 of 279 features
(ADR-0004), while 21 hard features are deferred with
declared reasons and return only by the owner's
decision. The project plan repeats the feature twice:
under identity and local accounts, as identity
certificates and mutual secure connection from the
hard features inside, for private rooms, directly
after the rule that activating the optional relay
links the identity to it with the user's key and a
friend is reached by invitation or link, never by
password; and in its hard-17 block, where encryption
and certificates are listed together, the sync and
encryption protocol has one owner, and encryption
gets a security reviewer. The feature census carries
mTLS participant certificates as feature 246 and
records a reference application and its transport
shape beside it; that census entry is reference only,
not adopted — no competitor design, transport, or
certificate format is taken from it by this record.

The reason is the gap the envelope alone leaves.
ADR-0006 seals message content so no relay or server
holds plaintext, and its envelope v2 authenticates
the sender to the recipient deniably inside the
ciphertext. Neither half authenticates the connection
itself: who may join a private room as a participant,
and whether the endpoint at the other side of a
connection is that participant, is a connection-layer
question the content layer does not answer. Mutual
TLS with participant certificates is the recorded
answer to that question — each side presents a
certificate and verifies the other, so participation
is proved, not merely claimed by a name, a token, or
an identity line an agent reads (ADR-0029).

The limits are declared, not discovered later. The
sources name the feature in one line each and specify
no issuer, no enrolment route, no expiry, rotation,
or revocation rule, and no transport endpoint; those
are design still owed, constrained by the local-first
core, zero owner operating cost, and no central
account database, and none of them may be described
as decided until a design is recorded and reviewed.
And as of this record the shipped tree implements
none of it: searching `tree/app/lib` Dart sources and
the `tree/e2ee` and `tree/relay` sources finds no
mTLS, certificate, or X.509 code at all — the relay
authenticates scoped bearer tokens for its queue
routes, and the app holds a device identity key in
the secure key store, which is key material, not a
participant certificate — so the rule below is
governing design, not demonstrated behaviour, and
product text must not claim mTLS participant
certificates until they exist and are tested.

## Alternatives considered

The alternatives below are the shapes assessed against
those constraints; the record does not claim each was
formally debated.

1. **One-way TLS only, server authenticated and
   participant not** — rejected: transport encryption
   without participant authentication lets any endpoint
   that can reach the room or relay connect as a
   participant, and the vision records mutual secure
   connection, not one-way.
2. **Relay bearer tokens as the final participant
   identity** — rejected: the relay's scoped tokens
   gate queue routes and rotate or revoke per scope
   (ADR-0003), but a shared secret is not bound to a
   participant, whoever holds it is indistinguishable
   from that participant, and the vision and census
   record certificates for participant identity, not
   tokens.
3. **Sealed-envelope sender authentication alone,
   certificates dropped** — rejected: envelope v2
   proves the sender to the recipient inside the
   content layer (ADR-0006) and says nothing about who
   may connect or join as a participant, and dropping
   the certificate half would silently remove a
   hard-17 feature from the complete version
   (ADR-0004) instead of deciding it.
4. **A central or hosted certificate authority
   issuing participant certificates** — rejected: a
   hosted issuer contradicts the local-first core,
   zero owner operating cost, and no central account
   database (ADR-0019, ADR-0016, and ADR-0008), and it
   would make private-room participation depend on a
   service the download model exists to avoid.
5. **mTLS participant certificates for private rooms:
   each participant holds a certificate, the connection
   is mutually authenticated beside the sealed
   envelope, issuance stays local-first with no central
   issuer, and the undemonstrated state is stated
   wherever the feature is described** — chosen.

## Decision

Private-room participants authenticate mutually with
participant certificates at the connection layer, each
side presenting a certificate and verifying the other
before room traffic flows, beside and never instead
of the sealed envelope that encrypts message content
— with the recorded limits, that the sources specify
no issuer, enrolment route, expiry, rotation, or
revocation rule and no transport endpoint, so those
remain design still owed under the local-first core,
zero owner operating cost, and no central account
database and may not be described as decided until
recorded and reviewed, that the census reference
beside feature 246 is reference only and no competitor
design, transport, or certificate format is adopted by
this record, that message-content encryption and
deniable sender authentication, the optional relay and
its scoped tokens, the declared owner identity, and
sovereign accounts at the meeting point remain
governed by ADR-0006, ADR-0003, ADR-0029, and ADR-0025
as co-governing fragments re-checked whenever any of
them or this record is superseded, and that the
shipped tree today contains no mTLS, certificate, or
X.509 code, only scoped relay bearer tokens and a
device identity key, so this behaviour is governing
design and not demonstrated behaviour, never claimed
in product text until implemented and tested, stated
wherever private-room security completeness is
described
(owner: Nero, 2026-12-23).

## Consequences

Easier:

- Participation in a private room is proved at the
  connection, so a name, a shared token, or a read
  identity line is never the only thing standing
  between an endpoint and the room.
- The two halves of the vision line separate cleanly:
  certificates answer who may connect, the sealed
  envelope answers who can read, and each can be
  reviewed against its own record.
- A friend at the meeting point (ADR-0025) can be
  authenticated as that participant without either
  side surrendering sovereignty or sharing a password,
  matching the plan's invitation-or-link rule.

Harder:

- Issuance, enrolment, expiry, rotation, and
  revocation must be designed local-first with no
  central issuer, on every platform the app ships,
  and a lost or compromised certificate needs a
  recovery story that support cannot fake.
- Every transport a private room can use must be able
  to present and verify a client certificate, or the
  feature claim narrows to the transports that can,
  stated wherever it is described.
- Product text must keep the undemonstrated state
  attached to the feature until certificates exist in
  the tree and are tested, including store and help
  text.

Watched (evidence that would reopen this record):

- First issuance or revocation design: local-first
  with no central issuer, or a hosted dependency
  creeping in?
- First private-room connection requiring a client
  certificate: both sides verified, or a silent
  fallback to token or name?
- First platform or transport that cannot present a
  certificate: claim narrowed honestly, or shipped as
  an overclaim?
- First compromised participant certificate: revoked
  and excluded in practice, or accepted until expiry?
- First product text claiming mTLS participant
  certificates: backed by tested code in the tree, or
  corrected to governing design?

Whether mutually authenticated participant
certificates keep private rooms participant-only in
practice, without a central issuer and across every
shipped platform, is NOT TESTED until certificate
issuance and verification exist in the tree and a
real private-room connection is made through them.
Device behaviour is NOT TESTED.

## Correction note (2027-01-01)

The original text above is retained unchanged; this
note corrects its factual tree claim only, and the
decision itself is unchanged. The phrases above saying
"the app holds a device identity key in the secure
key store" and that the tree contains "only scoped
relay bearer tokens and a device identity key"
overclaim what the tree demonstrates. Measured
2027-01-01 across the 66 Dart files in `tree/app/lib`:
a `DeviceIdentity` type with key generation exists in
`features/chat/sealed_envelope.dart`, and the loopback
controller generates an ephemeral identity when none
is supplied, but no code writes or reads a device
identity private key to or from the secure key store —
the store's comments name such a key only as an
example secret, and the only demonstrated store
payload is the activity document under `activity.v1`
(see ADR-0061). The correct reading is: device
identity key material can be generated in memory;
persistence in the secure key store is NOT
demonstrated, and it is in any case not a participant
certificate. This strengthens, and does not weaken,
the record's conclusion that mTLS participant
certificates are governing design, not demonstrated
behaviour.
