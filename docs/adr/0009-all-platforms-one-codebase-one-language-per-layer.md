# ADR-0009: All platforms from one codebase, one language per layer

- Status: accepted (governing)
- Decision date: 2026-12-23
- Record written: 2027-01-01 (ninth record under the
  `architecture_decision_records` rule in CONTRIBUTING.md; written
  retrospectively for an already-made decision, so the context below
  is reconstructed from project records — `docs/PROJECT-PLAN.md`
  and `README.md` — not from memory alone, and it does not claim a
  formal debate took place)
- Owner: Nero (DreamScape Studio)
- Scope: which platforms the one complete version targets and how
  the code is organised across them: Android, iOS, Windows, macOS,
  Linux, and web from one codebase, with one language per layer —
  Flutter/Dart for the UI on every platform, TypeScript for the
  relay, connectors, web-facing parts, and the sealed-envelope
  core, Python for AI/data, Rust for the sensitive core and
  security, Go reserved for light networking, and
  Kotlin or Swift only where a native Android or Apple capability is
  needed — one core, one owner per file, and no function duplicated
  in two languages. Out of scope: the default language and the 14
  launch locales (ADR-0002), the optional relay's own design
  (ADR-0003), installer signing and store distribution (open owner
  decisions), and any platform beyond the six named, which returns
  only by a new owner decision.
- Staleness trigger: re-check this record at the first build run on
  a real Android or iOS device, at the first platform folder added
  beyond the linux/ and web/ folders present today, at the first
  native Kotlin or Swift code written, at any proposal to drop a
  named platform or split a platform into its own codebase, or at
  any framework change that withdraws a named platform — whichever
  comes first.
- Supersedes: none. Superseded by: none.
- Elaborated by: ADR-0043 (desktop download) and ADR-0068 (full web app).

## Context

The project plan preserved on 2026-12-23 states the platform shape
in one line: all systems from one code — Android, iPhone, Windows,
Mac, Linux, web — followed immediately by the language-per-layer
table: one language per layer, one core, one owner per file, no
duplicated functions (`docs/PROJECT-PLAN.md`, languages, systems,
and programming languages section). The README carries the same
decision as the current target: all platforms one codebase is the
target (Android, iOS, Windows, macOS, Linux, web), with the honest
present state beside it — platform folders present today are linux/
and web/ only, so real-device and iOS/macOS behaviour is NOT TESTED
(`README.md`, scope and layout sections).

The layer table is concrete. Flutter/Dart carries the UI for every
platform from `tree/app`. TypeScript carries the optional relay
(ADR-0003), the connectors, and the sealed-envelope core. Python is
the AI/data layer and holds the core reference model; the Rust
core mirrors that reference contract as the sensitive core and
security layer, standard library only — the reference model is
the contract, the Rust core is its production mirror, and a
behaviour change lands in the contract and the mirror together
or it has not landed. Go is reserved for
light networking and no Go code exists in the tree yet. Kotlin and Swift appear only when a native
capability is needed on Android or Apple platforms respectively;
they are escape hatches, not parallel UIs.

The reason for one codebase is the rest of the decision set. One
complete version of 256 of 279 features (ADR-0004), 14 UI languages
before launch with full RTL for Arabic, Persian, and Urdu in
the implemented launch set (ADR-0002), and the Simple/Pro
disclosure rule (ADR-0005)
each multiply by the number of separate codebases. A small studio
with no operating budget cannot keep six native UIs, six
localisation surfaces, and six disclosure behaviours in agreement;
drift between platforms would become the product. One codebase
makes a feature, a string, and a safety action land once and be
checked once, with platform differences confined to the native
escape hatch and declared per platform.

The honest limits are part of the decision, not footnotes. A shared
UI does not make platform behaviour identical: background work,
notifications, secure storage, file access, and store rules differ
per platform and are exactly where app-closed continuity (ADR-0007)
and account storage (ADR-0008) meet the operating system. Today
only the linux/ and web/ platform folders exist in `tree/app`, and
the README measures devices at 0 of 5 tested. This record governs
the target and the organisation; it does not upgrade the evidence.

## Alternatives considered

The alternatives below are the shapes assessed against those
constraints; the record does not claim each was formally debated.

1. **Separate native app per platform** — rejected: six UIs, six
   localisation and RTL surfaces, and six Simple/Pro behaviours to
   keep in agreement on a zero operating budget; feature drift
   between platforms would break the one complete version
   (ADR-0004) into six partial ones.
2. **Web-only app, no installable platforms** — rejected: the
   decision is a downloadable version people run as their own copy
   (ADR-0004, ADR-0008); a browser tab cannot hold the local account, agent
   keys, and app-closed behaviour the model depends on, and web
   remains one of the six targets, not the only one.
3. **One shared core with a native UI per platform** — rejected:
   it keeps the most expensive surface — screens, strings,
   disclosure, accessibility — duplicated six times while sharing
   only the part that was already one core; the duplication the
   plan forbids returns through the UI layer.
4. **Android first, other platforms later as separate efforts** —
   rejected: it contradicts the one complete version with no
   staged releases (ADR-0004) and strands the 14-language and
   platform promises as later work that a small team may never
   reach; platform folders may land in build order, but the
   codebase and the target are one from the start.
5. **All six platforms from one Flutter/Dart codebase, one
   language per layer, native Kotlin/Swift only where a platform
   capability requires it, limits declared** — chosen.

## Decision

Majlis targets Android, iOS, Windows, macOS, Linux, and web from
one codebase — Flutter/Dart UI in `tree/app`, TypeScript relay,
connectors, and envelope core, Python AI/data, Rust sensitive core,
Go reserved for light networking, Kotlin/Swift only where a native capability is
needed — with one core, one owner per file, and no function
duplicated in two languages, and the recorded limits, that only the
linux/ and web/ platform folders exist today, that real-device and
iOS/macOS behaviour is NOT TESTED with devices measured 0 of 5, and
that a shared UI does not make background work, notifications,
secure storage, or store rules identical per platform, stated
wherever the platform claim is described (owner: Nero, 2026-12-23).

## Consequences

Easier:

- A feature, a localised string, an RTL fix, and a safety action
  land once and are checked once for every platform, which is what
  makes 256 features in 14 languages reachable by a small team.
- One owner per file and no duplicated function in two languages
  keep review and merge ownership unambiguous across layers.
- The native escape hatch is explicit and narrow, so platform
  capability gaps surface as named Kotlin/Swift work instead of
  quiet forks.

Harder:

- Every platform folder still has to be added and proven: today
  linux/ and web/ exist, and Android, iOS, Windows, and macOS
  builds, signing, and store rules are unproven work, not
  consequences of the shared code.
- Platform behaviour differences — background execution,
  notifications, secure storage, file access — concentrate in the
  escape hatch and in per-platform evidence that ages with each OS
  release.
- A framework limitation on one platform can hold a feature for
  all six, so workarounds must be declared per platform rather
  than silently degrading the shared surface.

Watched (evidence that would reopen this record):

- First build on a real Android or iOS device: does the shared UI
  hold its layout, RTL, and disclosure behaviour, and what native
  code did it actually need?
- First platform folder added beyond linux/ and web/: build,
  signing, and store evidence for that platform, recorded before
  the platform is claimed.
- First native Kotlin or Swift code: is it a narrow capability
  bridge, or the start of a duplicated function the plan forbids?
- Any proposal to drop a named platform, split a platform into
  its own codebase, or add a seventh platform: that is a new
  owner decision superseding this record, never a quiet exception.

Whether this record discipline changes outcomes in practice is
NOT TESTED until the watch items above are revisited against it.
Real-device behaviour on Android and iOS, Windows and macOS builds,
installer signing, store review, and per-platform background and
notification behaviour are also NOT TESTED.
