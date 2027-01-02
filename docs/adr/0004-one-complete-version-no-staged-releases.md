# ADR-0004: One complete version, no staged releases

- Status: accepted (governing)
- Decision date: 2026-12-23
- Record written: 2027-01-01 (fourth record under the
  `architecture_decision_records` rule in CONTRIBUTING.md; written
  retrospectively for an already-made decision, so the context below
  is reconstructed from project records — `docs/APP-VISION.md` and
  `docs/FEATURE-CENSUS.md` — not from memory alone)
- Owner: Nero (DreamScape Studio)
- Scope: the release shape of Majlis itself — what the first
  downloadable version contains, what is deferred or declared
  impossible, and every roadmap, scope, or launch statement that
  describes a partial or staged first release. Internal build
  order, slices, and test milestones are out of scope: work may be
  built and verified in any order, but none of it is a release.
- Staleness trigger: re-check this record at the first public
  release, at any proposal to ship a partial version or split the
  launch into stages, or when the feature census denominator
  changes — whichever comes first.
- Supersedes: none. Superseded by: none.

## Context

Majlis was scoped from a market feature census: 279 distinct
features in 20 categories, of which 239 are buildable, 38 are
hard, and 2 are impossible from our side (`docs/APP-VISION.md`,
feature-scope section; census in `docs/FEATURE-CENSUS.md`). The
owner decision of 2026-12-23 00:21 fixed the release shape
before building: one complete version that ships once, with no
separate release stages. The complete version contains all 239
buildable features plus 17 of the 38 hard features that need no
hosted server and no operating cost on the studio — 256 of 279
in total. The remaining 21 hard features are deferred with
stated reasons (enterprise identity and compliance, per-agent
phone/computer, cross-company bridges and federation, and other
shapes that need continuous operation, provider cost, or another
party's agreement), and the 2 impossible features are declared
and compensated, never claimed. Nothing is dropped silently:
every census feature is inside the version, deferred with a
reason, or declared impossible. No measured final completion
percentage exists for the 256; progress claims must name their
evidence, not a guessed share.

## Alternatives considered

The alternatives below are the release shapes assessed against
those constraints; the record does not claim each was formally
debated.

1. **Staged releases: ship a core first, add features in later
   versions** — rejected: the owner decision of 2026-12-23 is
   explicitly one complete version with no separate release
   stages, and a partial first release would present an
   unfinished team system as the product.
2. **Core-only version, census treated as a wish list** —
   rejected: the census is the scope contract; treating 239
   buildable features as optional would silently drop scope the
   decision already counted in.
3. **All 279 features, including the 21 deferred and 2
   impossible** — rejected: the deferred 21 need a hosted
   server, provider cost, or another party's agreement, which
   breaks the download model and zero operating cost recorded
   in ADR-0003, and the 2 impossible cannot be claimed honestly
   at all.
4. **Complete version defined by a date instead of a feature
   set** — rejected: no deadline governs this project; a date
   would force either a partial ship or a false completeness
   claim when the date arrives.
5. **One complete downloadable version of 256 of 279 features,
   21 deferred with stated reasons, 2 declared impossible and
   compensated, shipped once with no staged releases** — chosen.

## Decision

Majlis ships as one complete downloadable version containing
256 of the 279 census features (239 buildable plus 17 hard
features needing no hosted server or studio operating cost),
with 21 hard features deferred for stated reasons and 2 declared
impossible and compensated, and there are no staged or partial
releases before it (owner: Nero, 2026-12-23).

## Consequences

Easier:

- Scope is a closed contract: any feature question is answered
  by the census partition (inside, deferred with reason, or
  declared impossible), not reopened per conversation.
- The first release is the whole team system at once, so
  onboarding, documentation, and the 14 launch locales are
  written against the real product, not a moving subset.
- Deferred features return only by a new owner decision, so
  hosted-cost shapes cannot creep in as small additions.

Harder:

- Nothing ships until the complete version is ready: there is
  no early partial release to collect users or feedback, so
  verification weight sits entirely on pre-release evidence —
  build, tests, screenshots, and device checks.
- The surface is large: 256 features across 20 categories must
  stay coherent (Simple default, Pro depth) rather than merely
  present, and breadth can crowd the screen if depth is not
  progressively disclosed.
- The census can age: competitor features move, so the 279
  denominator and the deferred reasons need re-checking at the
  staleness trigger, not assumed current at launch.
- Progress reporting is constrained: with no staged releases
  and no measured final percentage, status must be stated as
  landed evidence per surface, never as an invented share of
  the 256.

Watched (evidence that would reopen this record):

- First public release: does the shipped version actually
  contain the 256, with the 21 deferred and 2 impossible
  stated where users can see them?
- Any proposal for a partial ship, beta stage, or split launch:
  that is a new owner decision and supersedes this record
  rather than quietly redefining "complete".
- Census change: a new market census that moves the 279
  denominator, or evidence that a deferred feature no longer
  needs hosted cost, reopens the partition — by superseding
  record, not by editing the numbers in place.
- Device evidence: completeness on paper is not completeness on
  a phone; the version is not done until the surfaces are
  verified on real devices.

Whether this record discipline changes outcomes in practice is
NOT TESTED until the watch items above are revisited against it.
The complete version itself, its 256-feature completeness, and
on-device behaviour are also NOT TESTED.
