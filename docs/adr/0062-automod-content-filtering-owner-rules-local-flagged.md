# ADR-0062: Automod content filtering in the complete version — owner rules, local, flagged never silently deleted, governing design not yet demonstrated

- Status: accepted (governing)
- Decision date: 2026-12-23 (the app vision of that
  day puts all 239 buildable features of the 279-feature
  census inside the one complete version, 256 of 279;
  automod content filtering is one of the buildable 239.
  Its census neighbour, feature 248 no training on
  customer data, is separate and is not decided here)
- Record written: 2027-01-01 (sixty-second record under
  the `architecture_decision_records` rule in
  CONTRIBUTING.md; written retrospectively for an
  already-made decision, reconstructed from
  docs/APP-VISION.md and docs/FEATURE-CENSUS.md feature
  247 automod content filtering — buildable for personal
  use, missing at the reference application, reference
  only and not adopted — not from memory alone, and it
  does not claim a formal debate took place. Before
  writing, every prior record body, ADR-0001 to
  ADR-0061, was searched in English and Arabic for
  this decision: no prior record governs automod in
  brief — "moderation" appears only as a server-side
  proposal to re-check in ADR-0006 and as bridge
  design still owed in ADR-0039, automod and content
  filtering appear in none, and Arabic equivalents
  have zero hits — so this is not an elaboration and
  creates no second governing copy)
- Owner: Nero (DreamScape Studio)
- Scope: how Majlis flags content matching rules the
  owner set, inside rooms the owner runs, so abusive
  or unwanted content is surfaced without a hosted
  moderation service reading private rooms. Out of
  scope: server-side moderation of sealed rooms,
  rules imposed by anyone but the owner, judging
  truth or intent, bridge-network moderation on the
  far side, and any claim that filtering catches
  everything or that unflagged content is safe.
  Overlap declared, eight co-governing fragments
  enumerated for re-check on supersession: ADR-0006
  sealed envelope — filtering runs on the user's
  device, never by breaking the envelope for a
  server; ADR-0019 local-first — rules and flags live
  with the user, no hosted service; ADR-0010 decision
  inbox — a flag needing judgement goes to the owner,
  never fake-resolved; ADR-0024 per-tool permissions
  and audit — a filter action is permitted and
  audited, naming rule and content, never secret
  values; ADR-0039 bridges — bridged content keeps
  its attribution, and far-side moderation is the far
  network's, declared not assumed; ADR-0055
  off-the-record mode — excluded-agent rooms are not
  read by agents, and automod never becomes a route
  around that exclusion; ADR-0028 one home — one
  filter surface and rule set, not per-room copies
  that drift; ADR-0005 Simple and Pro — the flag and
  its reason read plainly in Simple exactly as in Pro.
- Staleness trigger: re-check this record at the first
  filter rule, the first flagged message, the first
  bridged message filtered, the first proposal for a
  hosted or server-side filter, the first product-text
  claim about automod, or any proposal to delete
  flagged content silently — whichever comes first.
- Supersedes: none. Superseded by: none.

## Context

The vision's complete version includes every buildable
census feature, and the census marks feature 247,
automod content filtering, buildable for personal use
and missing at the reference application. The census
names products beside the feature; under ADR-0018 they
are reference only, not adopted, and no competitor rule
set or design is taken from them. The neighbouring
records answer different questions: the sealed envelope
(ADR-0006) governs who can read a room, bridges
(ADR-0039) govern content crossing networks, and the
decision inbox (ADR-0010) governs owner judgement.
None answers "what happens when content matches a rule
the owner set, and who decided that rule" — that
filtering rule is this record's.

The tree today does not demonstrate this, and the limit
is stated plainly. Measured 2027-01-01: 66 Dart files
in tree/app/lib carry no automod, content-filtering, or
moderation code. This is governing design, not
demonstrated behaviour, and product text must not claim
automod until a message is shown flagged by an
owner-set rule on the user's device, with its reason
shown and the owner's judgement recorded.

Limits declared, not discovered later. Rules are the
owner's, set and changed by the owner, visible to the
owner in Simple exactly as in Pro. Filtering runs
locally; no hosted service reads rooms to filter them,
and sealed rooms are never opened for a server.
Flagged content is labelled with the rule that matched
and held for the owner's judgement where judgement is
needed; it is never silently deleted, never silently
passed, and a flag is never a verdict on truth or
intent. Unflagged is never labelled safe. Every filter
action is permitted and audited. Automod is never a
route around off-the-record exclusion, and bridged
content keeps its attribution with far-side moderation
declared, not assumed.

Design still owed, none invented here: rule kinds and
matching, default rules if any, hold versus label per
rule, appeal and reversal, per-room versus team-wide
rules, language coverage of matching, and how flags
read in every language.

## Alternatives considered

The alternatives below are shapes assessed against
those constraints; the record does not claim each was
formally debated.

1. **Hosted moderation service** — rejected: a service
   reading rooms breaks the sealed envelope and
   recreates operating cost (ADR-0006, ADR-0016).
2. **Silent auto-delete on match** — rejected: content
   gone with no label, no judgement, and no audit
   trail the owner can check.
3. **Imported competitor rule sets** — rejected:
   reference only under ADR-0018, and rules the owner
   never chose governing the owner's rooms.
4. **Filtering sold as safety** — rejected: unflagged
   content is unexamined, not safe; the flag names a
   rule match, nothing more.
5. **Owner rules, local filtering, flagged and
   labelled, owner judgement, never silently deleted**
   — chosen.

## Decision

Majlis carries automod content filtering in the
complete version as owner-set rules run on the user's
device — with the recorded limits, that no hosted
service reads rooms to filter them and sealed rooms
are never opened for a server, that flagged content is
labelled with the rule that matched and held for the
owner's judgement where judgement is needed, never
silently deleted or silently passed, that a flag is
never a verdict on truth or intent and unflagged is
never labelled safe, that every filter action is
permitted and audited, that automod is never a route
around off-the-record exclusion, that this is
governing design not yet demonstrated (66 Dart files,
no automod code), and that no automod claim may appear
in product text until a message is shown flagged by an
owner-set rule with its reason shown and the owner's
judgement recorded (owner: Nero, 2026-12-23).

## Consequences

Easier:

- The owner sets one rule set instead of reading every
  room for the same unwanted content.
- Flags arrive with the matched rule named, so
  judgement starts from a reason, not a mystery.
- Private rooms stay private; filtering needs no
  server reading them.

Harder:

- Local matching must stay fast and honest across
  languages, or flags mislead.
- Hold-versus-label choices can bury real messages if
  rules are broad; reversal must stay easy.
- Bridged content arrives under far-side rules too;
  both must be declared, never merged silently.

Watched (evidence that would reopen this record):

- First flagged message: rule and reason shown, or a
  bare removal?
- First sealed room: filtered locally, or opened for
  a server?
- First broad rule: real messages held, and reversal
  shown working?
- First bridged flag: attribution and far-side
  moderation declared, or assumed?
- First automod claim in product text: device evidence
  behind it, or ahead of it?

Automod filtering, flag labelling, owner judgement on
flags, and bridged-content filtering are NOT TESTED
until a message is shown flagged by an owner-set rule
on the user's device. Device behaviour is NOT TESTED.
