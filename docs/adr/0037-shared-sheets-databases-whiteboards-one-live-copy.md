# ADR-0037: Shared sheets, databases, and whiteboards inside the complete version — one live copy each, never a second knowledge home, governing design not yet demonstrated

- Status: accepted (governing)
- Decision date: 2026-12-23 (the app vision of that
  day lists shared sheets and databases and shared
  whiteboards among the 17 hard features inside the
  one complete version)
- Record written: 2027-01-01 (thirty-seventh record
  under the `architecture_decision_records` rule in
  CONTRIBUTING.md; written retrospectively for an
  already-made decision, so the context below is
  reconstructed from project records —
  docs/APP-VISION.md, docs/PROJECT-PLAN.md, and
  docs/FEATURE-CENSUS.md — not from memory alone,
  and it does not claim a formal debate took place.
  Before writing, every prior record body,
  ADR-0001 to ADR-0036, was searched for this
  decision: no prior record mentions a shared
  sheet, a spreadsheet, or a whiteboard, in English
  or Arabic, so no earlier record governs it in
  brief and this record is not an elaboration; the
  co-governing fragments below were found by that
  same body-level search and are enumerated so
  superseding any of them re-checks this record)
- Owner: Nero (DreamScape Studio)
- Scope: whether the team gets shared structured
  surfaces inside Majlis — sheets and databases
  with rows and fields, and whiteboards for free
  drawing — that owner and agents read and edit
  together, and what bounds them. Out of scope:
  shared and private knowledge stores themselves
  (ADR-0020); the visual workflow canvas of graph
  nodes and edges (ADR-0035), which shares the word
  canvas with census feature 112 and is a different
  surface, a view over numbered tasks, never a
  drawing board; large-file transfer and relay
  limits (ADR-0027); and importing or syncing an
  external spreadsheet or database product, which
  no source here decides. Overlap declared:
  ADR-0020 already separates shared team knowledge
  from private agent knowledge, so a shared sheet
  or board is shared-store material and private
  material never lands on it by being drawn or
  tabulated; ADR-0019 already keeps team data with
  the user under a local-first core, so these
  surfaces live with the user and work offline,
  never on a hosted service the owner operates;
  ADR-0027 already keeps data light with one live
  copy per knowledge file and large files outside
  the relay, so each sheet, database, and board
  has one live copy, exports are copies that never
  govern, and bulk content does not ride the relay;
  ADR-0005 already puts depth behind Pro
  disclosure, so structured surfaces are Pro depth
  and Simple never needs them to run a team;
  ADR-0028 already forbids duplicate functions, so
  sheets, databases, and boards are one home for
  shared structured material, not a second task
  board, knowledge store, or chat; ADR-0035
  already governs the workflow canvas, so a
  whiteboard must not grow nodes, edges, or
  execution and become a second workflow home; and
  ADR-0024 already sets per-tool Allow/Ask/Block
  with budget and audit, so an agent editing a
  shared surface is a tool action under those
  permissions and that audit, never an unrecorded
  side channel. Those seven are co-governing
  fragments, enumerated here so that superseding
  any of them re-checks this record too, and
  superseding this record re-checks all seven.
- Staleness trigger: re-check this record at the
  first shared sheet, database, or whiteboard in
  the app, at the first agent edit to one, at the
  first conflicting edit by two editors, at the
  first export treated as governing, at the first
  private material found on a shared surface, or
  at the first claim in product text that Majlis
  has shared sheets or whiteboards — whichever
  comes first.
- Supersedes: none. Superseded by: none.

## Context

The vision counts the complete version at 256 of
279 census features: all 239 buildable features,
17 of the 38 hard features that need no hosted
server and no operating cost on the owner, 21 hard
features deferred with declared reasons, and 2
declared impossible and compensated. Among those
17 hard features inside the version, the vision
names shared sheets and databases and shared
whiteboards. The census lists them as feature 111,
shared sheets and databases, and feature 112,
shared whiteboards and canvases, both hard to
build for personal use and missing at the
reference application; the reference applications
named there are reference only, not adopted: no
competitor's table, database, or board model is
taken from them (ADR-0018).

The recorded shape is one shared structured
surface the whole team can see: rows and fields
for material that is really a table, a board for
material that is really a drawing, instead of
both being flattened into chat messages and
knowledge files. But the bounds are the decision,
not the surfaces. Each sheet, database, and board
has one live copy and exports never govern
(ADR-0027); shared surfaces hold shared material
only, with private agent knowledge kept in its
own store (ADR-0020); they live with the user
under the local-first core (ADR-0019); and an
agent's edit is a permitted, audited tool action
(ADR-0024), visible as a change, never a silent
rewrite of what the owner last saw.

The limits are declared, not discovered later. The
vision names these surfaces in one line among the
17 and specifies no row or field model, no
formula or query rule, no concurrent-edit or
conflict rule, no version history, no permission
split between viewing and editing, no board
object model, and no import or export format; the
articulation below is a 2027 formalisation
constrained by the fragments above, and none of
it may be described as demonstrated until a design
is recorded, implemented, and reviewed. And as of
this record the shipped tree implements none of
it: searching `tree/app/lib` Dart sources (66
files) finds no whiteboard, spreadsheet, or
shared-sheet code, so the rule below is governing
design, not demonstrated behaviour, and product
text must not claim shared sheets, databases, or
whiteboards until they exist and are tested.

## Alternatives considered

The alternatives below are the shapes assessed
against those constraints; the record does not
claim each was formally debated.

1. **No structured surfaces: tables and drawings
   stay in chat and knowledge files only** —
   rejected: the vision puts shared sheets,
   databases, and whiteboards inside the complete
   version, and a table flattened into chat is the
   invisible-drift shape the shared store already
   exists to end (ADR-0020).
2. **Embed or sync an external spreadsheet,
   database, or board product as the shared
   surface** — rejected: it moves team data onto a
   hosted service the owner does not control,
   against the local-first core (ADR-0019) and the
   zero owner operating cost model, and no source
   here decides such an integration.
3. **Copy a competitor's tables or board,
   including its model** — rejected: closed
   products are ideas only and reuse is only under
   licence with source recorded before adoption
   (ADR-0018); the census references are not
   adopted and their models are not Majlis
   evidence.
4. **Shared sheets, databases, and whiteboards as
   Pro depth inside Majlis: one live copy each,
   shared material only, local-first, agent edits
   permitted and audited, distinct from the
   workflow canvas, and the undemonstrated state
   stated wherever the features are described** — chosen.

## Decision

Majlis includes shared sheets and databases and
shared whiteboards in the complete version —
structured surfaces owner and agents read and
edit together, offered as Pro depth under ADR-0005
so Simple never needs them to run a team — with
the recorded limits, that each sheet, database,
and board has one live copy and exports are copies
that never govern (ADR-0027), that shared surfaces
hold shared team material only and private agent
knowledge stays in its separate store (ADR-0020),
that the surfaces live with the user under the
local-first core and never on a hosted service the
owner operates (ADR-0019), that an agent editing a
shared surface is a tool action under the per-tool
permissions, budget, and audit of ADR-0024 and
visible as a change, never a silent rewrite, that
these surfaces are one home for shared structured
material and not a second task board, knowledge
store, or chat (ADR-0028), that a whiteboard is
not the workflow canvas of ADR-0035 and must not
grow nodes, edges, or execution, that no external
spreadsheet, database, or board product is embedded
or synced by this record, that the vision
specifies no row or field model, formula or query
rule, concurrent-edit or conflict rule, version
history, view-versus-edit permission split, board
object model, or import and export format, so
those remain design still owed and may not be
described as decided until recorded and reviewed,
and that the shipped tree today contains no shared
sheet, database, or whiteboard, so this behaviour
is governing design and not demonstrated
behaviour, never claimed in product text until
implemented and tested, stated wherever shared
sheets, databases, or whiteboards are described
(owner: Nero, 2026-12-23).

## Consequences

Easier:

- Material that is really a table or a drawing
  gets a surface shaped like it, shared by owner
  and agents, instead of being flattened into chat
  and re-copied between knowledge files.
- One live copy per surface ends the conflicting-
  copies drift, with exports never governing
  over the live surface (ADR-0027).
- Pro users get structured depth while Simple
  stays a team they can run without sheets or
  boards (ADR-0005).

Harder:

- Concurrent edits are the normal case once agents
  edit too: without a recorded conflict rule, two
  editors can silently overwrite each other, which
  the audit of ADR-0024 records but does not by
  itself prevent.
- A shared surface is an attractive place to paste
  private material: the shared/private boundary of
  ADR-0020 must hold in the interface, not only in
  this record, or private knowledge leaks by
  convenience.
- Sheets invite formulas, queries, and imports
  without limit: each is design still owed, and
  product text must keep the undemonstrated state
  attached until a surface exists and is tested.

Watched (evidence that would reopen this record):

- First shared sheet or board: one live copy, or
  exports and copies quietly governing?
- First agent edit: permitted, audited, and
  visible as a change, or a silent rewrite?
- First conflicting edit: settled by a recorded
  rule, or last writer wins without a trace?
- First private material on a shared surface:
  refused or flagged by the interface, or pasted
  in unnoticed?
- First product text claiming shared sheets or
  whiteboards: backed by tested code in the tree,
  or corrected to governing design?

Whether shared sheets, databases, and whiteboards
can hold team material with one live copy, honest
conflicts, and the shared/private boundary intact
is NOT TESTED until a surface exists in the tree
and owner and agents edit it together. Device
behaviour is NOT TESTED.
