# ADR-0072: Free self-hosting in the complete version (elaborates ADR-0016 and ADR-0008 fragments) — the user may run their own copy on their own machine or account at no Majlis charge, labelled with what self-hosting does not promise, never a studio-hosted service, governing design not yet demonstrated

- Status: accepted (governing)
- Decision date: 2026-12-23 (the app vision of that
  day puts all 239 buildable features of the 279-feature
  census inside the one complete version, 256 of 279;
  free self-hosting is one of the buildable 239. Its
  census neighbours are feature 267 offline work and
  later sync, hard and already governed by ADR-0042,
  and feature 269 one-command Docker deployment,
  buildable and separate, elaborated by ADR-0073)
- Record written: 2027-01-01 (seventy-second record
  under the `architecture_decision_records` rule in
  CONTRIBUTING.md; written retrospectively for an
  already-made decision, reconstructed from
  docs/APP-VISION.md and docs/FEATURE-CENSUS.md
  feature 268 free self-hosting — buildable for
  personal use, missing at the reference application,
  reference only and not adopted — not from memory
  alone, and it does not claim a formal debate took
  place. Before writing, every prior record body,
  ADR-0001 to ADR-0071, was searched in English and
  Arabic for this decision: "self-host" appears only
  in ADR-0001 naming a self-hosted trust model, in
  ADR-0008 naming a download run locally or self-hosted
  as the base model, and in ADR-0016 naming each user
  running their own copy under zero owner operating
  cost; "self host" and the Arabic equivalents appear
  nowhere; "hosting" also appears in ADR-0019 and in
  ADR-0068/0069 naming hosting the user controls for
  the web app and PWA, a co-governing fragment
  enumerated below. The governing fragments already stand in
  ADR-0016 (download, not a hosted service; zero owner
  operating cost) and ADR-0008 (self-service local
  accounts on the user's own device or self-hosted
  copy) — so this is an explicit elaboration of those
  fragments, ADR-0016 and ADR-0008 remain the
  originating governing records, linked both ways, and
  no second governing copy is created)
- Owner: Nero (DreamScape Studio)
- Scope: the user's right and route to run their own
  Majlis copy — app, relay, or meeting point — on
  hardware or an account the user controls, in the
  complete version, with no Majlis hosting charge, seat,
  or usage bill for doing so. Out of scope: one-command
  Docker deployment (feature 269, separate); the small
  single-server stack shape (feature 270, separate,
  elaborated by ADR-0074);
  any studio-operated hosted Majlis, which ADR-0016
  refuses; and the copy price itself, a separate open
  owner decision this record does not settle — "free
  self-hosting" means no hosting charge, never a promise
  that the Majlis copy is free. Overlap declared, eight
  co-governing fragments enumerated for re-check on
  supersession: ADR-0016 zero operating cost — the
  studio runs no server for the user and bills no
  hosting; ADR-0008 self-service accounts — accounts
  live on the user's own copy, no central account
  database; ADR-0003 optional relay — a self-hosted
  relay is the user's own, on the user's own account;
  ADR-0019 local-first — self-hosting moves the user's
  data only where the user puts it; ADR-0001 licence —
  self-hosting runs under the AGPL/commercial terms,
  this record grants no licence beyond them; ADR-0005
  Simple and Pro — self-hosted state and its limits
  plain in Simple exactly as in Pro; ADR-0028 one home
  — one self-hosting route and statement, no per-surface
  hosting claims drifting apart; ADR-0068/0069
  user-controlled hosting — web and PWA served from
  hosting the user controls, never owner-hosted, the
  same boundary this record generalises.
- Staleness trigger: re-check this record at the first
  copy self-hosted by a real user, the first self-host
  setup guide published, the first proposal for a
  studio-hosted tier, or the first product-text claim
  about self-hosting — whichever comes first.
- Supersedes: none. Superseded by: none.

## Context

The census marks feature 268, free self-hosting,
buildable for personal use and missing at the reference
application; the reference examples are reference only,
not adopted, and no competitor design is taken from
them (ADR-0018). A user who cannot run Majlis on their
own machine or account is renting their own team back
from whoever hosts it, and every hosted copy creates
operating cost, custody of rooms and keys, and a
shutdown risk the owner never chose (ADR-0016,
ADR-0019) — but self-hosting is also where promises go
dishonest: "free" that hides a hosting bill, "your
server" that still phones home, and setup guides that
assume a laptop, a card, or an administrator the user
does not have.

The tree today does not demonstrate this, and the limit
is stated plainly. Measured 2027-01-01: 66 Dart files
in tree/app/lib, and no self-hosting setup surface,
hosting statement, or deployment guide among them.
This is governing design, not demonstrated behaviour,
and product text must not claim free self-hosting until
a real user is shown running their own copy from the
published route with no Majlis charge.

Limits declared, not discovered later. Self-hosting
carries no Majlis hosting charge, seat, or usage bill;
whatever the user's own hardware or account costs them
is theirs and is declared as theirs, never dressed as
free. The copy price remains a separate open owner
decision; nothing here promises Majlis free. A
self-hosted copy sends no rooms, keys, or usage home
to the studio; any update check or telemetry would need
its own owner decision and a plain label. Backups,
uptime, and security patching of a self-hosted copy are
the user's, and the app says so plainly before the user
trusts it with the only copy (ADR-0059, ADR-0061).

Design still owed, none invented here: the supported
self-host shapes (device-only, home machine, user's
cloud account), the setup route for a user with only a
phone, update and backup guidance, and how a
self-hosted relay declares its limits to friends who
meet there.

## Alternatives considered

The alternatives below are shapes assessed against
those constraints; the record does not claim each was
formally debated.

1. **Studio-hosted Majlis only** — rejected: custody
   and operating cost, the hosted model refused by
   ADR-0016.
2. **Self-hosting as a paid tier** — rejected: turns
   running your own copy into rent, against the census
   feature's own name and ADR-0066's no-paid-seat rule.
3. **Self-hosting allowed but undocumented** —
   rejected: a right nobody can exercise is a label,
   not a feature.
4. **Free self-hosting on the user's own machine or
   account, limits labelled, copy price separate** —
   chosen.

## Decision

Majlis can be self-hosted free of any Majlis hosting
charge in the complete version — with the recorded
limits, that the user runs their own copy on hardware
or an account they control, that their own hardware or
account costs are declared as theirs and never dressed
as free, that the copy price is a separate open owner
decision and nothing here promises Majlis free, that a
self-hosted copy sends no rooms, keys, or usage home,
that backups, uptime, and patching are the user's and
labelled before trust, that Simple shows self-hosted
state and limits exactly as Pro, that this is governing
design not yet demonstrated (66 Dart files, no
self-hosting surface), and that no self-hosting claim
may appear in product text until a real user is shown
running their own copy from the published route with no
Majlis charge (owner: Nero, 2026-12-23).

## Consequences

Easier:

- A user can keep their whole team on their own
  machine or account, with no hosting bill and no
  shutdown risk from the studio.
- Zero owner operating cost holds by construction
  (ADR-0016), not by hoping nobody uses the service.

Harder:

- The setup route must work for a phone-only user, or
  say plainly where it cannot.
- Support limits for self-hosted copies must be stated
  before users depend on them, not after a failure.

Watched (evidence that would reopen this record):

- First self-hosted copy: running from the published
  route, or rescued by hand?
- First setup guide: phone-only route shown, or
  laptop assumed?
- First hosted-tier proposal: its own owner decision,
  or smuggled in as convenience?

Self-host setup, no-charge statement, phone-only route,
and backup labelling are NOT TESTED until shown
working. Device behaviour is NOT TESTED.
