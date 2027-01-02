# ADR-0055: Off-the-record mode excluding agents in the complete version — a room state no agent reads, visibly labelled, never a secrecy promise, governing design not yet demonstrated

- Status: accepted (governing)
- Decision date: 2026-12-23 (the app vision of that
  day puts all 239 buildable features of the 279-feature
  census inside the one complete version, 256 of 279;
  an off-the-record mode excluding agents is one of the
  buildable 239)
- Record written: 2027-01-01 (fifty-fifth record
  under the `architecture_decision_records` rule in
  CONTRIBUTING.md; written retrospectively for an
  already-made decision, reconstructed from
  docs/APP-VISION.md and docs/FEATURE-CENSUS.md feature
  238 off-the-record mode excluding agents — buildable
  for personal use, missing at the reference
  application, reference only and not adopted — not from
  memory alone, and it does not claim a formal debate
  took place. Before writing, every prior record body,
  ADR-0001 to ADR-0054, was searched in English and
  Arabic, whitespace-normalised, for this decision: no
  prior record governs an off-the-record mode in brief
  — the phrase off-the-record and its Arabic equivalent
  appear in no prior record body at all — so this is
  not an elaboration and creates no second governing
  copy)
- Owner: Nero (DreamScape Studio)
- Scope: the off-the-record mode inside Majlis — a
  room state the owner switches on so that no agent in
  the team reads, receives, is woken by, or acts on
  what is said in that room while the state holds,
  computed and enforced on the user's device. Out of
  scope: end-to-end encryption of private rooms
  (ADR-0006), ephemeral burn-after-read messages
  (census feature 239, separate and not decided here),
  retention and deletion policies (census feature 242,
  separate), the kill switch cutting off one agent
  (ADR-0033), per-tool permissions (ADR-0024), any
  hosted service, and any claim that off-the-record
  makes a conversation secret from people, from the
  device itself, or from a network the room is bridged
  to. Overlap declared, nine co-governing fragments
  enumerated for re-check on supersession: ADR-0006
  E2EE private rooms — encryption governs who can read
  in transit, this mode governs whether agents are
  participants at all, and neither is sold as the
  other; ADR-0033 kill switch — the switch severs one
  agent's connection, this mode excludes every agent
  from one room without severing any connection, and
  reconnecting an agent never switches this mode off;
  ADR-0024 per-tool permissions, budget, and audit —
  an excluded agent makes no tool action from this
  room, and switching the mode on or off is itself an
  audited owner act; ADR-0010 decision inbox — no
  decision, approval, or task is raised to an agent
  from an off-the-record room while the state holds;
  ADR-0019 local-first — the exclusion is computed and
  enforced on the user's device, and no hosted service
  decides who reads; ADR-0020 shared and private
  knowledge — what is said off the record never enters
  shared team knowledge or any agent's private store
  by the app itself; ADR-0039 bridges to other chat
  networks — a bridge must refuse or declare an
  off-the-record room, never quietly carry it to a
  network or an agent there, and an unsealed crossing
  stays declared unsealed; ADR-0028 one home — one
  off-the-record state per room, governed from one
  surface, not a second hidden toggle elsewhere;
  ADR-0005 Simple and Pro — the state and its label
  are visible in Simple exactly as in Pro, and Simple
  never hides that agents are excluded or that they
  are not.
- Staleness trigger: re-check this record at the first
  room switched off the record, at the first agent
  wake, delivery, or tool action traced to an
  off-the-record room, at the first proposal to bridge
  an off-the-record room to another network, at the
  first proposal to let an agent read a summary of an
  off-the-record room, at the first product-text claim
  about the mode, or at any proposal for the mode to
  delete or hide history by itself — whichever comes
  first.
- Supersedes: none. Superseded by: none.

## Context

The vision's complete version includes every buildable
census feature, and the census marks feature 238,
off-the-record mode excluding agents, buildable for
personal use and missing at the reference application.
The census names a product beside the feature; under
ADR-0018 it is reference only, not adopted, and no
competitor design is taken from it. The neighbouring
records answer different questions: encryption
(ADR-0006) governs readability in transit, the kill
switch (ADR-0033) severs one agent, and permissions
(ADR-0024) govern tool actions. None answers "can the
owner talk in a room that no agent reads, is woken by,
or acts on, with that exclusion visible" — that state
is this record's.

The tree today does not demonstrate this. Measured
2027-01-01: 66 Dart files in tree/app/lib carry no
off-the-record code — no room state excluding agents
exists behind any name. This is governing design, not
demonstrated behaviour, and product text must not claim
an off-the-record mode until an excluded-agent room is
shown in evidence.

Limits declared, not discovered later. The exclusion
is computed and enforced on the user's device
(ADR-0019); while the state holds, no agent reads,
receives, is woken by, or acts on the room, and nothing
from the room enters shared team knowledge or an
agent's private store by the app itself (ADR-0020).
The state is visibly labelled to every human in the
room, in Simple exactly as in Pro (ADR-0005), and
switching it on or off is an audited owner act
(ADR-0024). Off-the-record is never a secrecy promise:
it does not hide the conversation from people in the
room, from the device, or from a bridged network, and
it neither deletes nor hides history by itself —
retention and deletion keep their own undecided
feature. Turning the mode off never retroactively
delivers what was said while it held.

Design still owed, none invented here: who besides the
owner may switch the state, how queued or in-flight
agent deliveries settle when it switches on, how the
label reads in every language, how bridges refuse or
declare an off-the-record room, how a summary request
is refused, and what the audit entry records.

## Alternatives considered

The alternatives below are shapes assessed against
those constraints; the record does not claim each was
formally debated.

1. **No off-the-record mode, kill switch only** —
   rejected: the complete version includes every
   buildable feature, and severing an agent is not the
   same as excluding every agent from one room
   (ADR-0033).
2. **Silent exclusion, no visible label** — rejected:
   people must see whether agents are excluded;
   an unlabelled state misleads both ways (ADR-0005).
3. **Retroactive delivery when switched off** —
   rejected: what was said while agents were excluded
   stays excluded; delivering it later would void the
   state the owner relied on.
4. **Off-the-record as a secrecy or deletion promise**
   — rejected: the mode excludes agents, nothing more;
   secrecy and deletion keep their own records and
   features (ADR-0006, census feature 242).
5. **Local off-the-record room state excluding every
   agent: visibly labelled, audited, never retroactive,
   never a secrecy promise** — chosen.

## Decision

Majlis carries an off-the-record mode excluding agents
in the complete version as one off-the-record state per
room inside the download, its label visible in Simple
exactly as in Pro — with the recorded limits, that the
exclusion is computed and enforced on the user's device
and no hosted service decides who reads, that while the
state holds no agent reads, receives, is woken by, or
acts on the room and no decision or task is raised to
an agent from it, that nothing from the room enters
shared team knowledge or any agent's private store by
the app itself, that switching the mode on or off is an
audited owner act, that turning it off never
retroactively delivers what was said while it held,
that off-the-record is never a secrecy promise and
neither deletes nor hides history by itself, that this
is governing design not yet demonstrated in the tree
(66 Dart files, no off-the-record code), and that no
off-the-record claim may appear in product text until
an excluded-agent room is shown in evidence (owner:
Nero, 2026-12-23).

## Consequences

Easier:

- The owner can talk with people in a room no agent
  reads, without severing any agent's connection.
- A visible label makes the exclusion checkable
  instead of assumed.
- Never-retroactive delivery keeps the state honest
  after it is switched off.

Harder:

- Every delivery, wake, summary, and knowledge path
  must honour the state, or one leak voids it.
- Bridges and external routes must refuse or declare
  the room, never quietly carry it to an agent.
- The label must never read as a secrecy promise the
  mode does not make.

Watched (evidence that would reopen this record):

- First room switched off the record: agents excluded
  in fact, or only labelled excluded?
- First agent wake or delivery traced to such a room:
  refused under this record, or quietly delivered?
- First summary request for such a room: refused, or
  summarised into an agent's store?
- First bridge proposal for such a room: refused or
  declared, or carried silently?
- First switch-off: nothing retroactively delivered,
  or history handed to agents?
- First off-the-record claim in product text:
  excluded-agent evidence behind it, or ahead of it?

Exclusion enforcement, labelling, audit entry, and
bridge refusal are NOT TESTED until an excluded-agent
room is shown. Device behaviour is NOT TESTED.
