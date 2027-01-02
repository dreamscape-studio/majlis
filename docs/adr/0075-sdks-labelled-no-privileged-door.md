# ADR-0075: SDKs in the complete version — documented, versioned libraries for building against Majlis through the same permitted routes, labelled with their stability, never a privileged door around approval, permission, or the sealed envelope, governing design not yet demonstrated

- Status: accepted (governing)
- Decision date: 2026-12-23 (the app vision of that
  day puts all 239 buildable features of the 279-feature
  census inside the one complete version, 256 of 279;
  SDKs are one of the buildable 239. Its census
  neighbours are feature 270 small single-server stack,
  buildable and already governed by ADR-0074, and
  feature 272 MCP server registry, buildable and
  separate, not decided here)
- Record written: 2027-01-01 (seventy-fifth record
  under the `architecture_decision_records` rule in
  CONTRIBUTING.md; written retrospectively for an
  already-made decision, reconstructed from
  docs/APP-VISION.md and docs/FEATURE-CENSUS.md
  feature 271 SDKs — buildable for personal use,
  missing at the reference application, reference only
  and not adopted — not from memory alone, and it does
  not claim a formal debate took place. Before writing,
  every prior record body, ADR-0001 to ADR-0074, was
  searched in English and Arabic for this decision:
  "SDK" appears only in ADR-0074 naming feature 271
  separate, "public API", "plugin", and "extension"
  appear nowhere, and the Arabic equivalents appear
  nowhere in ADR-0001 to ADR-0074. No earlier record
  governs SDKs in brief, so this is not an elaboration
  and no second governing copy is created; the
  neighbouring fragments it must respect are enumerated
  in Scope below)
- Owner: Nero (DreamScape Studio)
- Scope: the shape of SDKs in the complete version —
  documented, versioned libraries a developer uses to
  build an agent, a bridge, or a tool against Majlis
  through the routes the app already permits. Out of
  scope: the MCP server registry (feature 272,
  separate); which languages ship first and the SDK's
  own licence text, both design still owed below and
  not invented here; and any hosted developer platform,
  key-issuing service, or usage billing, which
  ADR-0016 refuses. Overlap declared, seven
  co-governing fragments enumerated for re-check on
  supersession: ADR-0018 reuse only under licence —
  reference SDKs are ideas only, no code taken;
  ADR-0001 dual licence — the SDK licence must be
  stated plainly beside the app licence, never implied;
  ADR-0024 per-tool permission — code built on an SDK
  gets Allow, Ask, or Block exactly as any agent does;
  ADR-0010 decision inbox — an SDK call never
  fake-resolves an approval; ADR-0061 encrypted keys —
  SDK examples never teach plain-file secrets;
  ADR-0005 Simple and Pro — what an SDK-built thing can
  do is plain in Simple exactly as in Pro; ADR-0028
  one home — one SDK statement and one version line,
  no per-surface claims drifting apart.
- Staleness trigger: re-check this record at the first
  published SDK, the first third-party thing built on
  one, the first breaking version change, or the first
  product-text claim about SDKs — whichever comes
  first.
- Supersedes: none. Superseded by: none.

## Context

The census marks feature 271, SDKs, buildable for
personal use and missing at the reference application;
the reference examples are reference only, not adopted,
and no competitor design is taken from them (ADR-0018).
Majlis already lets agents join by routes platforms
allow (ADR-0017) and lets the user self-host the whole
copy (ADR-0072); an SDK is the documented door for
building against those same routes instead of scraping
screens or reverse-engineering the app. The dishonest
version is equally familiar — an SDK that quietly
carries privileges the app itself does not grant:
approvals answered in code, permissions widened by
linking a library, sealed rooms readable through a
debug call, or secrets pasted into example files.

The tree today does not demonstrate this, and the limit
is stated plainly. Measured 2027-01-01: 66 Dart files
in tree/app/lib, and every "SDK" mention in the tree
is the Flutter or Dart toolchain, not a Majlis SDK —
no published library, no version line, and no developer
documentation surface. This is governing design, not
demonstrated behaviour, and product text must not claim
SDKs until a real third-party thing is shown built on
one through a permitted route.

Limits declared, not discovered later. An SDK grants
nothing by itself: code built on it faces the same
per-tool permission, budget, and audit as any agent
(ADR-0024), and an approval it requests waits in the
decision inbox like any other (ADR-0010). It never
opens sealed content the app would not show that
caller (ADR-0006). Its licence is stated in plain
words beside the app's dual licence before anyone
builds on it, so nobody discovers after shipping that
linking carried obligations nobody declared (ADR-0001).
Stability is labelled per version — what is stable,
what may break, and how a breaking change is announced
— and a silent breaking change is a defect, not a
release. Examples run against the user's own copy and
teach the key-store boundary, never a plain secret in
a file (ADR-0061). No SDK needs a studio account, a
hosted key service, or a usage bill to build against a
self-hosted copy (ADR-0016, ADR-0072).

Design still owed, none invented here: which languages
ship first, the SDK licence text itself, the exact
surface (agent, bridge, tool, or all three), versioning
and deprecation periods, and how an SDK-built thing
declares itself to the owner before it connects.

## Alternatives considered

The alternatives below are shapes assessed against
those constraints; the record does not claim each was
formally debated.

1. **No SDK; screens and scraping only** — rejected:
   building against Majlis becomes reverse-engineering,
   and every integration breaks silently.
2. **Privileged partner SDK** — rejected: a door around
   approval and permission is the hosted model in
   library form, refused by ADR-0016 and ADR-0024.
3. **Undocumented internal libraries published as-is**
   — rejected: no version line, no stability label, and
   licence obligations discovered after shipping.
4. **Documented, versioned SDKs through the same
   permitted routes, granting nothing by themselves,
   licence and stability labelled** — chosen.

## Decision

Majlis ships SDKs in the complete version — with the
recorded limits, that an SDK grants no permission,
approval, budget, or sealed-content access by itself,
that code built on one faces the same gates as any
agent, that its licence and per-version stability are
labelled in plain words before anyone builds on it,
that examples teach the key-store boundary and run
against the user's own copy with no studio account or
usage bill, that Simple shows what an SDK-built thing
can do exactly as Pro, that this is governing design
not yet demonstrated (66 Dart files, toolchain mentions
only, no SDK surface), and that no SDK claim may appear
in product text until a real third-party thing is shown
built on one (owner: Nero, 2026-12-23).

## Consequences

Easier:

- Building an agent or bridge against Majlis becomes a
  documented route instead of screen-scraping.
- The permission and approval story stays one story,
  told once, for app, terminal, and SDK alike.

Harder:

- A version line is a promise; breaking changes need
  announcement and deprecation discipline forever.
- The SDK licence beside the app's dual licence must
  be chosen carefully once, because builders rely on it.

Watched (evidence that would reopen this record):

- First published SDK: licence and stability labelled,
  or implied?
- First third-party build: same gates as any agent, or
  a quiet privilege?
- First breaking change: announced with a deprecation
  path, or silent?

SDK build, third-party integration, version stability,
and licence labelling are NOT TESTED until shown
working. Device behaviour is NOT TESTED.
