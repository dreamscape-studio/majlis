# ADR-0018: Reuse only under licence; closed products are ideas only

- Status: accepted (governing)
- Decision date: 2026-12-23 (the vision and project plan of
  that day; the shipped-tree compatibility rule below was
  operationalised later, when the dual licence was decided on
  2026-12-30 — see ADR-0001)
- Record written: 2027-01-01 (eighteenth record under the
  `architecture_decision_records` rule in CONTRIBUTING.md;
  written retrospectively for an already-made decision, so the
  context below is reconstructed from project records —
  docs/APP-VISION.md, docs/PROJECT-PLAN.md, CONTRIBUTING.md,
  and tree/docs/THIRD-PARTY-LICENCES.md — not from memory
  alone, and it does not claim a formal debate took place)
- Owner: Nero (DreamScape Studio)
- Scope: what Majlis may take from work it did not write —
  libraries, code, assets, models, and the observable design
  of other products — and what must be recorded before any of
  it is adopted. Open-source work may be reused only under
  the terms of its own licence; closed products contribute
  ideas and methods only, never copied code or protected
  assets; every library or asset is recorded with its source
  and licence before adoption, in the licence register; and
  in the shipped tree only GPL/AGPL-compatible licences are
  added, anything else needing maintainer approval first.
  Out of scope: Majlis's own licence and the CLA (ADR-0001),
  by what route an outside agent joins a team (ADR-0017 —
  connecting a user's own agent is not embedding its code),
  and whether a candidate is good enough to adopt, which is
  judged on evidence separately from whether it may be taken.
- Staleness trigger: re-check this record at the first
  dependency or asset whose licence is incompatible,
  unclear, or changed upstream, at the first request to copy
  from a closed product beyond ideas and methods, at the
  first public release (when the in-app licence page must be
  generated from the lockfile and the register re-checked
  against it), or at any proposal to weaken the
  record-before-adoption rule — whichever comes first.
- Supersedes: none. Superseded by: none.

## Context

Majlis is built largely by reuse: one complete version of
256 features cannot be written from zero, and the vision
says so plainly — open-source reuse under the terms of its
licence only, and ideas only from closed products, with no
copying of code or assets. The project plan repeats the rule
in its working assumptions (open reuse under its licence
terms, ideas only from the closed) and again as a quality
gate: a licence register in which every library or asset
carries its source and licence before adoption, zero spend,
ideas and methods only from closed products with no copied
code or protected assets, and strong-obligation licences
reviewed before any reuse. The architecture layers state the
same boundary for integrations: official connection only,
with source and licence recorded before any adoption.

The rule became a register in practice. CONTRIBUTING.md
forbids adding third-party code or assets without recording
their licence in `tree/docs/THIRD-PARTY-LICENCES.md`, allows
only GPL/AGPL-compatible licences in the shipped tree, and
requires maintainer approval first for anything else. The
register itself records each addition with version, licence,
and where it is used; states that licence files in each
package are the source of truth and were read at adoption
time; separates embedded dependencies from dev-only ones,
from candidates trialled but not yet embedded, and from
design references from which no code was taken; and notes
that transitive packages keep their own licences, with the
full resolved set in the lockfile. An audit on 2026-12-27
found dev-only dependencies missing from the register and
they were recorded then — the register is maintained, not
written once.

Two distinctions carry the decision. The first is between
reuse and inspiration: code or assets under a licence that
permits the use may be taken, with its obligations honoured;
a closed product's code, assets, text, and artwork may not
be copied at all, however visible they are — only the idea
or method, reimplemented originally, may be taken. The
second is between recording and approving: a register entry
proves the licence was read and recorded before adoption; it
does not by itself prove the component is suitable, safe, or
still under the same licence upstream, and nothing in the
register is legal advice.

The limits are declared, not discovered later. A licence
compatible today can change in a later upstream version, so
the version recorded is part of the permission relied on.
Transitive dependencies arrive without a direct decision, so
the lockfile, not the register alone, is the full set that
must be re-checked before release. Ideas-only is a boundary
that judgement must police case by case: a method
reimplemented originally is inside it, a close copy of
expression is outside it, and no checker can settle that
line mechanically. And zero spend binds here too: a
component that needs payment, a card, or a trial that
converts is not adopted under this record, however good its
licence.

## Alternatives considered

The alternatives below are the shapes assessed against those
constraints; the record does not claim each was formally debated.

1. **Write everything from zero, reuse nothing** — rejected:
   one complete version at this scope cannot be built that
   way in any honest plan, and refusing licensed reuse would
   trade real capability for purity the owner never asked for.
2. **Reuse whatever is technically available, licence
   checked later or never** — rejected: a component taken
   without its licence's permission can force removal,
   relicensing, or worse after it is load-bearing; checking
   after adoption is checking when it is most expensive.
3. **Copy closed products closely where they are better** —
   rejected: visible is not licensed; copying code or
   protected assets from a closed product puts the whole
   release at risk for a shortcut, and the ideas remain
   available without the copying.
4. **Record licences in a register, but let adoption come
   first** — rejected: a register written after the fact
   records what already happened, including mistakes; the
   gate only bites if source and licence are recorded before
   adoption, while refusal is still cheap.
5. **Reuse only under licence, closed products ideas and
   methods only, source and licence recorded before
   adoption, shipped tree GPL/AGPL-compatible only with
   maintainer approval for anything else** — chosen.

## Decision

Majlis reuses other people's work only under the terms of
its licence — every library, code, asset, or model recorded
with its source, version, and licence in
`tree/docs/THIRD-PARTY-LICENCES.md` before adoption, licence
files in each package read at adoption time as the source of
truth, only GPL/AGPL-compatible licences added to the
shipped tree and anything else needing maintainer approval
first, embedded, dev-only, trialled-but-not-embedded, and
design-reference-only entries kept distinct in the register,
transitive packages recognised as keeping their own licences
with the full resolved set re-checked against the lockfile
before any public release — while closed products contribute
ideas and methods only, reimplemented originally, never
copied code or protected assets, and the recorded limits,
that a register entry is not legal advice and does not prove
a component suitable or its upstream licence unchanged, that
the version recorded is part of the permission relied on,
that the ideas-only line is policed by judgement case by
case, and that zero spend still binds adoption, stated
wherever reuse is described (owner: Nero, 2026-12-23;
shipped-tree compatibility operationalised with the dual
licence, 2026-12-30).

## Consequences

Easier:

- Adoption has an obvious intake: read the licence, record
  source, version, licence, and use, then adopt — or refuse
  while refusal is still cheap.
- The register answers the release question in one place,
  and its embedded / dev-only / trialled / reference-only
  split stops a trial or a comparator being mistaken for a
  shipped dependency.
- Closed competitors can still teach Majlis methods without
  putting the release's right to exist in question.

Harder:

- Some good components will be refused or delayed on licence
  grounds alone, and strong-obligation licences need review
  before reuse rather than a quick yes.
- The register is permanent maintenance: versions move,
  transitive sets grow, audits find omissions, and the
  pre-release lockfile re-check is owed every release.
- Ideas-only needs judgement on every close case; the
  boundary cannot be delegated to a checker.

Watched (evidence that would reopen this record):

- First dependency or asset with an incompatible, unclear,
  or upstream-changed licence: refused, replaced, or
  quietly kept?
- First request to copy from a closed product beyond ideas
  and methods: judged as a new decision superseding this
  record, never as a quiet exception?
- First public release: in-app licence page generated from
  the lockfile and register re-checked against it, or
  shipped on the register's word alone?
- Register completeness at audit: omissions found and
  recorded, as on 2026-12-27, or omissions accumulating?
- Any adoption that needs payment, a card, or a converting
  trial: refused under zero spend, or smuggled in as a
  licence-clean component?

Whether the register stays complete as the tree grows,
whether the ideas-only line holds under deadline pressure,
and whether users ever read the in-app licence page are NOT
TESTED until a public release ships with the page generated
and re-checked. Legal sufficiency of any entry is also NOT
TESTED — the register is a record, not legal advice.
