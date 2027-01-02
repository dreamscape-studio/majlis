# ADR-0074: Small single-server stack in the complete version (elaborates ADR-0072 and ADR-0073 fragments) — the self-hosted copy runs as one small server with one database file the user owns, labelled with its limits, never a hosted service and never a scale promise, governing design not yet demonstrated

- Status: accepted (governing)
- Decision date: 2026-12-23 (the app vision of that
  day puts all 239 buildable features of the 279-feature
  census inside the one complete version, 256 of 279;
  the small single-server stack is one of the buildable
  239. Its census neighbours are feature 269
  one-command Docker deployment, buildable and already
  governed by ADR-0073, and feature 271 SDKs,
  buildable and separate, not decided here)
- Record written: 2027-01-01 (seventy-fourth record
  under the `architecture_decision_records` rule in
  CONTRIBUTING.md; written retrospectively for an
  already-made decision, reconstructed from
  docs/APP-VISION.md and docs/FEATURE-CENSUS.md
  feature 270 small single-server stack — buildable
  for personal use, missing at the reference
  application, reference only and not adopted — not from
  memory alone, and it does not claim a formal debate
  took place. Before writing, every prior record body,
  ADR-0001 to ADR-0073, was searched in English and
  Arabic for this decision: "single-server" appears
  only in ADR-0072 and ADR-0073 naming feature 270
  separate (now backlinked as elaborated by this
  record), and "single server" appears nowhere;
  the Arabic equivalents appear nowhere in ADR-0001 to
  ADR-0073. The governing fragments already stand in
  ADR-0072 (free self-hosting on the user's own machine
  or account, no Majlis hosting charge, copy price
  separate and open) and ADR-0073 (one published pinned
  command, named volume the user owns, container route
  one route never the only door) — so this is an
  explicit elaboration of those fragments, ADR-0072 and
  ADR-0073 remain the originating governing records,
  linked both ways, and no second governing copy is
  created)
- Owner: Nero (DreamScape Studio)
- Scope: the shape of the self-hosted server side in
  the complete version — one small server process and
  one database file holding the user's own copy's
  server state (relay envelopes, meeting point), run
  on a machine or account the user controls. Out of
  scope: SDKs (feature 271, separate); any
  studio-operated hosted Majlis, which ADR-0016
  refuses and ADR-0072 restates; clustered or
  multi-server deployment, which this record neither
  promises nor designs; and the copy price itself, a
  separate open owner decision. Overlap declared,
  eight co-governing fragments enumerated for re-check
  on supersession: ADR-0072 free self-hosting — the
  stack runs the user's own copy, no hosting charge,
  their hardware costs declared theirs; ADR-0073
  one-command deployment — the stack is what the one
  command starts, its data in the named volume;
  ADR-0016 zero operating cost — the studio runs no
  server for the user and bills no hosting; ADR-0003
  optional relay — the server stays blind, holding
  sealed envelopes it cannot read; ADR-0019
  local-first — the one database file lives where the
  user puts it, nowhere else; ADR-0061 encrypted keys
  — secrets stay behind the key-store boundary, never
  plain rows in the database file; ADR-0005 Simple and
  Pro — stack state and its limits plain in Simple
  exactly as in Pro; ADR-0028 one home — one stack
  statement, no per-surface server claims drifting
  apart.
- Staleness trigger: re-check this record at the first
  published single-server stack, the first user who
  runs their copy on it, the first proposal to split
  the one database file or add a second server, or the
  first product-text claim about the stack — whichever
  comes first.
- Supersedes: none. Superseded by: none.

## Context

The census marks feature 270, small single-server
stack, buildable for personal use and missing at the
reference application; the reference examples are
reference only, not adopted, and no competitor design
is taken from them (ADR-0018). ADR-0072 gives the user
the right to self-host and ADR-0073 the one command
that starts it; what that command starts still needs a
shape, and the honest shape for a personal copy is
small: one server, one database file, copyable and
back-up-able as a single thing. The dishonest version
is equally familiar — a stack that quietly needs a
second service, a managed database, or a cloud account
before it runs, sold as "small" while the user's copy
depends on infrastructure they do not control.

The tree today does not demonstrate this, and the limit
is stated plainly. Measured 2027-01-01: 66 Dart files
in tree/app/lib, and a blind relay under tree/relay
storing opaque sealed envelopes with a file store —
no single-server stack packaging, no one-database-file
server surface, and no deployment statement among the
Dart files. This is governing design, not demonstrated
behaviour, and product text must not claim a small
single-server stack until a real user is shown running
their own copy on one server and backing up its one
database file.

Limits declared, not discovered later. One server
process and one database file are the whole server
side; anything more is a new owner decision, not
silent growth. The database file is the user's: named,
movable, and back-up-able as one file, and deleting
the server never silently deletes it (ADR-0073). The
server stays blind — sealed envelopes and meeting
metadata only, never readable rooms (ADR-0003,
ADR-0006). No secret sits as a plain row in the file
(ADR-0061). Small is a limit, not a scale promise:
how many friends, rooms, or envelopes one small server
carries is measured and declared, never implied
unbounded. Backups, uptime, and patching stay the
user's, labelled before trust exactly as ADR-0072
states. A user with only a phone cannot run this
stack, and the guide says so plainly.

Design still owed, none invented here: the exact
process and database technology, the file layout and
migration route between versions, measured capacity
limits, how the stack declares its limits to friends
who meet there, and the phone-only alternative route.

## Alternatives considered

The alternatives below are shapes assessed against
those constraints; the record does not claim each was
formally debated.

1. **Multi-service stack with a managed database** —
   rejected: the user's copy depends on infrastructure
   they do not control, and "small" becomes a label.
2. **Studio-hosted server for every copy** — rejected:
   custody and operating cost, the hosted model refused
   by ADR-0016.
3. **No server shape at all, relay only** — rejected:
   ADR-0073's command would start an undefined thing,
   and the meeting point needs a stated home.
4. **One small server, one database file the user
   owns, blind by design, limits declared** — chosen.

## Decision

Majlis's self-hosted server side is one small server
with one database file in the complete version — with
the recorded limits, that one process and one file are
the whole server side and anything more is a new owner
decision, that the file is named, movable, and
back-up-able as one thing and never silently deleted
with the server, that the server stays blind to sealed
content, that no secret sits plain in the file, that
capacity is measured and declared never implied
unbounded, that backups, uptime, and patching are the
user's and labelled before trust, that Simple shows
stack state and limits exactly as Pro, that this is
governing design not yet demonstrated (66 Dart files,
blind relay only, no stack surface), and that no
single-server claim may appear in product text until a
real user is shown running their own copy on one
server (owner: Nero, 2026-12-23).

## Consequences

Easier:

- Backup, moving, and support become one file and one
  process instead of a service inventory.
- The one command of ADR-0073 starts a defined thing,
  so ADR-0072's right has a concrete shape.

Harder:

- One file is a capacity ceiling; growth past it needs
  a measured limit and a new decision, not drift.
- Migrations of the one file between versions must
  never lose the user's copy, and that route is owed.

Watched (evidence that would reopen this record):

- First published stack: one process and one file, or
  a second service quietly required?
- First user backup: the one file restored whole, or
  rescued by hand?
- First capacity claim: measured numbers declared, or
  "small" implying unbounded?

Single-server start, one-file backup and restore,
blindness in the running stack, and measured capacity
are NOT TESTED until shown working. Device behaviour
is NOT TESTED.
