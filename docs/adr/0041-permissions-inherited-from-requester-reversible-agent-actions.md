# ADR-0041: Permissions inherited from the requester and reversible agent actions, both hard in the complete version — inheritance never widens, undo never promised where effects already left, governing design not yet demonstrated

- Status: accepted (governing)
- Decision date: 2026-12-23 (the app vision of that
  day lists permissions inherited from the requester
  and reversible agent actions together among the
  17 hard features inside the one complete version,
  and the project plan carries the same pair in its
  delegation model and in its hard-17 build block)
- Record written: 2027-01-01 (forty-first record
  under the `architecture_decision_records` rule in
  CONTRIBUTING.md; written retrospectively for an
  already-made decision, so the context below is
  reconstructed from project records —
  docs/APP-VISION.md, docs/PROJECT-PLAN.md, and
  docs/FEATURE-CENSUS.md — not from memory alone,
  and it does not claim a formal debate took place.
  Before writing, every prior record body,
  ADR-0001 to ADR-0040, was searched for this
  decision. This record is an explicit elaboration
  of one fragment of ADR-0024, which already governs
  both features in brief: its scope names
  permissions inherited from the requester and
  reversible agent actions as hard features in the
  version, its context and Decision sentence carry
  the same clause, and its staleness trigger covers
  the first inherited-permission or
  reversible-action claim made before those hard
  features are demonstrated. ADR-0024 remains the
  originating governing record; this record
  elaborates that fragment only — what inheritance
  may never widen, what reversibility may never
  promise, and design still owed — and where the
  two could be read differently, ADR-0024's clause
  and this elaboration must be re-checked together,
  never treated as two governing copies)
- Owner: Nero (DreamScape Studio)
- Scope: two hard features together, because both
  bound an agent acting for someone else: when an
  agent acts on a request, whose permissions bound
  the act, and after an agent acts, what undoing
  that act may honestly claim. Out of scope: the
  per-tool Allow/Ask/Block gate, per-agent budget,
  and audit trail themselves (ADR-0024, the
  originating record); separately scoped agent
  permissions, census feature 141, a buildable
  feature no source here decides in this record;
  approval before send, buy, or delete, census
  feature 137, which ADR-0024 already governs as
  an Ask state, not a separate mechanism; and
  stopping a reply or cutting off an agent
  (ADR-0032, ADR-0033), neither of which undoes
  tool actions already taken. Overlap declared:
  ADR-0025 already forbids inherited permissions
  crossing into another account's rights, so
  inheritance runs inside one account only, never
  letting a friend's agent act in the host owner's
  name; ADR-0014 already makes delegation written
  and decisions owner-only, so inheritance never
  converts an Ask into an Allow and never lets the
  requester or the agent decide what only the
  owner decides; ADR-0010 already governs the
  decision inbox an Ask lands in, with the
  requester named on the gated action, so an
  inherited-permission act that still raises an
  Ask carries both names into that inbox;
  ADR-0032 and ADR-0033 already declare reversible
  agent actions hard and not claimed until
  demonstrated, so stopping or cutting off never
  claims to undo actions or cost already spent;
  ADR-0035 and ADR-0036 already make drawn cycles
  and swarm fan-out inherit brakes, permissions,
  and budgets and never widen them, the same
  never-widen rule this record applies to a
  requester's rights; and ADR-0015 already sets
  evidence before done, so a reversal is claimed
  only on evidence the prior state is restored,
  never on the undo button having been pressed.
  Those eight records are co-governing fragments
  beside the originating ADR-0024, enumerated here
  so that superseding any of them re-checks this
  record too, and superseding this record
  re-checks all of them. ADR-0024 is the
  originating governing record for both features;
  this record is its elaboration, linked from
  ADR-0024, and nothing here contradicts it.
- Staleness trigger: re-check this record at the
  first act taken under inherited permissions, at
  the first act an agent takes wider than its
  requester could, at the first inherited act
  crossing into another account, at the first
  reversal offered or claimed, at the first
  irreversible act not declared irreversible
  before it ran, at the first partial reversal
  described as restored, or at the first claim in
  product text that Majlis inherits permissions or
  reverses agent actions — whichever comes first.
- Supersedes: none; elaborates the
  inherited-permissions and reversible-actions
  fragment of ADR-0024. Superseded by: none.

## Context

The vision counts the complete version at 256 of
279 census features: all 239 buildable features,
17 of the 38 hard features that need no hosted
server and no operating cost on the owner, 21 hard
features deferred with declared reasons, and 2
declared impossible and compensated. Among those
17 hard features inside the version, the vision
names permissions inherited from the requester and
reversible agent actions in one line. The census
lists them apart: feature 140, permissions
inherited from the requester, hard to build for
personal use and missing at the reference
application; and feature 144, reversible agent
actions, likewise hard and missing at the
reference application. The applications named
there are reference only, not adopted: no
competitor's inheritance model or undo design is
taken from them (ADR-0018). The project plan
states the pair twice: in its delegation model,
as hard-ins beside per-tool Allow/Ask/Block, a
budget limit per agent, and an audit log; and in
build block 9, the hard-17, where every feature
is done only with its test and evidence.

The recorded shape is a bound, not a grant. An
agent acting on a request acts inside the
requester's permissions, so asking an agent is
never a way to reach further than the requester
could reach alone; and an agent action is
reversible where its effects can honestly be
taken back, so a mistake is recoverable instead
of merely recorded. But the bounds are the
decision, not the features. Inheritance is the
narrower of the requester's rights, the agent's
own per-tool state, the written delegation
limits, and the budget (ADR-0024, ADR-0014); it
never widens any of them, never crosses into
another account (ADR-0025), and never answers an
Ask (ADR-0010). Reversibility is a claim about
effects, not about intentions: an act whose
effects stayed inside Majlis, or inside a route
that allows recall, can be reversed on evidence
(ADR-0015); an act already sent, bought,
published, spent, or deleted beyond recovery
cannot, and must be declared irreversible before
it runs, while its Ask can still stop it.

The limits are declared, not discovered later.
The vision and plan name the pair in one line
each and specify no inheritance scope or expiry,
no rule for chains where an agent asks another
agent, no conflict rule when requester and agent
permissions disagree beyond never-widen, no list
of which actions are reversible, no reversal
window, no handling of state changed since the
act, and no distinction between true undo and a
compensating act; the articulation below is a
2027 formalisation constrained by the fragments
above, and none of it may be described as
demonstrated until a design is recorded,
implemented, and reviewed. And as of this record
the shipped tree implements none of it: searching
`tree/app/lib` Dart sources (66 files) finds no
inherited-permission or reversible-action code at
all — the word inherits appears only in three
unrelated comments, reversible, requester, and
rollback appear nowhere, and undo appears only
inside a Portuguese localisation string — so the
rule below is governing design, not demonstrated
behaviour, and product text must not claim
inherited permissions or reversible actions until
they exist and are tested.

## Alternatives considered

The alternatives below are the shapes assessed
against those constraints; the record does not
claim each was formally debated.

1. **The agent's own permissions only, whoever
   asked** — rejected: a requester could then
   reach through an agent what the requester
   cannot reach alone, and the vision puts
   inheritance inside the complete version
   precisely to close that route.
2. **The requester's full rights, wholesale, for
   the length of the task** — rejected: wholesale
   inheritance would override the agent's own
   Block states, written limits, and budget
   (ADR-0024, ADR-0014) and, across accounts,
   break sovereignty outright (ADR-0025);
   inheritance narrows, it never grants.
3. **No reversibility: the audit trail is enough**
   — rejected: an audit trail records, it does
   not restore (ADR-0024), and the vision puts
   reversible actions inside the version; knowing
   exactly what was lost is not recovering it.
4. **Universal undo promised for every agent
   action** — rejected: effects that already left
   the app — a sent message read, money spent, a
   post published — cannot be unsent by Majlis,
   and promising otherwise is the fake-resolved
   shape ADR-0010 forbids, moved to undo;
   stopping and cut-off already refuse this claim
   (ADR-0032, ADR-0033).
5. **Permissions inherited from the requester as
   a never-widening bound inside one account, and
   reversible agent actions where effects can
   honestly be taken back, irreversible acts
   declared before they run, both hard in the
   complete version and the undemonstrated state
   stated wherever either is described** — chosen.

## Decision

Majlis includes permissions inherited from the
requester and reversible agent actions in the
complete version, both hard — an agent acting on
a request is bounded by the requester's
permissions, and an agent action is reversible
where its effects can honestly be taken back —
with the recorded limits, that the effective
bound is the narrower of the requester's rights,
the agent's per-tool Allow/Ask/Block state, the
written delegation limits, and the per-agent
budget, so inheritance never widens any of them
(ADR-0024, ADR-0014), that inheritance runs
inside one account only and never lets an agent
act in another account's name (ADR-0025), that
inheritance never converts an Ask into an Allow
and an Ask still lands in the decision inbox
with requester and agent both named, decided by
the owner alone (ADR-0010, ADR-0014), that every
inherited act and every reversal leaves an
audit-trail entry naming requester, agent, and
tool (ADR-0024), that a reversal is itself a
permitted, audited act claimed only on evidence
the prior state is restored, with a partial
reversal declared partial and never described as
restored (ADR-0015), that an act whose effects
already left Majlis or its route — sent, bought,
published, spent, or deleted beyond recovery —
is declared irreversible before it runs and is
never promised an undo, and stopping a reply or
cutting off an agent never claims to undo it
(ADR-0032, ADR-0033), that chains through other
agents, drawn cycles, and swarm fan-out inherit
the same bound and cannot widen it by delegation
or by being many (ADR-0035, ADR-0036), that no
competitor's inheritance or undo model is
adopted from the census references (ADR-0018),
that the vision and plan specify no inheritance
scope or expiry, chain rule, reversible-action
list, reversal window, changed-state handling,
or undo-versus-compensation distinction, so
those remain design still owed and may not be described as decided until recorded and reviewed,
and that the shipped tree today contains no
inherited-permission or reversible-action code,
so this behaviour is governing design and not demonstrated behaviour, never claimed in product
text until implemented and tested, stated
wherever either feature is described (owner:
Nero, 2026-12-23).

## Consequences

Easier:

- Asking an agent stops being a privilege
  escalation route: the requester's own bound
  travels with the request, and the audit trail
  shows both names when it matters.
- A mistaken act inside Majlis becomes
  recoverable instead of merely documented, which
  is what makes delegating real tools tolerable.
- Irreversibility declared before the act puts
  the owner's Ask exactly where being wrong
  cannot be taken back (ADR-0024).

Harder:

- Every tool path must know its requester, not
  just its agent — connectors, channels, scheduled
  check-ins, swarm workers — or inheritance is a
  bound with an open side door, the same bypass
  shape build block 2 tests for the gate itself.
- Reversal against changed state is the hard
  core: undoing an edit someone else has since
  built on can destroy newer work, so conflict
  handling is owed design, not a detail.
- Honest partial claims are permanent work:
  which actions reverse, which only compensate,
  and which never come back must stay stated per
  action, or the feature decays into a universal
  undo promise nobody can keep.

Watched (evidence that would reopen this record):

- First inherited act: bounded by the narrower
  of requester and agent, or wider than either?
- First Ask under inheritance: owner-decided
  with both names shown, or silently allowed?
- First reversal claimed: prior state restored
  on evidence, or button pressed and assumed?
- First irreversible act: declared before it
  ran, or discovered after?
- First product text claiming either feature:
  backed by tested code in the tree, or corrected
  to governing design?

Whether inheritance can bound every delivery
path without leaking the requester's wider
rights, and whether reversal can restore prior
state without destroying work done since, is
NOT TESTED until both exist in the tree and real
connected agents act and reverse under review.
Device behaviour is NOT TESTED.
