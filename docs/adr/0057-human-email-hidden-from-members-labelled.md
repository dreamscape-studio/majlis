# ADR-0057: Human email hidden from members in the complete version — the owner's email never shown to members or agents by the app, visibly labelled, never an anonymity promise, governing design not yet demonstrated

- Status: accepted (governing)
- Decision date: 2026-12-23 (the app vision of that
  day puts all 239 buildable features of the 279-feature
  census inside the one complete version, 256 of 279;
  hiding the human's email from members is one of the
  buildable 239)
- Record written: 2027-01-01 (fifty-seventh record
  under the `architecture_decision_records` rule in
  CONTRIBUTING.md; written retrospectively for an
  already-made decision, reconstructed from
  docs/APP-VISION.md and docs/FEATURE-CENSUS.md feature
  240 email hidden from members — buildable for
  personal use, present at the reference application,
  reference only and not adopted — not from memory
  alone, and it does not claim a formal debate took
  place. Before writing, every prior record body,
  ADR-0001 to ADR-0056, was searched in English and
  Arabic for this decision: no prior record governs
  hiding the human's email in brief — "email" appears
  in ADR-0056 only as an out-of-scope line naming this
  feature separate and not decided there, and in
  ADR-0038 as the email connector in the catalog,
  which governs connecting a mailbox, not hiding the
  address from members, and no prior record mentions
  an email address being shown or hidden — so this is
  not an elaboration and creates no second governing
  copy)
- Owner: Nero (DreamScape Studio)
- Scope: the human owner's email address inside Majlis
  — never displayed to members, friends, or agents by
  the app, in any room, profile, member list, invite,
  export, or audit view, with the hidden state visibly
  labelled where an address would otherwise appear.
  Out of scope: the owner's own account recovery and
  sign-in routes (ADR-0008), sharing only what is
  needed as a general rule (census feature 241,
  separate), retention and deletion policies (census
  feature 242, separate), any hosted service, and any
  claim that hiding the address makes the owner
  anonymous or unreachable outside Majlis. Overlap
  declared, nine co-governing fragments enumerated
  for re-check on supersession: ADR-0008 self-service
  local accounts — the address belongs to the owner's
  own account and recovery stays the owner's act, never
  a member-visible field; ADR-0029 unified owner
  identity — members see the one owner identity, never
  the address behind it; ADR-0025 friends sovereign
  accounts — a friend at the meeting point sees the
  owner identity, not the owner's email, and no agent
  acts in another account's name; ADR-0020 shared and
  private knowledge — the address never enters shared
  team knowledge or any agent's private store by the
  app itself; ADR-0024 per-tool permissions, budget,
  and audit — any owner act revealing the address is
  audited, and no tool action sends it by default;
  ADR-0038 connector catalog — connecting the owner's
  mailbox through a connector never makes the address
  a member-visible field, and no connector route
  displays it to members, friends, or agents;
  ADR-0039 bridges — a bridge never carries the
  owner's email to another network by the app itself;
  ADR-0028 one home — one hidden-address state governed
  from one surface, not per-screen hiding that one
  screen can forget; ADR-0005 Simple and Pro — the
  hidden label is visible in Simple exactly as in Pro,
  and Simple never hides that the address is hidden.
- Staleness trigger: re-check this record at the first
  member, friend, or agent surface that could show an
  address, at the first invite or export carrying
  member details, at the first bridge proposal that
  would carry member details, at the first owner act
  revealing the address, at the first product-text
  claim about a hidden email, or at any proposal to
  show the address by default — whichever comes first.
- Supersedes: none. Superseded by: none.

## Context

The vision's complete version includes every buildable
census feature, and the census marks feature 240,
email hidden from members, buildable for personal use
and present at the reference application. The census
names a product beside the feature; under ADR-0018 it
is reference only, not adopted, and no competitor
design is taken from it. The neighbouring records
answer different questions: unified identity (ADR-0029)
governs the name members see, sovereign accounts
(ADR-0025) govern friends meeting, and self-service
accounts (ADR-0008) govern recovery. None answers "is
the human's email address ever shown to members or
agents, and is that hidden state visible and honest" —
that address state is this record's.

The tree today does not demonstrate this. Measured
2027-01-01: 66 Dart files in tree/app/lib carry no
email-hiding code — the only "email" hit is a mentions
icon name, and no member profile, address field, or
hidden-address label exists behind any name. This is
governing design, not demonstrated behaviour, and
product text must not claim a hidden email until a
member surface is shown without the address in
evidence.

Limits declared, not discovered later. The address is
hidden from members, friends, and agents by the app
itself, in Simple exactly as in Pro (ADR-0005), and
the hidden state is labelled where an address would
otherwise appear, never a silent blank that reads as
missing data. Hiding is never an anonymity promise:
it does not hide the owner identity members already
see (ADR-0029), does not stop the owner revealing the
address by their own audited act (ADR-0024), and does
not reach copies outside Majlis. The address never
enters shared team knowledge or any agent's private
store by the app itself (ADR-0020), and no bridge
carries it onward (ADR-0039).

Design still owed, none invented here: which surfaces
carry the hidden label, how invites and exports name
members without addresses, how an owner reveal act is
confirmed and audited, how bridges refuse member
details, how the label reads in every language, and
what happens when a connector legitimately needs an
address the owner supplies.

## Alternatives considered

The alternatives below are shapes assessed against
those constraints; the record does not claim each was
formally debated.

1. **Email shown to members by default** — rejected:
   the complete version includes every buildable
   feature, and a member list is not a reason to hand
   out the owner's address.
2. **Silent blank, no hidden label** — rejected: a
   blank reads as missing data; the hidden state must
   be visible and honest (ADR-0005).
3. **Hiding sold as anonymity** — rejected: members
   still see the one owner identity; hiding covers
   one field, nothing more (ADR-0029).
4. **Per-screen hiding** — rejected: one forgotten
   screen voids it; one hidden-address state governed
   from one surface (ADR-0028).
5. **One hidden-address state: labelled, audited
   reveal, never an anonymity promise** — chosen.

## Decision

Majlis hides the human owner's email from members,
friends, and agents in the complete version as one
hidden-address state inside the download, its hidden
label visible in Simple exactly as in Pro — with the
recorded limits, that the app itself never displays
the address in any room, profile, member list, invite,
export, or audit view, that the address never enters
shared team knowledge or any agent's private store by
the app itself and no bridge carries it to another
network, that revealing it is only the owner's own
audited act and never a default, that hiding is never
an anonymity promise and reaches no copy outside
Majlis, that this is governing design not yet
demonstrated in the tree (66 Dart files, no
email-hiding code), and that no hidden-email claim may
appear in product text until a member surface is shown
without the address in evidence (owner: Nero,
2026-12-23).

## Consequences

Easier:

- The owner can invite members and friends without
  handing out a personal address.
- A visible hidden label makes the state checkable
  instead of a suspicious blank.
- One governed state keeps every surface consistent.

Harder:

- Every profile, invite, export, bridge, and agent
  path must honour the hiding, or one surface voids
  it.
- Connectors that legitimately need an address must
  ask the owner, never read it from a member field.
- The label must never read as an anonymity promise
  the feature does not make.

Watched (evidence that would reopen this record):

- First member surface: address absent with label, or
  shown somewhere?
- First invite or export: members named without
  addresses, or addresses carried?
- First agent store searched: address absent, or
  surviving somewhere?
- First bridge proposal with member details: refused
  or declared, or carried silently?
- First owner reveal: audited act, or a quiet toggle?
- First hidden-email claim in product text: surface
  evidence behind it, or ahead of it?

Email hiding, labelling, reveal audit, and bridge
refusal are NOT TESTED until a member surface is shown
without the address. Device behaviour is NOT TESTED.
