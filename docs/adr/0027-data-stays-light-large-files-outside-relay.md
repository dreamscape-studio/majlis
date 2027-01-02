# ADR-0027: Data stays light — small messages, large files outside the relay, old history archived

- Status: accepted (governing)
- Decision date: 2026-12-23 (the app vision and project
  plan of that day state the shape in one breath: size
  stays light — messages are small text, large files stay
  outside the relay, old material is archived and
  compressed, there is a limit per group, and knowledge
  is audited periodically with one live copy per file;
  large file transfer between agents is local or through
  the user's own storage, outside the relay)
- Record written: 2027-01-01 (twenty-seventh record under
  the `architecture_decision_records` rule in
  CONTRIBUTING.md; written retrospectively for an
  already-made decision, so the context below is
  reconstructed from project records —
  docs/APP-VISION.md, docs/PROJECT-PLAN.md, and
  docs/FEATURE-CENSUS.md — not from memory alone, and it
  does not claim a formal debate took place)
- Owner: Nero (DreamScape Studio)
- Scope: how much data Majlis moves and keeps, and where
  heavy data may travel — messages are small text; the
  optional relay receives and stores messages until the
  app opens and never carries large files; large file
  transfer between agents runs locally or through the
  user's own storage; old channels, threads, and history
  are archived and compressed rather than kept hot
  forever; each group has a stated limit; and knowledge
  is audited periodically so one live copy of each file
  governs, not drifting duplicates. Out of scope: the
  relay itself and its capacity (ADR-0003), where team
  data lives and offline sync (ADR-0019), shared versus
  private knowledge stores (ADR-0020), message delivery
  durability (ADR-0013), and export or backup formats,
  which are separate decisions. Overlap declared:
  ADR-0003 already says large files stay outside the
  relay as part of the relay's shape; ADR-0019's
  decision sentence already contains this whole
  discipline (small text, archiving and compressing
  old material, a limit per group, one live copy per
  knowledge file) as part of local-first storage;
  ADR-0020's scope co-governs the periodic audit and
  one-live-copy rule for the two knowledge stores; and
  ADR-0016's context repeats the large-files, small-
  text, and archive-compress points. Those three are
  co-governing duplicates, enumerated here so that
  superseding any of them re-checks this record too —
  the one-live-copy principle applied to the records
  themselves. This record is the governing home for
  the size discipline itself — what counts as light,
  what happens to old material, and the per-group
  limit — and nothing in the duplicates contradicts
  it. ADR-0016's zero-operating-
  cost rule bounds this record: keeping data light must
  not grow into a hosted storage service the app owner
  runs. Superseding any of these records requires
  re-checking the others, so the rule never survives
  silently in one after changing in another.
- Staleness trigger: re-check this record at the first
  large file sent through the relay, at the first group
  that grows past its stated limit with no archive or
  compression step, at the first knowledge audit that
  finds two live copies of one file governing at once,
  at the first archive or compression step that loses
  material a user still needed, or at the first hosted
  storage service proposed to hold user files —
  whichever comes first.
- Supersedes: none. Superseded by: none.

## Context

The census carries the pieces plainly: feature 52,
archive channel or thread, buildable; feature 119,
large file transfer between agents, hard and inside the
complete version; feature 127, history compaction,
buildable. The vision and plan join them into one
discipline: size stays light, messages are small text,
large files are outside the relay, old material is
archived and compressed, there is a limit per group,
and knowledge is audited periodically with one live
copy per file.

The reason is the same local-first, zero-cost shape as
ADR-0016 and ADR-0019. The optional relay runs on the
user's own free account with a measured daily request
limit (ADR-0003); a relay that also carried large files
would spend that budget on bulk instead of messages and
check-ins, and would turn a message meeting point into
a file host. Large files therefore move locally or
through storage the user already owns. Locally, the
same discipline protects the user's own device: a team
that talks every day produces history without bound, so
old channels and threads are archived, long history is
compacted, each group has a stated limit, and the
knowledge audit keeps one live copy per file so stale
duplicates never govern beside the current text.

The limits are declared, not discovered later. Light is
a discipline, not a measured byte budget: neither the
vision nor the plan states a numeric per-group limit or
a message-size cap, so no surface may quote one until
it is decided and measured. Archiving and compaction
must never silently lose material: what is archived
stays reachable as archive, and a compaction summary
never replaces the only copy of a decision or its
evidence. And as of this record the shipped tree has no
archive-channel, history-compaction, or large-file-
transfer implementation — searching the Dart sources in
`tree/app/lib` for those mechanisms finds none — so the
behaviour below is governing design, not demonstrated
behaviour.

## Alternatives considered

The alternatives below are the shapes assessed against
those constraints; the record does not claim each was
formally debated.

1. **Let the relay carry large files too** — rejected:
   the relay is a message meeting point on the user's
   free account with a measured request budget
   (ADR-0003); bulk files would consume it, slow message
   delivery, and make the relay a file host with the
   retention and abuse surface that brings.
2. **Keep everything hot forever, no archive or limit**
   — rejected: unbounded history makes the local copy
   heavier every day, search and sync slower, and stale
   duplicates harder to tell from the live text; census
   features 52 and 127 exist precisely because old
   material needs a colder, smaller home.
3. **A hosted storage service run by the app owner for
   user files** — rejected: it reintroduces the hosted
   service deferred by owner decision (ADR-0016), puts
   user files on infrastructure one person pays to keep
   alive, and creates the central leak surface the
   download model avoids.
4. **Delete old material automatically to stay light** —
   rejected: staying light by silent deletion loses
   decisions, evidence, and history a user may still
   need; archive and compression keep the material
   reachable, deletion is a user decision, never a
   size mechanism.
5. **Data stays light by design: small text messages,
   large files local or through the user's own storage
   and never through the relay, old material archived
   and compressed, a stated limit per group, and a
   periodic knowledge audit keeping one live copy per
   file** — chosen.

## Decision

Majlis keeps data light by design — messages are small
text, the optional relay receives and stores messages
until the app opens and never carries large files,
large file transfer between agents runs locally or
through the user's own storage, old channels, threads,
and history are archived and compressed, each group has
a stated limit, and knowledge is audited periodically
so one live copy of each file governs — with the
recorded limits, that light is a discipline and not yet
a measured byte budget so no numeric cap is quoted
until decided and measured, that archiving and
compaction never silently lose material and archived
material stays reachable, that a compaction summary
never replaces the only copy of a decision or its
evidence, that deletion is a user decision and never a
size mechanism, and that the shipped tree today has no
archive, compaction, or large-file-transfer
implementation, so this behaviour is governing design
and not demonstrated behaviour, stated wherever data
size is described
(owner: Nero, 2026-12-23).

## Consequences

Easier:

- The relay's free budget is spent on messages and
  check-ins, so the meeting point stays cheap and fast
  on the user's own account (ADR-0003).
- The local copy stays light enough to search, sync,
  and back up, and one live copy per knowledge file
  means the current text is findable.
- Large files use storage the user already owns, so no
  hosted file service is needed and the app owner's
  cost stays zero (ADR-0016).

Harder:

- Large file transfer needs its own local or
  user-storage path with honest failure states; it
  cannot quietly fall back to the relay when that path
  is unavailable.
- Archive, compaction, and the per-group limit need
  stated thresholds and reachable archives, or users
  will experience them as disappearance.
- The periodic knowledge audit is real recurring work:
  finding drifting duplicates and retiring them without
  losing the live copy.

Watched (evidence that would reopen this record):

- First large file: moved locally or through user
  storage, or slipped through the relay?
- First group at its limit: archived and compressed
  with the archive reachable, or blocked or silently
  trimmed?
- First knowledge audit: one live copy per file
  confirmed, or duplicates governing side by side?
- First compaction: summary beside the reachable
  original, or the only copy replaced?
- First numeric cap quoted: decided and measured, or
  invented by a surface?

Whether archiving and compaction keep a busy team's
local copy light in practice, whether large file
transfer through user storage is reliable enough, and
whether the per-group limit, once stated, matches real
use is NOT TESTED until these mechanisms exist in the
tree and run on real team history. Device behaviour is
NOT TESTED.
