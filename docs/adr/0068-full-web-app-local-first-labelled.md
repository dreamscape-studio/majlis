# ADR-0068: Full web app in the complete version (elaborates ADR-0009 fragment) — same Majlis in the browser, local-first, never a hosted service, governing design not yet demonstrated

- Status: accepted (governing)
- Decision date: 2026-12-23 (the app vision of that
  day puts all 239 buildable features of the 279-feature
  census inside the one complete version, 256 of 279;
  a full web app is one of the buildable 239. Its
  census neighbours, features 258 creator agent sales
  and 259 creator revenue dashboard, are hard
  hosted-model features deferred outside the 256 and
  are not decided here; feature 257 referral programme
  is already governed by ADR-0026)
- Record written: 2027-01-01 (sixty-eighth record
  under the `architecture_decision_records` rule in
  CONTRIBUTING.md; written retrospectively for an
  already-made decision, reconstructed from
  docs/APP-VISION.md and docs/FEATURE-CENSUS.md
  feature 262 full web app — buildable for personal
  use, present at the reference application, reference
  only and not adopted — not from memory alone, and
  it does not claim a formal debate took place. Before
  writing, every prior record body, ADR-0001 to
  ADR-0067, was searched in English and Arabic for
  this decision: ADR-0009 already governs web among
  the six platform targets from one codebase in brief,
  and ADR-0043 names the full web app a separate
  census feature out of its desktop scope — so this
  record is an explicit elaboration of ADR-0009's
  fragment, ADR-0009 remains the originating governing
  record, and no second governing copy is created)
- Owner: Nero (DreamScape Studio)
- Scope: Majlis usable in full from a browser — the
  same rooms, agents, approvals, and knowledge as the
  downloaded app, from the one codebase (ADR-0009),
  served as the user's own local web or from hosting
  the user controls, never as a hosted service the
  app owner operates. Out of scope: the six-platform
  set itself (ADR-0009), the desktop download as
  primary form (ADR-0043), the installable PWA
  (feature 263, separate), native iPhone and Android
  apps (feature 260, deferred hard), and any public
  Majlis website or marketing page. Overlap declared,
  seven co-governing fragments enumerated for re-check
  on supersession: ADR-0009 all platforms one
  codebase — web is one target, never a fork;
  ADR-0016 zero owner operating cost — no hosted
  service the owner runs or pays for; ADR-0019
  local-first — browser data lives with the user,
  clearing browser storage is labelled for what it
  destroys; ADR-0005 Simple and Pro — same plain
  state in Simple exactly as in Pro, safety and
  approvals never web-gated; ADR-0061 encrypted keys
  at rest — browser secret storage limits declared,
  never plain; ADR-0024 budgets and audit — web
  actions permitted and audited like any surface;
  ADR-0028 one home — one web surface, no second
  feature set.
- Staleness trigger: re-check this record at the
  first web build served to a real user, the first
  hosting form proposed, the first browser-storage
  persistence claim, or the first product-text claim
  about the web app — whichever comes first.
- Supersedes: none. Superseded by: none.
- Elaborated by: ADR-0069 (installable PWA).

## Context

The census marks feature 262, full web app, buildable
for personal use and present at the reference
application; the reference web app is reference only,
not adopted, and no competitor web design is taken
from it (ADR-0018). The plan states desktop and local
web first, native mobile deferred (ADR-0043), so the
browser is an early surface, not an afterthought —
but early never means lesser: a web surface missing
approvals, failure states, or accessibility would be
a second, weaker Majlis, against one home
(ADR-0028) and Simple never hiding safety (ADR-0005).

The tree today does not demonstrate this, and the
limit is stated plainly. Measured 2027-01-01: 66 Dart
files in tree/app/lib, and tree/app carries linux/
and web/ platform folders, the web folder holding
the standard index, manifest, and icons. A web
platform folder is not a demonstrated full web app:
no served build, browser session, storage
persistence, or notification behaviour is in this
record's evidence. This is governing design, not
demonstrated behaviour, and product text must not
claim a full web app until a served build is shown
working in a real browser.

Limits declared, not discovered later. The web app
is never a hosted service the app owner operates or
pays for (ADR-0016): it runs as the user's local web
or on hosting the user controls. Browser storage is
fragile by nature — clearing it, private windows, and
storage eviction are labelled for what they destroy
before the user trusts the browser with the only copy
(ADR-0019). Secrets follow ADR-0061: browser secret
storage limits are declared plainly, never plain
files or logs. Background work, notifications, and
file access in a browser differ from desktop and are
proven in the browser, never borrowed from desktop
evidence (ADR-0007, ADR-0043).

Design still owed, none invented here: the serving
form (local web, user's own hosting, or both),
session and sign-in shape, storage persistence and
backup warnings, notification and background limits,
and how large files move in and out of the browser.

## Alternatives considered

The alternatives below are shapes assessed against
those constraints; the record does not claim each was
formally debated.

1. **Hosted Majlis web service the owner operates** —
   rejected: operating cost and custody of user data,
   against ADR-0016 and ADR-0019.
2. **Reduced web viewer, full app only on desktop** —
   rejected: a second weaker Majlis, approvals and
   failures hidden by surface, against ADR-0005 and
   ADR-0028.
3. **Separate web codebase** — rejected: platform
   drift becomes the product, against ADR-0009.
4. **Full web app from the one codebase, local-first,
   user-served, limits labelled** — chosen.

## Decision

Majlis carries a full web app in the complete
version, elaborating ADR-0009's web fragment — with
the recorded limits, that it is the same Majlis from
the one codebase and never a fork or reduced viewer,
that it is served as the user's local web or from
hosting the user controls and never as a hosted
service the app owner operates, that browser storage
fragility is labelled before the user trusts it with
the only copy, that secrets follow the encrypted
key-store boundary with browser limits declared,
that Simple states the same plain state as Pro with
safety and approvals never web-gated, that web
actions are permitted and audited, that this is
governing design not yet demonstrated (66 Dart
files, a web platform folder, no served build
shown), and that no web-app claim may appear in
product text until a served build is shown working
in a real browser (owner: Nero, 2026-12-23).

## Consequences

Easier:

- Any device with a browser reaches the user's team
  without an install.
- One codebase keeps web and desktop features from
  drifting apart.

Harder:

- Browser storage, notifications, and background
  limits must be explained without scaring or
  misleading.
- Serving form and session shape must stay inside
  zero owner operating cost.

Watched (evidence that would reopen this record):

- First served build: same Majlis, or a reduced
  viewer creeping in?
- First hosting proposal: user's own, or owner-run
  by the back door?
- First product-text web claim: shown in a real
  browser, or ahead of evidence?

Served build, browser storage persistence, session,
and notification behaviour are NOT TESTED until shown
in a real browser. Device behaviour is NOT TESTED.
