# ADR-0034: Team rules live inside the app as the one governing copy — external files are exports or pointers, never a second version that can conflict, governing design not yet demonstrated

- Status: accepted (governing)
- Decision date: 2026-12-23 (the app vision of that
  day states the team rules are inside the app
  itself, not external files whose copies conflict,
  under its identity-and-delegation section)
- Record written: 2027-01-01 (thirty-fourth record
  under the `architecture_decision_records` rule in
  CONTRIBUTING.md; written retrospectively for an
  already-made decision, so the context below is
  reconstructed from project records —
  docs/APP-VISION.md — not from memory alone, and it
  does not claim a formal debate took place. This
  record is an explicit elaboration of one fragment
  of ADR-0014, which already governs this decision
  in brief: its scope states the team rules live
  inside the app itself, one live copy, not in
  external files whose copies can conflict, its
  Decision sentence carries the same clause, and
  its staleness trigger covers the first team rule
  that must live outside the app. ADR-0014 remains
  the originating governing record; this record
  elaborates that fragment only — conflict winner,
  export status, change visibility, and design
  still owed — and where the two could be read
  differently, ADR-0014's clause and this
  elaboration must be re-checked together, never
  treated as two governing copies)
- Owner: Nero (DreamScape Studio)
- Scope: where the team's standing rules live, which
  copy governs when copies differ, and how a change
  reaches every agent. Out of scope: the content of
  any particular rule, written delegation limits in
  the first message to a new agent (ADR-0014,
  ADR-0029), shared and private knowledge stores
  (ADR-0020), and the audit trail of actions taken
  under the rules (ADR-0024). Overlap declared:
  ADR-0028 already forbids a second governing copy
  of a capability and allows pointers, and the rules
  are that rule applied to themselves; ADR-0027
  already requires one live copy per knowledge file,
  and the rules are the file whose stale copy does
  the most damage; ADR-0014 already makes delegation
  written and owner decisions final, so a rule
  change is an owner-visible act, never a silent
  edit an agent makes to its own copy; ADR-0020
  already separates shared team knowledge from
  private agent knowledge, and applying that
  separation here — this record's inference, not
  ADR-0020's wording — the rules sit on the shared
  side and no agent's private copy can override
  them. Those four are co-governing
  fragments, enumerated here so that superseding any
  of them re-checks this record too, and superseding
  this record re-checks all four. ADR-0014 is the
  originating governing record for where the team
  rules live; this record is its elaboration, linked
  from ADR-0014, and nothing here contradicts it.
- Staleness trigger: re-check this record at the
  first team-rules screen or store in the app, at
  the first rule change made inside the app, at the
  first export of the rules to an external file, at
  the first agent found working from a stale or
  external copy, at the first conflict between an
  in-app rule and an external file, or at the first
  claim in product text that the rules live inside
  the app — whichever comes first.
- Supersedes: none; elaborates the team-rules
  fragment of ADR-0014. Superseded by: none.

## Context

The vision puts the rules inside the app for one
stated reason: external files conflict. A team of
agents each holding its own copy of the rules —
a file uploaded here, a document pasted there, a
version saved before the last change — drifts into
as many rule sets as agents, and the drift is
invisible until two agents act on different rules
and both believe they complied. The vision's
identity-and-delegation section therefore states
the team rules are inside the app itself, not
external files whose copies conflict, beside the
written delegation limits, the one owner identity,
and owner-only decisions.

The recorded shape keeps one copy governing. The
rules live in the app, every agent reads the same
current version, a change is made once in that
copy and is visible as a change, and anything
outside the app — an exported file, a pasted
excerpt, a copy in an agent's own knowledge — is a
pointer or a snapshot that never governs: when it
differs from the in-app copy, the in-app copy wins
and the difference is a stale copy to refresh, not
a second opinion to reconcile. That is ADR-0028's
one-home rule and ADR-0027's one-live-copy rule
applied to the one text every other rule depends
on.

The limits are declared, not discovered later. The
vision states the home and the reason in one line
and specifies no rules screen, no versioning or
change history, no way an agent on a closed
platform reads the current version, no export
format, and no rule for which changes need the
owner's approval versus the leader's coordination;
the articulation below is a 2027 formalisation
constrained by the fragments above, and none of it
may be described as demonstrated until a design is
recorded, implemented, and reviewed. And as of this
record the shipped tree implements none of it:
searching `tree/app/lib` Dart sources (66 files)
finds no team-rules store or screen — the word
"rules" appears only in comments about key-store
rules and one save-manager design-rules note — so
the rule below is governing design,
not demonstrated behaviour, and product text must
not claim in-app team rules until they exist and
are tested.

## Alternatives considered

The alternatives below are the shapes assessed
against those constraints; the record does not
claim each was formally debated.

1. **Rules as external files each agent holds** —
   rejected: this is the shape the vision names and
   refuses, because copies conflict silently and no
   copy can prove it is current.
2. **Rules inside the app, but an external copy may
   override when newer** — rejected: "newer" is
   unprovable across platforms and clocks, and two
   governing copies are the conflict the decision
   exists to end (ADR-0028).
3. **Rules frozen into the app binary, changed only
   by an app update** — rejected: the owner must be
   able to change a team rule the day it is wrong,
   not at the next release, and a frozen copy would
   push real rules back into external files.
4. **Team rules inside the app as the one governing
   copy: every agent reads the same current version,
   a change is made once and visible as a change,
   external files are exports or pointers that never
   govern and lose every conflict, and the
   undemonstrated state stated wherever the feature
   is described** — chosen.

## Decision

The team rules live inside Majlis itself as the one
governing copy — every agent works from that same
current version, a rule change is made once in that
copy and shown as a change rather than edited
silently into separate copies, and any copy outside
the app is an export, excerpt, or pointer that
never governs and loses every conflict with the
in-app copy — with the recorded limits, that this
governs where the rules live and not the content
of any rule, that written delegation limits in a
new agent's first message remain ADR-0014 and
ADR-0029 ground and point back to the in-app copy
rather than restating a second version, that the
rules sit on the shared side of ADR-0020 and no
private agent copy overrides them, that the vision
specifies no rules screen, versioning, change
history, closed-platform reading route, export
format, or approval split for rule changes, so
those remain design still owed and may not be
described as decided until recorded and reviewed,
and that the shipped tree today contains no
team-rules store or screen, so this behaviour is
governing design and not demonstrated behaviour,
never claimed in product text until implemented and
tested, stated wherever in-app team rules are
described (owner: Nero, 2026-12-23).

## Consequences

Easier:

- One change reaches the whole team: the owner or
  leader edits one copy and every agent reading the
  rules reads the new version, with no re-uploading
  files agent by agent.
- A conflict has a declared winner before it
  happens: the in-app copy governs, the external
  copy is stale, and nobody reconciles two rule
  sets by argument.
- A new agent's first message can point at the one
  copy instead of carrying a pasted snapshot that
  starts ageing immediately.

Harder:

- Agents on closed platforms must still reach the
  current version by a route their platform allows
  (ADR-0017), or be declared honestly as working
  from the last version they could read, with the
  version named.
- Versioning and change history must be designed:
  who changed which rule, when, and whether the
  change needed owner approval, visible without
  turning the rules screen into a crowded second
  task board (ADR-0028).
- Exports must stay obviously non-governing —
  dated snapshots, never a file an agent can edit
  and treat as the rules — and product text must
  keep the undemonstrated state attached until the
  rules store exists in the tree and is tested.

Watched (evidence that would reopen this record):

- First team-rules screen or store: one governing
  copy every agent reads, or per-agent copies again?
- First rule change: made once and visible as a
  change, or edited silently into separate copies?
- First external copy found differing: treated as
  stale and refreshed, or reconciled as a second
  opinion?
- First closed-platform agent: reading the current
  version by an allowed route, or declared honestly
  on a named older version?
- First product text claiming in-app team rules:
  backed by tested code in the tree, or corrected
  to governing design?

Whether the team rules reach every agent as one
current governing copy inside the app, with no
external file able to conflict with it, is NOT
TESTED until a team-rules store exists in the tree
and a real rule change is read by real agents from
it. Device behaviour is NOT TESTED.
