# ADR-0069: Installable PWA in the complete version (elaborates ADR-0068 fragment) — installs to the home screen, never sold as a native app, governing design not yet demonstrated

- Status: accepted (governing)
- Decision date: 2026-12-23 (the app vision of that
  day puts all 239 buildable features of the 279-feature
  census inside the one complete version, 256 of 279;
  an installable PWA is one of the buildable 239. Its
  census neighbour, feature 264 terminal client, is a
  separate buildable feature not decided here; feature
  265 watch and widgets is hard and deferred outside
  the 256)
- Record written: 2027-01-01 (sixty-ninth record
  under the `architecture_decision_records` rule in
  CONTRIBUTING.md; written retrospectively for an
  already-made decision, reconstructed from
  docs/APP-VISION.md and docs/FEATURE-CENSUS.md
  feature 263 installable PWA — buildable for personal
  use, missing at the reference application, reference
  only and not adopted — not from memory alone, and
  it does not claim a formal debate took place. Before
  writing, every prior record body, ADR-0001 to
  ADR-0068, was searched in English and Arabic for
  this decision: ADR-0068 names the installable PWA a
  separate census feature out of its full-web-app
  scope, and ADR-0043 likewise names it separate from
  the desktop download — so this record is an explicit
  elaboration of ADR-0068's fragment, ADR-0068 remains
  the originating governing record for the web surface,
  and no second governing copy is created)
- Owner: Nero (DreamScape Studio)
- Scope: the full web app (ADR-0068) installable to
  the home screen or desktop as a PWA — its own icon,
  its own window, offline shell where the browser
  allows — from the one codebase (ADR-0009), served
  as the user's own local web or from hosting the user
  controls, never as a hosted service the app owner
  operates. Out of scope: the full web app itself
  (ADR-0068), the desktop download as primary form
  (ADR-0043), native iPhone and Android apps (feature
  260, deferred hard), app-store listing of any kind,
  and the terminal client (feature 264, separate).
  Overlap declared, seven co-governing fragments
  enumerated for re-check on supersession: ADR-0068
  full web app — the PWA installs that same Majlis,
  never a reduced shell; ADR-0009 one codebase — the
  PWA is a packaging of the web target, never a fork;
  ADR-0016 zero owner operating cost — no owner-run
  hosting or store account the owner pays for;
  ADR-0019 local-first — installed data lives with
  the user, uninstall and storage clearing labelled
  for what they destroy; ADR-0005 Simple and Pro —
  install prompts and limits stated plainly in Simple
  exactly as in Pro; ADR-0061 encrypted keys at rest —
  browser secret storage limits declared, never plain;
  ADR-0028 one home — one installed surface, no second
  feature set behind the icon.
- Staleness trigger: re-check this record at the
  first installable build shown on a real device, the
  first install-prompt wording, the first offline or
  notification claim, or the first product-text claim
  about the PWA — whichever comes first.
- Supersedes: none. Superseded by: none.

## Context

The census marks feature 263, installable PWA,
buildable for personal use and missing at the
reference application; the reference PWA examples are
reference only, not adopted, and no competitor PWA
design is taken from them (ADR-0018). Installing to
the home screen is how a browser surface earns a
permanent place beside native apps, but the icon
must never borrow a native claim: a PWA's storage,
notifications, background work, and file access are
the browser's, and each limit is declared where the
user meets it, never discovered after trust
(ADR-0068, ADR-0005).

The tree today does not demonstrate this, and the
limit is stated plainly. Measured 2027-01-01: 66 Dart
files in tree/app/lib, and tree/app/web holds the
standard index, manifest, and icons. A manifest file
is not a demonstrated installable PWA: no install
prompt, home-screen launch, offline shell, service
worker behaviour, or notification delivery is in this
record's evidence. This is governing design, not
demonstrated behaviour, and product text must not
claim an installable PWA until an install is shown
working on a real device.

Limits declared, not discovered later. The PWA is
never sold as a native app and never listed in an
app store as one; where a platform cannot install it
or restricts its storage or notifications, that is
labelled plainly instead of papered over. Uninstall
and browser-storage clearing are labelled for what
they destroy before the user trusts the installed
copy with the only data (ADR-0019). Secrets follow
ADR-0061: browser secret storage limits are declared
plainly, never plain files or logs. Updates arrive
through the user's own serving form (ADR-0068), never
through an owner-run update service (ADR-0016).

Design still owed, none invented here: the install
prompt wording and timing, offline shell scope,
service worker update behaviour, notification
permission flow per platform, and how an installed
copy warns before storage eviction.

## Alternatives considered

The alternatives below are shapes assessed against
those constraints; the record does not claim each was
formally debated.

1. **Native store apps instead of a PWA** — rejected
   for this feature: feature 260 is deferred hard, and
   store custody contradicts zero owner operating cost
   (ADR-0016).
2. **Browser tab only, no install** — rejected: the
   census feature is installability itself, and a tab
   is easily lost beside the team it serves.
3. **Reduced installed shell, full app in the tab** —
   rejected: a second weaker Majlis behind the icon,
   against ADR-0005 and ADR-0028.
4. **Installable PWA of the same full web app,
   local-first, limits labelled, never a native
   claim** — chosen.

## Decision

Majlis carries an installable PWA in the complete
version, elaborating ADR-0068's PWA fragment — with
the recorded limits, that it installs the same full
web app from the one codebase and never a reduced
shell, that it is served as the user's local web or
from hosting the user controls and never as a hosted
service the app owner operates, that it is never sold
as a native app or store-listed as one, that
uninstall and storage clearing are labelled for what
they destroy, that secrets follow the encrypted
key-store boundary with browser limits declared, that
Simple states the same plain state as Pro, that this
is governing design not yet demonstrated (66 Dart
files, a web manifest, no install shown), and that no
PWA claim may appear in product text until an install
is shown working on a real device (owner: Nero,
2026-12-23).

## Consequences

Easier:

- The team sits on the home screen without a store
  account, review queue, or native build per platform.
- One codebase keeps installed, tab, and desktop
  features from drifting apart.

Harder:

- Per-platform install, storage, and notification
  limits must be explained without scaring or
  misleading.
- Offline shell and update behaviour must stay honest
  about what is cached and what is live.

Watched (evidence that would reopen this record):

- First install shown: same Majlis, or a reduced
  shell creeping in?
- First platform limit met: labelled plainly, or
  hidden behind the icon?
- First product-text PWA claim: shown on a real
  device, or ahead of evidence?

Install prompt, home-screen launch, offline shell,
service worker, and notification behaviour are NOT
TESTED until shown on a real device. Device behaviour
is NOT TESTED.
