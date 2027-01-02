# ADR-0059: Retention and deletion policies in the complete version — owner-set, visibly labelled, audited, never an erasure promise, governing design not yet demonstrated

- Status: accepted (governing)
- Decision date: 2026-12-23 (the app vision of that
  day puts all 239 buildable features of the 279-feature
  census inside the one complete version, 256 of 279;
  retention and deletion policies are one of the
  buildable 239)
- Record written: 2027-01-01 (fifty-ninth record
  under the `architecture_decision_records` rule in
  CONTRIBUTING.md; written retrospectively for an
  already-made decision, reconstructed from
  docs/APP-VISION.md and docs/FEATURE-CENSUS.md feature
  242 retention and deletion policies — buildable for
  personal use, partial at the reference application,
  reference only and not adopted — not from memory
  alone, and it does not claim a formal debate took
  place. Before writing, every prior record body,
  ADR-0001 to ADR-0058, was searched in English and
  Arabic for this decision: no prior record governs
  retention and deletion policies in brief —
  "retention" appears as relay offline retention
  (ADR-0003), the relay retention surface large files
  would bring (ADR-0027), design-still-owed retention
  notes (ADR-0046 to ADR-0054), and out-of-scope lines
  naming census feature 242 separate and not decided
  there (ADR-0055, ADR-0056, ADR-0057, ADR-0058) — so
  this is not an elaboration and creates no second
  governing copy)
- Owner: Nero (DreamScape Studio)
- Scope: how long Majlis itself keeps what it holds —
  messages, shared and private knowledge, task and
  audit records, and local copies — and how material
  past its policy is archived or deleted, under a
  policy the owner sets and can see. Out of scope:
  compliance exports and legal hold (census feature
  243, hard and separate), workspace data isolation
  (census feature 244, separate), burn-after-read
  marked messages (ADR-0056), off-the-record rooms
  (ADR-0055), copies already landed with a member,
  friend, agent, connector, or another network, and
  any claim that deletion by Majlis erases a copy
  outside Majlis. Overlap declared, eleven
  co-governing fragments enumerated for re-check on
  supersession: ADR-0027 data stays light — old
  material archived and compressed under a per-group
  limit is the light-data fragment this policy must
  not contradict; ADR-0019 local-first — what is kept
  lives with the user, so retention is enforced on
  the user's device, never by a hosted service;
  ADR-0020 shared and private knowledge — a policy
  names which store it covers, and deleting shared
  material never silently deletes a private store, or
  the reverse; ADR-0024 per-tool permissions, budget,
  and audit — setting, changing, and running a policy
  are permitted, audited acts, never a silent default;
  ADR-0050 configuration change log — a policy change
  is a logged change, and deletion never edits or
  deletes a log entry as if it never stood;
  ADR-0051 audit log export — an export taken before
  deletion is a copy outside this policy's reach and
  is labelled as such; ADR-0056 burn-after-read — a
  marked message burns by its own rule, ordinary
  history only by this policy; ADR-0055
  off-the-record — the mode neither deletes nor hides
  history by itself, this policy governs that history;
  ADR-0003 optional free relay — relay-held copies
  follow the relay's measured retention, declared,
  never assumed deleted when the local copy is;
  ADR-0028 one home — one retention rule governed
  from one surface, not per-screen deletion one screen
  can forget; ADR-0005 Simple and Pro — the policy
  and what it will delete are visible in Simple
  exactly as in Pro, and Simple never hides a coming
  deletion.
- Staleness trigger: re-check this record at the first
  retention setting, at the first policy-driven archive
  or deletion, at the first deletion touching audit or
  task records, at the first product-text claim about
  retention or deletion, or at any proposal to keep
  everything forever or delete silently by default —
  whichever comes first.
- Supersedes: none. Superseded by: none.

## Context

The vision's complete version includes every buildable
census feature, and the census marks feature 242,
retention and deletion policies, buildable for
personal use and partial at the reference application.
The census names products beside the feature; under
ADR-0018 they are reference only, not adopted, and no
competitor design is taken from them. The neighbouring
records answer different questions: data stays light
(ADR-0027) governs size and archiving pressure, the
change log (ADR-0050) governs how changes are recorded,
and burn-after-read (ADR-0056) governs one marked
message. None answers "how long does Majlis keep what
it holds, who sets that, what happens when the period
ends, and is that visible before it happens" — that
retention rule is this record's.

The tree today does not demonstrate this. Measured
2027-01-01: 66 Dart files in tree/app/lib carry no
retention-policy code — no retention setting, policy
surface, or policy-driven archive or deletion exists
behind any name. This is governing design, not
demonstrated behaviour, and product text must not
claim retention and deletion policies until a policy
is shown archiving or deleting labelled material in
evidence.

Limits declared, not discovered later. The owner sets
the policy and sees what it covers and what it will
archive or delete before it runs, in Simple exactly
as in Pro (ADR-0005); no period is invented here and
no silent default deletes history the owner never
agreed to lose. Running a policy is a permitted,
audited act (ADR-0024), and deletion never rewrites
what remains: a deleted span is labelled deleted, not
presented as if it never stood (ADR-0050). Retention
is never an erasure promise: copies already landed
with a member, friend, agent, connector, export, or
another network are outside Majlis, and relay-held
copies follow the relay's declared retention
(ADR-0003), never assumed gone with the local copy.

Design still owed, none invented here: which material
classes a policy covers, what periods are offered,
archive versus delete per class, how shared and
private stores differ, how audit and task records are
reconciled with the append-only log, what happens to
backups and relay copies, how a coming deletion is
announced and undone before it runs, and how the
policy reads in every language.

## Alternatives considered

The alternatives below are shapes assessed against
those constraints; the record does not claim each was
formally debated.

1. **Keep everything hot forever, no policy** —
   rejected: unbounded history is the ADR-0027 failure
   shape, and the complete version includes this
   buildable feature.
2. **Silent deletion by a hidden default** — rejected:
   history the owner never agreed to lose must not
   vanish unseen (ADR-0005, ADR-0024).
3. **Deletion sold as erasure everywhere** — rejected:
   copies outside Majlis are not reached; the policy
   covers what Majlis holds, nothing more.
4. **Per-screen deletion rules** — rejected: one
   forgotten screen voids it; one retention rule
   governed from one surface (ADR-0028).
5. **One owner-set policy: visible, labelled, audited,
   never an erasure promise** — chosen.

## Decision

Majlis carries retention and deletion policies in the
complete version as one owner-set policy inside the
download, visible in Simple exactly as in Pro — with
the recorded limits, that the owner sets what the
policy covers and sees what it will archive or delete
before it runs and no silent default deletes history,
that setting, changing, and running the policy are
permitted, audited acts and a deleted span is labelled
deleted never presented as if it never stood, that
shared and private stores are named separately and
neither is silently deleted by a policy for the other,
that retention is never an erasure promise and reaches
no copy outside Majlis and relay-held copies follow
the relay's declared retention, that this is governing
design not yet demonstrated in the tree (66 Dart
files, no retention-policy code), and that no
retention or deletion claim may appear in product text
until a policy is shown archiving or deleting labelled
material in evidence (owner: Nero, 2026-12-23).

## Consequences

Easier:

- The owner decides how long history lives instead of
  discovering a hidden default after it ran.
- A visible policy makes every archive and deletion
  checkable instead of silent.
- One governed rule keeps every store consistent.

Harder:

- Every store — messages, shared and private
  knowledge, task and audit records, relay copies —
  must name its coverage, or one surface voids it.
- Audit retention must reconcile with the append-only
  log without rewriting what remains.
- The label must never read as an erasure promise the
  feature does not make.

Watched (evidence that would reopen this record):

- First retention setting: owner-set and visible, or
  hidden default?
- First policy run: labelled archive or deletion, or
  silent disappearance?
- First deletion touching audit records: span labelled
  deleted, or history rewritten?
- First shared-store policy: private store untouched,
  or quietly deleted with it?
- First relay copy after local deletion: declared
  relay retention, or assumed gone?
- First retention claim in product text: policy
  evidence behind it, or ahead of it?

Retention setting, policy-driven archive and deletion,
deleted-span labelling, and relay-copy declaration are
NOT TESTED until a policy is shown archiving or
deleting labelled material. Device behaviour is
NOT TESTED.
