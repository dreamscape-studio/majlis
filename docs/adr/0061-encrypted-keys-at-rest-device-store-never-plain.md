# ADR-0061: Encrypted keys at rest in the complete version — device store, never plain files, governing design partly in tree, device NOT TESTED

- Status: accepted (governing)
- Decision date: 2026-12-23 (the app vision of that
  day puts all 239 buildable features of the 279-feature
  census inside the one complete version, 256 of 279;
  encrypted keys at rest is one of the buildable 239.
  Its census neighbour, feature 246 mTLS participant
  certificates, is hard and inside the 256 under
  ADR-0030, and is not decided here)
- Record written: 2027-01-01 (sixty-first record under
  the `architecture_decision_records` rule in
  CONTRIBUTING.md; written retrospectively for an
  already-made decision, reconstructed from
  docs/APP-VISION.md and docs/FEATURE-CENSUS.md feature
  245 encrypted keys at rest — buildable for personal
  use, partial at the reference application, reference
  only and not adopted — not from memory alone, and it
  does not claim a formal debate took place. Before
  writing, every prior record body, ADR-0001 to
  ADR-0060, was searched in English and Arabic for
  this decision: no prior record governs encrypted
  keys at rest in brief — "encryption at rest" appears
  only as an out-of-scope line in ADR-0006 and
  ADR-0030, "encrypted keys at rest" only as a
  separate-feature line in ADR-0060,
  and the credential rule is inherited in brief by
  ADR-0038 for connectors — and Arabic equivalents
  have zero hits, so this is not an elaboration and
  creates no second governing copy)
- Owner: Nero (DreamScape Studio)
- Scope: how Majlis stores long-lived secrets on the
  user's device — device identity key, relay tokens,
  agent and connector credentials — so no secret sits
  in a plain file, preference, log, export, or backup
  by the app itself. Out of scope: encryption in
  transit and the sealed envelope (ADR-0006), mTLS
  participant certificates (ADR-0030), key generation
  and rotation policy, recovery after device loss,
  copies a user or agent deliberately takes outside
  Majlis, and any claim that at-rest encryption hides
  secrets from the unlocked device's own owner or from
  a compromised running app. Overlap declared, ten
  co-governing fragments enumerated for re-check on
  supersession: ADR-0006 sealed envelope — transit
  encryption never substitutes for storage encryption,
  and neither half claims the other; ADR-0008
  self-service local accounts — no central credential
  store exists to leak, keys stay with the user;
  ADR-0019 local-first — secrets live on the user's
  device, never on a hosted service; ADR-0038
  connector catalog — connector credentials inherit
  this storage rule and are never in logs; ADR-0024
  per-tool permissions, budget, and audit — using a
  key is a permitted, audited action, and the audit
  names the act, never the secret value; ADR-0050
  configuration change log — secret values never
  written to the log, only the fact of change;
  ADR-0030 mTLS certificates — certificate private
  keys, when they exist, are secrets under this rule;
  ADR-0028 one home — one key-store boundary for every
  secret, not per-feature storage one feature can
  forget; ADR-0029 unified owner identity — a device
  identity key resting in this store is a cryptographic
  device key, never the owner identity itself and never
  a second owner identity; ADR-0051 audit log export —
  secret and credential values are never in an export,
  only the fact of their change as recorded.
- Staleness trigger: re-check this record at the first
  real-device key read or write, at the first Android
  or iOS platform folder, at the first secret found
  outside the key store, at the first backup or export
  carrying app data, at the first product-text claim
  about encrypted storage, or at any proposal to store
  a secret in a plain file for convenience — whichever
  comes first.
- Supersedes: none. Superseded by: none.

## Context

The vision's complete version includes every buildable
census feature, and the census marks feature 245,
encrypted keys at rest, buildable for personal use and
partial at the reference application. The census names
products beside the feature; under ADR-0018 they are
reference only, not adopted, and no competitor design
is taken from them. The neighbouring records answer
different questions: the sealed envelope (ADR-0006)
governs messages in transit, connectors (ADR-0038)
inherit a credential rule for one surface, and the
change log (ADR-0050) governs redaction. None answers
"where may a long-lived secret rest on the device, and
what stops a feature from writing one plainly" — that
storage rule is this record's.

The tree today partly demonstrates this, and the limit
is stated plainly. Measured 2027-01-01: 66 Dart files
in tree/app/lib include
features/security/secure_key_store.dart — one KeyStore
boundary, namespaced keys, empty secrets rejected,
production backend flutter_secure_storage
(BSD-3-Clause) with Android KeyStore-wrapped AES-GCM
and Apple Keychain first-unlock, migrateWithBackup
false — wired in main.dart under SecureActivityStore,
with the choice and open items recorded in
tree/docs/KEY-STORAGE.md (2026-12-26). What is not
demonstrated: tests run against a fake backend, the
app has linux/ and web/ folders only with no android/
or ios/ folder, Auto Backup exclusion is an open item,
and no device identity key, relay token, or connector
credential is shown resting in the store in evidence.
Real-device secure storage is NOT TESTED, and product
text must not claim encrypted keys at rest until a
secret is shown stored and read back on a real device
with no plain copy beside it.

Limits declared, not discovered later. Every
long-lived secret rests only in the device key store
behind the one boundary (ADR-0028): never a plain
file, preference, log, export, or backup by the app
itself. A restored device re-pairs instead of
inheriting keys. Using a key is a permitted, audited
act that never records the value (ADR-0024, ADR-0050).
At-rest encryption is never a secrecy promise against
the unlocked device's owner or a compromised running
app; it governs what Majlis writes to storage, nothing
more.

Design still owed, none invented here: key generation
and rotation, per-secret biometric gating, backup
exclusion per platform, behaviour on Linux, Windows,
and web backends, deletion and re-pairing flows, and
how the storage state reads to the owner in every
language.

## Alternatives considered

The alternatives below are shapes assessed against
those constraints; the record does not claim each was
formally debated.

1. **Plain files with careful permissions** — rejected:
   one backup, sync, or log sweep carries every secret;
   permission bits are not encryption.
2. **A hosted credential vault** — rejected: it
   recreates the central store ADR-0008 refuses and a
   service the owner must operate (ADR-0016).
3. **Per-feature storage** — rejected: the ADR-0028
   failure shape; one feature storing plainly voids
   the rule for its secret.
4. **Encryption sold as secrecy** — rejected: the
   unlocked device and the running app are not reached;
   the boundary governs storage, nothing more.
5. **One device key-store boundary, encrypted at rest,
   never plain, never a secrecy promise** — chosen.

## Decision

Majlis carries encrypted keys at rest in the complete
version as one device key-store boundary for every
long-lived secret — with the recorded limits, that no
secret rests in a plain file, preference, log, export,
or backup by the app itself, that a restored device
re-pairs instead of inheriting keys, that using a key
is a permitted, audited act never recording the value,
that at-rest encryption is never a secrecy promise
against the unlocked device's owner or a compromised
running app, that this is governing design partly in
the tree (secure_key_store.dart wired under
SecureActivityStore, fake-backend tests, linux/ and
web/ folders only) with real-device storage NOT
TESTED, and that no encrypted-storage claim may appear
in product text until a secret is shown stored and
read back on a real device with no plain copy beside
it (owner: Nero, 2026-12-23).

## Consequences

Easier:

- One boundary makes every secret's storage checkable
  instead of per-feature habit.
- Connector, relay, and identity slices inherit the
  rule instead of reinventing storage.
- Backup and log sweeps have one named place secrets
  must never appear.

Harder:

- Every new secret must route through the boundary,
  or one plain write voids the rule.
- Platform backends differ; per-platform behaviour
  must be proven per platform, never borrowed.
- Re-pairing after restore must stay usable without
  weakening the no-inherit rule.

Watched (evidence that would reopen this record):

- First real-device read/write: encrypted store, or
  plain copy beside it?
- First Android folder: Auto Backup exclusion in
  place, or secrets riding backups?
- First connector credential: inside the boundary, or
  found in a file or log?
- First restore: re-pairing, or inherited keys?
- First encrypted-storage claim in product text:
  device evidence behind it, or ahead of it?

Real-device key storage, backup exclusion, connector
credential storage, and restore re-pairing are NOT
TESTED until a secret is shown stored and read back on
a real device. Device behaviour is NOT TESTED.
