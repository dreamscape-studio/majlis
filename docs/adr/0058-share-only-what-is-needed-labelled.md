# ADR-0058: Share only what is needed in the complete version — every share carries the minimum for its named purpose, visibly labelled, never a secrecy promise, governing design not yet demonstrated

- Status: accepted (governing)
- Decision date: 2026-12-23 (the app vision of that
  day puts all 239 buildable features of the 279-feature
  census inside the one complete version, 256 of 279;
  sharing only what is needed is one of the
  buildable 239)
- Record written: 2027-01-01 (fifty-eighth record
  under the `architecture_decision_records` rule in
  CONTRIBUTING.md; written retrospectively for an
  already-made decision, reconstructed from
  docs/APP-VISION.md and docs/FEATURE-CENSUS.md feature
  241 share only what is needed — buildable for
  personal use, present at the reference application,
  reference only and not adopted — not from memory
  alone, and it does not claim a formal debate took
  place. Before writing, every prior record body,
  ADR-0001 to ADR-0057, was searched in English and
  Arabic for this decision: no prior record governs
  sharing only what is needed in brief — "share"
  appears as shared knowledge (ADR-0020), shared
  sheets (ADR-0037), and sharing at the meeting point
  (ADR-0025/0026), each governing a store or a surface,
  never a minimum-for-purpose rule over every share,
  and ADR-0057 named this feature separate and not
  decided there — so this is not an elaboration and
  creates no second governing copy)
- Owner: Nero (DreamScape Studio)
- Scope: every act by which Majlis itself shares
  information beyond its current holder — to a member,
  friend, agent, connector, bridge, export, or invite —
  carrying only the minimum the named purpose needs,
  with what is shared and why visibly labelled before
  or at the share. Out of scope: retention and
  deletion policies (census feature 242, separate),
  compliance exports and legal hold (census feature
  243, separate), the owner's own acts outside Majlis,
  and any claim that minimum sharing makes a share
  secret, anonymous, or recallable after it lands.
  Overlap declared, eleven co-governing fragments
  enumerated for re-check on supersession: ADR-0020
  shared and private knowledge — private stores never
  become shared by a share the purpose does not name;
  ADR-0024 per-tool permissions, budget, and audit —
  every share is a permitted, audited act, never a
  default; ADR-0025 friends sovereign accounts — a
  friend receives only what the meeting purpose names,
  never the owner's wider store; ADR-0038 connector
  catalog — a connector receives only the fields its
  named action needs; ADR-0039 bridges — a bridge
  carries only what the crossing purpose names, never
  room history by default; ADR-0051 audit log export —
  an export is a share, redacted and labelled partial
  where it is partial; ADR-0057 email hidden — the
  owner's address is never part of a minimum share by
  the app itself; ADR-0028 one home — one
  minimum-share rule governed from one surface, not
  per-screen trimming one screen can forget; ADR-0005
  Simple and Pro — the share label is visible in
  Simple exactly as in Pro, and Simple never hides
  what a share carries; ADR-0026 ambassador invites —
  an invite is a share, carrying only what joining
  needs; ADR-0037 shared sheets, databases, and
  whiteboards — a shared surface receives only the
  material its named purpose needs, never the wider
  store behind it.
- Staleness trigger: re-check this record at the first
  share surface to a member, friend, agent, connector,
  or bridge, at the first export or invite carrying
  member details, at the first share whose purpose
  cannot be named in one line, at the first product-text
  claim about sharing only what is needed, or at any
  proposal to share a whole store or history by
  default — whichever comes first.
- Supersedes: none. Superseded by: none.

## Context

The vision's complete version includes every buildable
census feature, and the census marks feature 241,
share only what is needed, buildable for personal use
and present at the reference application. The census
names a product beside the feature; under ADR-0018 it
is reference only, not adopted, and no competitor
design is taken from it. The neighbouring records
answer different questions: shared and private stores
(ADR-0020) govern where knowledge lives, permissions
(ADR-0024) govern whether an act may run, and the
hidden email (ADR-0057) governs one field. None
answers "when Majlis shares anything, how much goes,
for what named purpose, and is that visible" — that
minimum-share rule is this record's.

The tree today does not demonstrate this. Measured
2027-01-01: 66 Dart files in tree/app/lib carry no
minimum-share code — no share surface, purpose label,
or field-trimming rule exists behind any name. This
is governing design, not demonstrated behaviour, and
product text must not claim share-only-what-is-needed
until a share is shown carrying its labelled minimum
in evidence.

Limits declared, not discovered later. The minimum is
judged against a purpose named in one line; a share
whose purpose cannot be named does not go by default.
The label shows what is shared and why, in Simple
exactly as in Pro (ADR-0005), never a silent trim
that reads as the whole. Minimum sharing is never a
secrecy promise: what lands with a member, friend,
agent, connector, or another network is theirs to
keep, and the rule reaches no copy outside Majlis.
Private stores never become shared by an unnamed
purpose (ADR-0020), and every share stays a
permitted, audited act (ADR-0024).

Design still owed, none invented here: how a purpose
is named and shown, which fields each share type
carries, how trimming is checked before a share
lands, how a recipient sees that a share is a minimum
and not the whole, how the label reads in every
language, and what happens when a purpose legitimately
needs more than the first minimum.

## Alternatives considered

The alternatives below are shapes assessed against
those constraints; the record does not claim each was
formally debated.

1. **Share the whole store or history by default** —
   rejected: the complete version includes every
   buildable feature, and convenience is not a purpose.
2. **Silent trimming, no share label** — rejected: a
   trimmed share reads as the whole; what goes and why
   must be visible and honest (ADR-0005).
3. **Minimum sharing sold as secrecy** — rejected:
   what lands is kept by its recipient; the rule
   covers how much goes, nothing more.
4. **Per-screen trimming** — rejected: one forgotten
   screen voids it; one minimum-share rule governed
   from one surface (ADR-0028).
5. **One minimum-share rule: named purpose, labelled
   minimum, audited act, never a secrecy promise** —
   chosen.

## Decision

Majlis shares only what is needed in the complete
version as one minimum-share rule inside the download,
its share label visible in Simple exactly as in Pro —
with the recorded limits, that every share by the app
itself to a member, friend, agent, connector, bridge,
export, or invite carries only the minimum its named
one-line purpose needs and a share whose purpose
cannot be named does not go by default, that private
stores never become shared by an unnamed purpose and
the owner's email is never part of a minimum share by
the app itself, that every share is a permitted,
audited act and never a default, that minimum sharing
is never a secrecy promise, recalls nothing that has
landed, and reaches no copy outside Majlis, that this
is governing design not yet demonstrated in the tree
(66 Dart files, no minimum-share code), and that no
share-only-what-is-needed claim may appear in product
text until a share is shown carrying its labelled
minimum in evidence (owner: Nero, 2026-12-23).

## Consequences

Easier:

- Members, friends, and agents receive what the task
  needs, not the owner's whole store.
- A visible purpose label makes every share checkable
  instead of a silent hand-over.
- One governed rule keeps every share surface
  consistent.

Harder:

- Every share path — member, friend, agent, connector,
  bridge, export, invite — must name its purpose and
  trim to it, or one surface voids the rule.
- A purpose that legitimately grows must re-share
  visibly, never widen quietly.
- The label must never read as a secrecy promise the
  feature does not make.

Watched (evidence that would reopen this record):

- First share surface: labelled minimum for a named
  purpose, or whole store by default?
- First connector or bridge share: fields the action
  needs, or history carried along?
- First export or invite: minimum member details, or
  everything on file?
- First purpose that cannot be named in one line:
  share held, or sent anyway?
- First private store searched after a share: still
  private, or quietly shared?
- First share-only-what-is-needed claim in product
  text: share evidence behind it, or ahead of it?

Minimum-share trimming, purpose labelling, share
audit, and recipient labelling are NOT TESTED until a
share is shown carrying its labelled minimum. Device
behaviour is NOT TESTED.
