# ADR-0043: Desktop apps for Mac, Windows, and Linux, hard in the complete version (elaborates ADR-0009 fragment) — the desktop download is the primary form, one codebase, per-platform behaviour proven per platform, governing design not yet demonstrated

- Status: accepted (governing)
- Decision date: 2026-12-23 (the app vision of that day
  lists desktop apps for all systems, the primary
  download form, among the 17 hard features inside the
  one complete version, 256 of 279; the project plan
  carries desktop three systems in its hard-17 block
  and states desktop and local web first, native mobile
  deferred)
- Record written: 2027-01-01 (forty-third record under
  the `architecture_decision_records` rule in
  CONTRIBUTING.md; written retrospectively for an
  already-made decision, reconstructed from
  docs/APP-VISION.md, docs/PROJECT-PLAN.md, and
  docs/FEATURE-CENSUS.md feature 261 — hard, present at
  the reference application, reference only and not
  adopted — not from memory alone, and it does not claim
  a formal debate took place. Before writing, every
  prior record body, ADR-0001 to ADR-0042, was searched
  for this decision: "desktop" appears only in ADR-0007
  as a per-platform evidence warning, and ADR-0009
  (all platforms, one codebase) governs the platform
  set and language-per-layer organisation in brief,
  naming Windows, macOS, and Linux among six targets
  with only linux/ and web/ folders present. ADR-0009
  remains the originating governing record; this record
  elaborates only the desktop download as primary form
  and what it may never claim, never a second governing
  copy, and where readings differ both are re-checked
  together)
- Owner: Nero (DreamScape Studio)
- Scope: the downloadable desktop application for
  macOS, Windows, and Linux as the primary form of the
  complete version — what ships per system, how
  per-platform behaviour is proven, and what a desktop
  build may never claim from another system's evidence.
  Out of scope: the six-platform set and one-codebase
  organisation (ADR-0009), native iPhone and Android
  apps, watch, and widgets (deferred hard features,
  returning only by owner decision), the full web app
  and installable PWA (separate census features), and
  installer signing, store distribution, and update
  channel (open owner decisions). Overlap declared:
  ADR-0016 zero owner operating cost — the desktop app
  is a download the user runs, never a hosted service
  the owner operates; ADR-0019 local-first — desktop
  is where the user's copy and data live; ADR-0007
  app-closed continuity needs per-platform evidence, a
  desktop promise does not prove a phone promise and
  one desktop system does not prove another; ADR-0028
  one home — one desktop app per system from the one
  codebase, no per-system fork with its own features.
- Staleness trigger: re-check this record at the first
  windows/ or macos/ platform folder added, at the
  first desktop build run on a real Windows or Mac
  machine, at the first signing or distribution
  decision, or at any proposal to ship one desktop
  system ahead of the others as the complete version —
  whichever comes first.
- Supersedes: none. Superseded by: none.

## Context

The vision takes desktop apps for all systems into the
complete version as one of the 17 hard features and
names the desktop download the primary form; the plan
repeats desktop three systems in the hard-17 block and
states desktop and local web first, with native mobile
deferred for store review and separate build cost. The
census marks feature 261 hard and present at the
reference application; the reference desktop apps are
reference only, not adopted, and no competitor desktop
design is taken from them (ADR-0018).

The tree today does not demonstrate this. Measured
2027-01-01: tree/app carries linux/ and web/ platform
folders only — no windows/ and no macos/ folder — over
66 Dart files in tree/app/lib. A Linux build folder is
not a Windows or Mac application, and no desktop build
has run on a real machine of any of the three systems
in this record's evidence. This is governing design,
not demonstrated behaviour, and product text must not
claim desktop apps for Mac, Windows, and Linux until
each is built and tested on its own system.

Limits declared, not discovered later. Three systems
means three installers, three signing and warning
regimes, three sets of background, notification,
secure-storage, and file-access rules, and three
update paths — the shared UI shares none of that
evidence. The primary-form claim cuts both ways: if
the desktop download is primary, a broken installer or
an unsigned-binary warning wall is a broken first
impression, not a side channel. And primary never
means exclusive: the local web form and the deferred
native mobile apps keep their own records and
decisions, and desktop-first sequencing inside the one
complete version is engineering order, never a staged
release (ADR-0004).

Design still owed, none invented here: installer
format per system, signing certificates and their
cost against zero owner operating cost, update
mechanism and its trust root, per-system background
and notification behaviour, data-directory and
migration rules per system, and the minimum system
versions supported.

## Alternatives considered

The alternatives below are shapes assessed against
those constraints; the record does not claim each was
formally debated.

1. **Web only, no desktop download** — rejected:
   desktop is in the version's scope and named the
   primary form; a browser tab cannot carry the
   local-first copy, app-closed continuity, or file
   access the design promises (ADR-0019, ADR-0007).
2. **One desktop system first as the release, others
   later** — rejected as a release shape: one complete
   version ships once (ADR-0004); internal build order
   may sequence systems, the launch claim may not.
3. **Separate native desktop apps per system** —
   rejected: three codebases multiply every feature,
   string, and safety action by three (ADR-0009);
   native code stays an escape hatch, not a parallel
   UI.
4. **Wrapper around the hosted web app** — rejected:
   there is no hosted core to wrap (ADR-0016); a
   wrapper over a local web form that adds no desktop
   behaviour is a download that claims what it does
   not do.
5. **Desktop apps for Mac, Windows, and Linux from the
   one codebase as the primary download form, each
   system's behaviour proven on that system, signing
   and update design declared still owed** — chosen.

## Decision

Majlis ships desktop apps for macOS, Windows, and
Linux as one hard feature of the complete version
elaborating ADR-0009: the desktop download is the
primary form of the one complete version, built from
the one codebase with native code only as a declared
escape hatch, each system's installer, background,
notification, secure-storage, and file behaviour
proven on that system and never claimed from another
system's or the web form's evidence, the app a
download the user runs on their own machine with
their data local and no hosted service behind it —
with the recorded limits, that this is governing
design not yet demonstrated in the tree (linux/ and
web/ folders only, no windows/ or macos/ folder, no
real-machine desktop build in evidence), that
installer format, signing, and update mechanism are
design still owed against zero owner operating cost,
and that no desktop claim for any system may appear
in product text until that system is built and tested
(owner: Nero, 2026-12-23).

## Consequences

Easier:

- The primary form matches the local-first core: the
  user's copy, data, and agents' stored deliveries
  live on the user's own machine (ADR-0019).
- One codebase keeps desktop features, strings, and
  safety actions landing once across three systems
  (ADR-0009).
- Download distribution keeps owner operating cost at
  zero; no server stands between the user and their
  team (ADR-0016).

Harder:

- Three installer, signing, and update regimes must
  be designed and paid for or honestly worked around,
  against the zero-cost rule.
- Per-system background and notification rules make
  app-closed continuity three evidence problems, not
  one (ADR-0007).
- Primary-form status makes installer failure a
  launch failure; there is no quiet side channel to
  hide a broken first run in.

Watched (evidence that would reopen this record):

- First windows/ or macos/ folder: built and run on a
  real machine, or folder-only claimed as support?
- First signing decision: cost carried how, under
  zero owner operating cost, or warning wall accepted
  and declared?
- First update mechanism: trust root named and
  verified, or silent self-replacement?
- First per-system behaviour claim: evidence from that
  system, or borrowed from Linux or web?
- First proposal to launch one system first: refused
  as a staged release, or smuggled in?

Desktop apps for Mac, Windows, and Linux, installers,
signing, updates, and per-system background behaviour
are NOT TESTED until each system is built and run on a
real machine of that system. Device behaviour is NOT
TESTED.
