# ADR-0073: One-command Docker deployment in the complete version (elaborates ADR-0072 fragment) — the self-hosted copy starts from one published command with its data in a named volume the user owns, labelled with what the command does not do, never a hosted service and never the only route, governing design not yet demonstrated

- Status: accepted (governing)
- Decision date: 2026-12-23 (the app vision of that
  day puts all 239 buildable features of the 279-feature
  census inside the one complete version, 256 of 279;
  one-command Docker deployment is one of the buildable
  239. Its census neighbours are feature 268 free
  self-hosting, buildable and already governed by
  ADR-0072, and feature 270 small single-server stack,
  buildable and separate, not decided here)
- Record written: 2027-01-01 (seventy-third record
  under the `architecture_decision_records` rule in
  CONTRIBUTING.md; written retrospectively for an
  already-made decision, reconstructed from
  docs/APP-VISION.md and docs/FEATURE-CENSUS.md
  feature 269 one-command Docker deployment — buildable
  for personal use, missing at the reference
  application, reference only and not adopted — not from
  memory alone, and it does not claim a formal debate
  took place. Before writing, every prior record body,
  ADR-0001 to ADR-0072, was searched in English and
  Arabic for this decision: "Docker" appears only in
  ADR-0072 naming feature 269 separate and not decided
  there, twice; the Arabic equivalents appear nowhere
  in ADR-0001 to ADR-0072. The governing fragment
  already stands in ADR-0072 (free self-hosting on the
  user's own machine or account, no Majlis hosting
  charge, copy price separate and open) — so this is an
  explicit elaboration of that fragment, ADR-0072
  remains the originating governing record, linked both
  ways, and no second governing copy is created)
- Owner: Nero (DreamScape Studio)
- Scope: the published one-command container route by
  which a user starts their own self-hosted Majlis copy
  — app, relay, or meeting point — on a machine they
  control, in the complete version. Out of scope: the
  small single-server stack shape (feature 270,
  separate, elaborated by ADR-0074); any studio-operated hosted Majlis, which
  ADR-0016 refuses and ADR-0072 restates; the copy
  price itself, a separate open owner decision; and
  non-container install routes, which this record
  neither replaces nor forbids — the container route is
  one route, never the only door. Overlap declared,
  seven co-governing fragments enumerated for re-check
  on supersession: ADR-0072 free self-hosting — the
  command starts the user's own copy, no hosting
  charge, their hardware costs declared theirs;
  ADR-0016 zero operating cost — the studio runs no
  server for the user and bills no hosting; ADR-0019
  local-first — the container's data lives where the
  user puts the volume, nowhere else; ADR-0061
  encrypted keys — secrets enter the container through
  the key-store boundary, never baked into an image or
  printed in a log; ADR-0001 licence — the image runs
  under the AGPL/commercial terms, this record grants
  no licence beyond them; ADR-0005 Simple and Pro —
  container state and its limits plain in Simple
  exactly as in Pro; ADR-0028 one home — one published
  command and one deployment statement, no per-surface
  install claims drifting apart.
- Staleness trigger: re-check this record at the first
  published container image, the first user who starts
  a copy from the one command, the first proposal to
  make the container route the only route, or the first
  product-text claim about one-command deployment —
  whichever comes first.
- Supersedes: none. Superseded by: none.

## Context

The census marks feature 269, one-command Docker
deployment, buildable for personal use and missing at
the reference application; the reference examples are
reference only, not adopted, and no competitor design
is taken from them (ADR-0018). ADR-0072 already gives
the user the right to self-host; a right whose setup
takes an afternoon of undocumented steps is a label,
not a feature — but one command is also where promises
go dishonest: a command that pulls an unpinned image,
hides where the data went, bakes a secret into a layer,
or quietly becomes the only supported route and locks
out the phone-only user ADR-0072 already worries about.

The tree today does not demonstrate this, and the limit
is stated plainly. Measured 2027-01-01: 66 Dart files
in tree/app/lib, no Dockerfile or compose file in the
tree, and no deployment surface among the Dart files.
This is governing design, not demonstrated behaviour,
and product text must not claim one-command deployment
until a real user is shown starting their own copy from
the published command and finding their data where the
command said it would be.

Limits declared, not discovered later. The one command
is published with a pinned image version, never a
floating tag that changes under the user. The data
volume is named in the command itself, so the user can
see, back up, and move their own copy; removing the
container never silently removes the volume. No secret
is baked into the image, passed on the command line
where shell history keeps it, or printed at startup
(ADR-0061, ADR-0070). The command opens no port and
contacts no studio server by itself; anything it needs
from the network is named before it runs. Backups,
uptime, and patching stay the user's, labelled before
trust exactly as ADR-0072 states. A user with only a
phone cannot run this route, and the guide says so
plainly instead of assuming a laptop.

Design still owed, none invented here: the image
contents and size, the exact command and volume layout,
update and rollback by command, how a containerised
relay declares its limits to friends who meet there,
and the phone-only alternative route.

## Alternatives considered

The alternatives below are shapes assessed against
those constraints; the record does not claim each was
formally debated.

1. **Manual multi-step self-host setup only** —
   rejected: ADR-0072's right stays theoretical for
   most users.
2. **Container route as the only supported route** —
   rejected: locks out phone-only users and makes one
   vendor's runtime a gate on the user's own copy.
3. **Studio-hosted one-click deployment** — rejected:
   custody and operating cost, the hosted model refused
   by ADR-0016.
4. **One published pinned command, named volume, no
   baked secrets, other routes kept** — chosen.

## Decision

Majlis can be started self-hosted from one published
Docker command in the complete version — with the
recorded limits, that the image version is pinned and
never floating, that the data volume is named in the
command and removing the container never silently
removes it, that no secret is baked in, passed on the
command line, or printed, that the command opens no
port and contacts no studio server by itself, that
backups, uptime, and patching are the user's and
labelled before trust, that the container route is one
route and never the only door, that Simple shows
deployment state and limits exactly as Pro, that this
is governing design not yet demonstrated (66 Dart
files, no Dockerfile or compose file), and that no
one-command claim may appear in product text until a
real user is shown starting their own copy from the
published command (owner: Nero, 2026-12-23).

## Consequences

Easier:

- Self-hosting becomes one copyable command instead of
  an afternoon, so ADR-0072's right is exercisable.
- A pinned image and named volume make support,
  backup, and moving a copy concrete instead of folklore.

Harder:

- The image must be built, pinned, and kept patched as
  a release artefact, with its licence contents recorded.
- The phone-only route still needs its own answer; this
  record does not pretend the command serves that user.

Watched (evidence that would reopen this record):

- First published image: pinned and licence-recorded,
  or a floating tag?
- First user start: data found in the named volume,
  or rescued by hand?
- First only-route proposal: its own owner decision,
  or convenience quietly closing the other doors?

One-command start, named-volume persistence, secret
handling, and update by command are NOT TESTED until
shown working. Device behaviour is NOT TESTED.
