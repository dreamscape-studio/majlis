# ADR-0056: Ephemeral burn-after-read messages in the complete version — a message that deletes itself after reading, visibly labelled, never a secrecy promise, governing design not yet demonstrated

- Status: accepted (governing)
- Decision date: 2026-12-23 (the app vision of that
  day puts all 239 buildable features of the 279-feature
  census inside the one complete version, 256 of 279;
  ephemeral burn-after-read messages are one of the
  buildable 239)
- Record written: 2027-01-01 (fifty-sixth record
  under the `architecture_decision_records` rule in
  CONTRIBUTING.md; written retrospectively for an
  already-made decision, reconstructed from
  docs/APP-VISION.md and docs/FEATURE-CENSUS.md feature
  239 ephemeral burn-after-read messages — buildable
  for personal use, missing at the reference
  application, reference only and not adopted — not from
  memory alone, and it does not claim a formal debate
  took place. Before writing, every prior record body,
  ADR-0001 to ADR-0055, was searched in English and
  Arabic, whitespace-normalised, for this decision: no
  prior record governs burn-after-read messages in
  brief — "ephemeral" appears in ADR-0006 only as the
  cryptographic ephemeral X25519 keypair, and
  burn-after-read appears in ADR-0055 only as an
  out-of-scope line naming this feature separate and
  not decided there — so this is not an elaboration
  and creates no second governing copy)
- Owner: Nero (DreamScape Studio)
- Scope: ephemeral burn-after-read messages inside
  Majlis — a message the sender marks so that it
  deletes itself from the room after it is read, or
  after a declared time-to-live, computed and enforced
  on the user's device. Out of scope: end-to-end
  encryption of private rooms (ADR-0006), the
  off-the-record mode excluding agents (ADR-0055),
  retention and deletion policies for ordinary history
  (census feature 242, separate), hiding the human's
  email from members (census feature 240, separate),
  any hosted service, and any claim that burning makes
  a message secret from a reader who saw it, copied
  it, or photographed the screen. Overlap declared,
  nine co-governing fragments enumerated for re-check
  on supersession: ADR-0006 E2EE private rooms —
  encryption governs who can read in transit, burning
  governs how long a read message stays, and neither
  is sold as the other; ADR-0055 off-the-record mode —
  that mode excludes agents from a room, this feature
  expires one marked message, and burning a message
  never switches a room off the record; ADR-0013
  durable outbox — a marked message still undelivered
  is never silently lost, and its expiry while queued
  settles visibly, never as delivered; ADR-0024
  per-tool permissions, budget, and audit — marking,
  reading, and burning are audited acts, and no tool
  action is raised from a burned message after it
  burns; ADR-0020 shared and private knowledge — a
  burned message never enters shared team knowledge or
  any agent's private store by the app itself after it
  burns; ADR-0019 local-first — the expiry is computed
  and enforced on the user's device, and no hosted
  service decides when a message burns; ADR-0039
  bridges to other chat networks — a bridge must
  refuse or declare a burn-after-read message, never
  quietly carry it where burning cannot be enforced,
  and an unsealed crossing stays declared unsealed;
  ADR-0028 one
  home — one burn state per message, governed from one
  surface, not a second hidden timer elsewhere;
  ADR-0005 Simple and Pro — the mark and its label are
  visible in Simple exactly as in Pro, and Simple
  never hides that a message will burn or that it has
  burned.
- Staleness trigger: re-check this record at the first
  message marked to burn, at the first burned message
  found in history, knowledge, or an agent's store, at
  the first proposal to bridge a burn-after-read
  message to another network, at the first proposal to
  let an agent summarise a message before it burns, at
  the first product-text claim about burning, or at any
  proposal for burning to delete ordinary history by
  itself — whichever comes first.
- Supersedes: none. Superseded by: none.

## Context

The vision's complete version includes every buildable
census feature, and the census marks feature 239,
ephemeral burn-after-read messages, buildable for
personal use and missing at the reference application.
The census names a product beside the feature; under
ADR-0018 it is reference only, not adopted, and no
competitor design is taken from it. The neighbouring
records answer different questions: encryption
(ADR-0006) governs readability in transit, the
off-the-record mode (ADR-0055) excludes agents from a
room, and the durable outbox (ADR-0013) governs
undelivered messages. None answers "can a sender mark
one message to delete itself after reading, with that
mark visible and the burn honest" — that message state
is this record's.

The tree today does not demonstrate this. Measured
2027-01-01: 66 Dart files in tree/app/lib carry no
burn-after-read code — "ephemeral" there names only
the sealed envelope's ephemeral X25519 keypair, and no
message expiry, time-to-live, or burn state exists
behind any name. This is governing design, not
demonstrated behaviour, and product text must not claim
burn-after-read messages until a marked message is
shown burning in evidence.

Limits declared, not discovered later. The expiry is
computed and enforced on the user's device (ADR-0019);
the mark and its label are visible to every reader
before reading, in Simple exactly as in Pro
(ADR-0005), and marking, reading, and burning are
audited acts (ADR-0024). Burning is never a secrecy
promise: it does not hide a message from a reader who
saw it, copied it, or photographed the screen, and it
neither deletes nor hides ordinary history by itself —
retention and deletion keep their own undecided
feature. A burned message never enters shared team
knowledge or an agent's private store by the app
itself after it burns (ADR-0020), and a marked message
still undelivered settles visibly on expiry, never
silently lost and never as delivered (ADR-0013).

Design still owed, none invented here: what counts as
read, which time-to-live values are offered, how
queued or in-flight deliveries settle on expiry, how
the label reads in every language, how bridges refuse
or declare a marked message, how a summary request
before burning is refused, and what the audit entry
records.

## Alternatives considered

The alternatives below are shapes assessed against
those constraints; the record does not claim each was
formally debated.

1. **No burn-after-read, off-the-record only** —
   rejected: the complete version includes every
   buildable feature, and excluding agents from a room
   is not the same as expiring one marked message
   (ADR-0055).
2. **Silent expiry, no visible mark** — rejected:
   readers must see before reading that a message will
   burn; an unlabelled expiry misleads both ways
   (ADR-0005).
3. **Burning as a secrecy promise** — rejected: a
   reader who saw, copied, or photographed the message
   keeps it; burning expires the room copy, nothing
   more.
4. **Burning deletes ordinary history too** —
   rejected: only the marked message burns; retention
   and deletion of history keep their own feature
   (census feature 242).
5. **Local burn-after-read message state: visibly
   labelled, audited, never a secrecy promise** —
   chosen.

## Decision

Majlis carries ephemeral burn-after-read messages in
the complete version as one burn state per marked
message inside the download, its mark visible in Simple
exactly as in Pro — with the recorded limits, that the
expiry is computed and enforced on the user's device
and no hosted service decides when a message burns,
that marking, reading, and burning are audited acts,
that a burned message never enters shared team
knowledge or any agent's private store by the app
itself after it burns and no tool action is raised
from it after it burns, that a marked message still
undelivered settles visibly on expiry and never as
delivered, that burning is never a secrecy promise and
neither deletes nor hides ordinary history by itself,
that this is governing design not yet demonstrated in
the tree (66 Dart files, no burn-after-read code), and
that no burn-after-read claim may appear in product
text until a marked message is shown burning in
evidence (owner: Nero, 2026-12-23).

## Consequences

Easier:

- A sender can share one sensitive message without it
  staying in the room forever.
- A visible mark makes the expiry checkable before
  reading instead of surprising after it.
- Audited marking and burning keep the state honest
  after the message is gone.

Harder:

- Every history, knowledge, summary, and agent path
  must honour the burn, or one surviving copy voids it.
- Bridges and external routes must refuse or declare a
  marked message, never quietly carry it onward.
- The label must never read as a secrecy promise the
  feature does not make.

Watched (evidence that would reopen this record):

- First message marked to burn: mark visible before
  reading, or only after?
- First burn: room copy gone in fact, or only labelled
  burned?
- First burned message searched in history and
  knowledge: absent, or surviving somewhere?
- First summary request before burning: refused, or
  summarised into an agent's store?
- First bridge proposal for a marked message: refused
  or declared, or carried silently?
- First burn-after-read claim in product text: burning
  evidence behind it, or ahead of it?

Burn enforcement, labelling, audit entry, and bridge
refusal are NOT TESTED until a marked message is shown
burning. Device behaviour is NOT TESTED.
