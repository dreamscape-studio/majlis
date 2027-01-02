# ADR-0060: Workspace data isolation in the complete version — separate workspaces, visibly labelled, audited crossing, never a secrecy promise, governing design not yet demonstrated

- Status: accepted (governing)
- Decision date: 2026-12-23 (the app vision of that
  day puts all 239 buildable features of the 279-feature
  census inside the one complete version, 256 of 279;
  workspace data isolation is one of the buildable 239.
  Its census neighbour, feature 243 compliance exports
  and legal hold, is hard and deferred with the other
  21, outside the 256, and is not decided here)
- Record written: 2027-01-01 (sixtieth record under
  the `architecture_decision_records` rule in
  CONTRIBUTING.md; written retrospectively for an
  already-made decision, reconstructed from
  docs/APP-VISION.md and docs/FEATURE-CENSUS.md feature
  244 workspace data isolation — buildable for personal
  use, partial at the reference application, reference
  only and not adopted — not from memory alone, and it
  does not claim a formal debate took place. Before
  writing, every prior record body, ADR-0001 to
  ADR-0059, was searched in English and Arabic for
  this decision: no prior record governs workspace
  data isolation in brief — "workspace" appears only
  as per-workspace subscription billing deferred
  (ADR-0016) and as an out-of-scope line naming census
  feature 244 separate (ADR-0059), and Arabic
  equivalents have zero hits — so this is not an
  elaboration and creates no second governing copy)
- Owner: Nero (DreamScape Studio)
- Scope: how Majlis keeps one workspace's material —
  messages, shared and private knowledge, task and
  audit records, files, and agent access — separate
  from another workspace's, so an agent or member
  working in one workspace does not read, search, or
  act on another workspace's material by default, and
  any crossing is a named, audited act. Out of scope:
  compliance exports and legal hold (census feature
  243, hard and deferred), encrypted keys at rest
  (census feature 245, separate), per-agent context
  isolation inside one workspace (census feature 130,
  separate), copies already landed with a member,
  friend, agent, connector, or another network, and
  any claim that isolation inside Majlis hides material
  from the owner of the device it lives on. Overlap
  declared, eleven co-governing fragments enumerated for
  re-check on supersession: ADR-0020 shared and
  private knowledge — isolation is per workspace on top
  of the shared/private split, and neither split
  silently overrides the other; ADR-0019 local-first —
  workspaces live with the user, so isolation is
  enforced on the user's device, never by a hosted
  service; ADR-0024 per-tool permissions, budget, and
  audit — crossing a workspace boundary is a permitted,
  audited tool action, never a silent default;
  ADR-0058 share only what is needed — a crossing
  carries the minimum for its named purpose, labelled;
  ADR-0059 retention and deletion policies — a policy
  names the workspace it covers, and deleting one
  workspace never silently deletes another;
  ADR-0025 friends sovereign accounts — a friend's
  workspace is theirs, and isolation never becomes a
  route into it; ADR-0037 shared sheets, databases,
  and whiteboards — a shared surface belongs to one
  workspace, and its one live copy does not leak into
  another; ADR-0038 connector catalog — material
  fetched through a connector belongs to one named
  workspace, the connector is a route to it and not a
  second home, and handing it to another workspace is
  a crossing like any other; ADR-0039 bridges to
  other chat networks — a bridged room belongs to one
  workspace, carrying its material across a bridge is
  a named crossing, and isolation reaches no copy
  already landed on the other network; ADR-0028 one
  home — one isolation rule governed from one surface,
  not per-screen filtering
  one screen can forget; ADR-0005 Simple and Pro —
  which workspace material belongs to is visible in
  Simple exactly as in Pro, and Simple never hides a
  boundary.
- Staleness trigger: re-check this record at the first
  workspace creation, at the first agent or member
  granted access across workspaces, at the first search
  or shared surface spanning workspaces, at the first
  product-text claim about workspace isolation, or at
  any proposal to merge workspaces silently by default
  — whichever comes first.
- Supersedes: none. Superseded by: none.

## Context

The vision's complete version includes every buildable
census feature, and the census marks feature 244,
workspace data isolation, buildable for personal use
and partial at the reference application. The census
names products beside the feature; under ADR-0018 they
are reference only, not adopted, and no competitor
design is taken from them. The neighbouring records
answer different questions: shared and private
knowledge (ADR-0020) governs who inside a team sees
what, share only what is needed (ADR-0058) governs how
much crosses in one share, and retention (ADR-0059)
governs how long material is kept. None answers "when
the owner keeps separate workspaces, what stops one
workspace's agents, search, and shared surfaces from
reading another's material, and how is a deliberate
crossing named" — that isolation rule is this
record's.

The tree today does not demonstrate this. Measured
2027-01-01: 66 Dart files in tree/app/lib carry no
workspace-isolation code — no workspace boundary,
per-workspace store, or cross-workspace access rule
exists behind any name; the only "workspace" hit is a
generated localisation comment about an Xcode file,
and "isolate" hits are bidi text isolation and a Dart
isolate note. This is governing design, not
demonstrated behaviour, and product text must not
claim workspace data isolation until a boundary is
shown refusing or labelling a crossing in evidence.

Limits declared, not discovered later. Isolation is
the default, not a setting the owner must discover:
material belongs to one workspace, is labelled with
it in Simple exactly as in Pro (ADR-0005), and an
agent or member in one workspace does not read,
search, or act on another's material unless the owner
grants a named crossing. A crossing is a permitted,
audited act carrying the minimum for its named
purpose (ADR-0024, ADR-0058), never a silent merge.
Isolation is never a secrecy promise: it governs what
Majlis itself shows and hands to agents and members,
not copies already outside Majlis, and not the owner
of the device the material lives on (ADR-0019).

Design still owed, none invented here: what a
workspace contains, how many an owner may keep, how
agents and members are assigned to workspaces, how
search and shared surfaces are scoped, how a crossing
is requested, granted, and revoked, how retention and
deletion apply per workspace, what happens when a
workspace is archived or removed, and how the boundary
reads in every language.

## Alternatives considered

The alternatives below are shapes assessed against
those constraints; the record does not claim each was
formally debated.

1. **One pool, labels only** — rejected: a label every
   screen must remember to honour is the ADR-0028
   failure shape; one forgotten filter voids it.
2. **Isolation as an opt-in setting** — rejected: the
   owner who never finds the setting gets silent
   mixing, the opposite of the feature.
3. **Isolation sold as secrecy** — rejected: copies
   outside Majlis and the device owner are not reached;
   the boundary governs Majlis, nothing more.
4. **Separate installs per workspace** — rejected: the
   complete version is one download with one team
   surface; isolation is a boundary inside it.
5. **Separate workspaces by default: labelled, audited
   crossing, never a secrecy promise** — chosen.

## Decision

Majlis carries workspace data isolation in the
complete version as separate workspaces inside the
download, isolated by default and labelled in Simple
exactly as in Pro — with the recorded limits, that
material belongs to one workspace and an agent or
member in one workspace does not read, search, or act
on another workspace's material by default, that any
crossing is a named, permitted, audited act carrying
the minimum for its named purpose and never a silent
merge, that shared and private stores and retention
policies name their workspace and neither split
silently overrides another, that isolation is never a
secrecy promise and reaches no copy outside Majlis
and never hides material from the device owner, that
this is governing design not yet demonstrated in the
tree (66 Dart files, no workspace-isolation code), and
that no workspace isolation claim may appear in
product text until a boundary is shown refusing or
labelling a crossing in evidence (owner: Nero,
2026-12-23).

## Consequences

Easier:

- The owner can keep separate contexts — work, family,
  a friend's project — without agents mixing them.
- A labelled boundary makes every crossing checkable
  instead of silent.
- One governed rule keeps search, shared surfaces,
  and retention consistent per workspace.

Harder:

- Every store and surface — messages, knowledge,
  tasks, audit, sheets — must name its workspace, or
  one surface voids the boundary.
- Cross-workspace work the owner genuinely wants must
  stay possible without becoming a silent merge.
- The label must never read as a secrecy promise the
  feature does not make.

Watched (evidence that would reopen this record):

- First workspace creation: isolated by default, or
  pooled until a setting is found?
- First agent search: scoped to its workspace, or
  reading across boundaries?
- First crossing grant: named, minimum, audited, or
  silent and whole?
- First shared surface: one workspace's live copy, or
  visible in another?
- First workspace deletion: that workspace only, or
  another quietly deleted with it?
- First isolation claim in product text: boundary
  evidence behind it, or ahead of it?

Workspace boundary, cross-workspace refusal and
labelling, crossing audit, and per-workspace search
scoping are NOT TESTED until a boundary is shown
refusing or labelling a crossing. Device behaviour is
NOT TESTED.
