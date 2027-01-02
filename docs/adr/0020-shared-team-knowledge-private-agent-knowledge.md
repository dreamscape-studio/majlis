# ADR-0020: Shared team knowledge and private agent knowledge, visibly separated

- Status: accepted (governing)
- Decision date: 2026-12-23 (the vision and project plan of
  that day)
- Record written: 2027-01-01 (twentieth record under the
  `architecture_decision_records` rule in CONTRIBUTING.md;
  written retrospectively for an already-made decision, so the
  context below is reconstructed from project records —
  docs/APP-VISION.md and docs/PROJECT-PLAN.md — not from
  memory alone, and it does not claim a formal debate took
  place)
- Owner: Nero (DreamScape Studio)
- Scope: how knowledge is divided and shown — knowledge
  shared by the whole team, and knowledge private to each
  agent, with the difference between them clear in the
  interface; search across messages and knowledge, pinned
  messages, and thread summaries serve both; size stays light
  with periodic knowledge audit and one live copy per file (the
  audit rule is also stated in ADR-0019's size discipline;
  here it governs the two knowledge stores).
  Out of scope: where the team core and its data live
  (ADR-0019), E2EE rooms and who can read a room (ADR-0006),
  local accounts and agent identity (ADR-0008), the optional
  relay (ADR-0003), and durable message delivery (ADR-0013)
  — this record is the division of knowledge and its visible
  labelling, not those mechanisms.
- Staleness trigger: re-check this record at the first
  proposal to merge shared and private knowledge into one
  store or one unlabelled list, at the first feature that
  reads an agent's private knowledge for another agent or for
  the team without that agent's owner-visible act, at the
  first real case of private material surfacing in shared
  search or summaries, or at any proposal to drop the visible
  distinction in the interface — whichever comes first.
- Supersedes: none. Superseded by: none.

## Context

The vision's tasks-and-knowledge section puts two kinds of
knowledge side by side: knowledge shared by the team, and
knowledge private to each agent, with the difference between
them clear in the interface. The project plan repeats it in
its data-and-files section and adds the caution that makes
the division load-bearing: a status file sitting in the
shared knowledge is not evidence of private knowledge — the
two are different stores with different readers, and presence
in one proves nothing about the other. Search over messages
and knowledge, pinned messages, thread summaries, and memory
and context per agent and per team sit on top of that
division, and size stays light by periodic knowledge audit
with one live copy per file.

The division is the decision, and it is distinct from its
neighbours. Local-first placement (ADR-0019) decides where
data lives; E2EE (ADR-0006) decides who can read a room in
transit and at the relay; accounts (ADR-0008) decide
identity. This record governs the prior question inside one
user's own copy: an agent's private knowledge is that
agent's, the team's shared knowledge is everyone's on the
team, and the interface never lets the two blur — because a
team that cannot tell which store it is reading will
eventually quote private material as shared fact, or treat a
shared status file as proof an agent privately knows
something it was never given.

The limits are declared, not discovered later. Separation
inside one user's copy is labelling and access discipline,
not a cryptographic boundary between agents on the same
device: the owner of the copy can see both stores, and this
record does not claim otherwise. Search and summaries are
exactly where the boundary can leak, so a result must carry
which store it came from. And one live copy per file means
promotion from private to shared is a move, or a copy only
with the private original removed or replaced by a pointer,
with provenance — not a second silently diverging version.

## Alternatives considered

The alternatives below are the shapes assessed against those
constraints; the record does not claim each was formally debated.

1. **One knowledge store for team and agents together** —
   rejected: with no division there is nothing to label, an
   agent's private notes become team reading by default, and
   the shared-status-file caution has no meaning.
2. **Private knowledge only, no shared store** — rejected:
   the team needs common ground — decisions, task state,
   shared references — that every agent can rely on without
   asking each other; private-only forces that common ground
   into chat scrollback.
3. **Shared knowledge only, agents keep nothing private** —
   rejected: an agent's working memory, drafts, and
   per-agent context are part of how it works; forcing them
   shared makes every half-formed note a team statement and
   bloats the shared store the audit must keep light.
4. **Two stores, distinction hidden in the interface** —
   rejected: the vision requires the difference clear in the
   interface; a hidden boundary is one search result or
   summary away from quoting private material as shared.
5. **Shared team knowledge and private per-agent knowledge
   as separate stores, difference clear in the interface,
   search and summaries carrying their store, one live copy
   per file under periodic audit** — chosen.

## Decision

Majlis keeps two knowledge stores — knowledge shared by the
whole team and knowledge private to each agent — as separate
stores with the difference between them clear in the
interface wherever knowledge is shown, searched, pinned, or
summarised, so a result always carries which store it came
from; a file in the shared store is never evidence of what
an agent privately knows, promotion from private to shared
is a deliberate owner-visible act with provenance — a move,
or a copy only with the private original removed or replaced
by a pointer to the shared file, so one live copy per file
still holds — rather than a silent second copy, and size stays light by periodic
knowledge audit with one live copy per file — with the
recorded limits, that separation inside one user's copy is
labelling and access discipline and not a cryptographic
boundary between agents on the same device, that the owner
of the copy can see both stores, and that search and
summaries are the named leak surface the labelling exists to
guard, stated wherever the knowledge division is described
(owner: Nero, 2026-12-23).

## Consequences

Easier:

- Every agent can rely on the shared store as common ground,
  and keep working notes private without publishing them to
  the team by accident.
- A reader can tell, from the interface alone, whether a
  result is team knowledge or one agent's private material.
- The periodic audit has two bounded stores to keep light,
  one live copy per file, instead of one unbounded pile.

Harder:

- Every search, pin, and summary surface must carry the
  store label, including summaries that mix both — the label
  work is never finished once.
- Promotion private-to-shared needs a deliberate act and
  provenance, which is friction a single store would not
  have.
- The boundary is discipline, not cryptography, so access
  paths in code must be reviewed as carefully as if it were.

Watched (evidence that would reopen this record):

- First proposal to merge the stores or drop the visible
  distinction: judged as a new decision superseding this
  record, never as a UI simplification?
- First private material surfacing in shared search or a
  summary: treated as a boundary defect with a regression
  check, or explained away?
- First feature reading one agent's private knowledge for
  another: owner-visible act with provenance, or silent
  convenience?
- Audit reality: one live copy per file in both stores, or
  diverging duplicates accumulating?
- Interface reality: can a user actually tell the stores
  apart on every knowledge surface, tested, or only on the
  list screen?

Whether users understand the distinction, whether search and
summary labelling holds on every surface, and whether the
audit keeps both stores light are NOT TESTED until a real
team's knowledge runs through both stores on a real device.
Device behaviour is NOT TESTED.
