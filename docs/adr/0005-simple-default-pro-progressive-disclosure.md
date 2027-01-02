# ADR-0005: Simple default, Pro progressive disclosure

- Status: accepted (governing)
- Decision date: 2026-12-23
- Record written: 2027-01-01 (fifth record under the
  `architecture_decision_records` rule in CONTRIBUTING.md; written
  retrospectively for an already-made decision, so the context below
  is reconstructed from project records — `docs/APP-VISION.md`,
  `README.md`, and the code surfaces named in Scope — not from
  memory alone, and it does not claim a formal debate took place)
- Owner: Nero (DreamScape Studio)
- Scope: how much of Majlis a user sees by default and how the
  deeper surface is revealed, through two distinct mechanisms
  that this record governs together but does not conflate.
  First, `AppMode` gating: screens, routes, catalog entries, and
  diagnostic detail shown, hidden, or redirected based on the
  Simple/Pro mode. Current surfaces:
  `tree/app/lib/features/routing/majlis_router.dart` (the `AppMode`
  enum, its default, and the route guards),
  `tree/app/lib/features/activity/activity_catalog.dart` (the
  Simple/Pro tier of each activity screen),
  `tree/app/lib/features/activity/activity_screen.dart` (the
  `visibleIn` consumer that lists only the screens the current
  mode may see), and
  `tree/app/lib/features/chat/chat_screen.dart` (envelope and
  dead-letter detail behind `proMode`). Second, in-screen
  disclosure: `tree/app/lib/features/knowledge/knowledge_detail_screen.dart`
  keeps its Pro section in an always-present, collapsed-by-default
  `ExpansionTile`; that tile is not `AppMode`-gated at all and is
  reachable in either mode by expanding it. What the features
  themselves do is out of scope: this record governs disclosure,
  not capability.
- Staleness trigger: re-check this record at the first public
  release, at any proposal to make Pro a paid tier, a permission
  level, or a security boundary, at any new screen or diagnostic
  surface that must choose a tier, or when usability or device
  evidence shows Simple hiding something a user needed —
  whichever comes first.
- Supersedes: none. Superseded by: none.

## Context

Majlis ships one complete version of 256 of 279 census features
(ADR-0004), so the surface is large by design and breadth can
crowd the screen. The vision dated 2026-12-23 puts the answer in
the core of the complete version: an interface simple by default
with professional depth on request, in Arabic and English
(`docs/APP-VISION.md`, core list: "Simple default + Pro depth").
`README.md` states the same shape in one line: "Simple default,
Pro depth."

The code already implements that shape. The router defines
`enum AppMode { simple, pro }`, defaults it to Simple
(`ValueNotifier<AppMode>(AppMode.simple)`), and redirects the Pro
route back to settings while in Simple mode; the activity guard
reads the catalog as the single source, redirecting Pro screens
in Simple mode while HELP and ACCESSIBILITY, which are
Simple-tier and ungated, never redirect. In chat, `proMode`
defaults to false: Simple hides envelope diagnostics and
dead-letter ids and shows a plain permanent-failure explanation
instead, while Pro adds the envelope line and the failure detail.
Knowledge detail keeps its id/hash and copy-id action inside a
collapsed Pro section — in-screen `ExpansionTile` disclosure, not
`AppMode` gating, so it stays reachable in Simple by expanding
the tile. So the decision is already load-bearing in code; this
record makes its rule and its guardrails explicit before more
surfaces choose a tier by habit.

Two guardrails are codified now in this record as the governing
interpretation, evidenced by the current code named above; they
are not claimed as dated 2026-12-23 additions, and no
2026-12-23 source in the tree states their specifics — the
catalog tiers, ungated help/accessibility, and chat retry/abandon
visibility that evidence them were built later. They bind from
this record until a separate owner decision changes them. First,
Simple is a disclosure choice, never a safety choice: it must
never hide a safety, approval, or failure action the user needs
to take — approvals are Simple-tier in the catalog, the
dead-letter retry and abandon actions stay visible in Simple
(only the ids and diagnostics are hidden), and help and
accessibility are ungated. Second, Pro is progressive disclosure,
not a paywall, not a permission level, and not a security
boundary, unless a separate owner decision makes it one; anyone
can switch modes, and nothing about trust, access, or price
follows from the mode.

## Alternatives considered

The alternatives below are the disclosure shapes assessed against
those constraints; the record does not claim each was formally
debated.

1. **One flat surface: every feature and diagnostic always
   visible** — rejected: 256 features shown at once crowd the
   screen, which is exactly the failure the vision's core line
   rules out, and diagnostics like envelope ids are noise to a
   user who only needs to run their team.
2. **Pro by default, Simple as an opt-in lite mode** — rejected:
   the vision and README both say simple by default; making the
   crowded surface the first thing a new user sees inverts the
   decision and puts the burden of simplifying on the user.
3. **Separate Simple and Pro apps or builds** — rejected: one
   complete downloadable version (ADR-0004) and one codebase;
   two builds would split testing, locales, and fixes for a
   difference that is only disclosure.
4. **Pro as a paid tier, permission level, or security
   boundary** — rejected: not the current governing interpretation,
   with a real tension acknowledged rather than hidden — the
   vision's cost model floats income from "a paid version with
   deeper features" (`docs/APP-VISION.md` line 179), and
   ADR-0001 records price and payout as explicitly open. Neither
   prices the Pro *mode* specifically or ties depth to trust, so
   until that open price/payout decision is made, gating
   diagnostics behind payment or role would hide failure detail
   from the person who owns the account and must act on it. This
   shape returns only by a separate owner decision — which would
   also settle the open price question — never by drift.
5. **Simple default with Pro progressive disclosure: depth on
   request, safety/approval/failure actions and help/accessibility
   never hidden, Pro carrying no price, permission, or security
   meaning** — chosen.

## Decision

Majlis opens in Simple mode by default and reveals professional
depth only on request through Pro progressive disclosure, where,
under the guardrails codified now in this record from current
implemented behaviour and binding until a separate owner decision,
Simple never hides a safety, approval, or failure action the user
needs, help and accessibility stay ungated, and Pro is disclosure
only — not a paywall, permission level, or security boundary
(owner: Nero, 2026-12-23).

## Consequences

Easier:

- The first screen stays usable at 256-feature breadth: a new
  user sees the team system, not its diagnostics, and depth is
  one explicit switch away rather than a different product.
- Every new surface has a default answer to "which tier?":
  needed to act safely or at all means Simple or ungated;
  detail for understanding means Pro. The catalog keeps that
  answer in one place the router guard reads.
- Support and documentation can assume one default shape and
  name Pro explicitly when a step needs depth, instead of
  describing two products.

Harder:

- Every surface now carries a tier decision, and a wrong one is
  a real defect in both directions: needed action hidden in Pro
  strands a Simple user; diagnostics left in Simple re-crowd
  the screen the decision exists to keep clear.
- Both modes must be tested and screenshotted per surface; a
  change verified only in Pro says nothing about the default
  experience most users get.
- Mode state is one more thing that can disagree between
  surfaces if a screen reads its own flag instead of the shared
  `AppMode` source, so new surfaces must wire to the same
  notifier, not invent a local toggle.

Watched (evidence that would reopen this record):

- First public release: does the shipped default actually open
  Simple on every platform, with Pro reachable and reversible,
  and help/accessibility reachable from Simple?
- Any proposal to charge for Pro, tie it to roles, or treat it
  as a security boundary: that is a new owner decision and
  supersedes this record rather than quietly redefining "Pro".
- Usability or device evidence that Simple hid something a user
  needed to act on, or that Pro depth is undiscoverable when
  needed: the tier assignment, not the user, is what changes.
- A new screen or diagnostic surface landing without a tier, or
  reading a local mode flag: that is drift against this record,
  fixed by wiring it to the catalog and shared mode.

Whether this record discipline changes outcomes in practice is
NOT TESTED until the watch items above are revisited against it.
On-device behaviour, usability with real users, and human review
of this record are also NOT TESTED.
