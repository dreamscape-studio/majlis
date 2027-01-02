# ADR-0044: Internal skill marketplace and installable skills in the complete version — skills vetted before install, licence recorded, never a public marketplace, governing design not yet demonstrated

- Status: accepted (governing)
- Decision date: 2026-12-23 (the app vision of that day
  lists an internal skill marketplace with wide official
  integrations in the core of the one complete version,
  256 of 279; the same vision defers the public agent
  marketplace, creator sales, and creator revenue as
  hard features needing operation, review, and payment)
- Record written: 2027-01-01 (forty-fourth record under
  the `architecture_decision_records` rule in
  CONTRIBUTING.md; written retrospectively for an
  already-made decision, reconstructed from
  docs/APP-VISION.md, docs/PROJECT-PLAN.md, and
  docs/FEATURE-CENSUS.md feature 274 installable skills
  — buildable for personal use, missing at the reference
  application, reference only and not adopted — and
  feature 276 public agent marketplace — hard, deferred,
  reference only and not adopted — not from memory
  alone, and it does not claim a formal debate took
  place. Before writing, every prior record body,
  ADR-0001 to ADR-0043, was searched for this decision:
  no prior record governs a skill marketplace or
  installable skills in brief, so this is not an
  elaboration and creates no second governing copy)
- Owner: Nero (DreamScape Studio)
- Scope: the internal skill marketplace inside Majlis —
  discovering, vetting, installing, updating, and
  removing skills for the owner's own agents, with
  source and licence recorded per skill. Out of scope:
  the public agent marketplace, creator agent sales,
  and creator revenue dashboard (deferred hard
  features, returning only by owner decision), agent
  templates and discoverable agent cards (separate
  census features), and the connector catalog
  (ADR-0038). Overlap declared: ADR-0018 reuse only
  under licence — a skill enters only with its source
  and licence recorded, closed material ideas only;
  ADR-0024 per-tool permissions — installing a skill
  grants no tool permission by itself, every action
  stays Allow, Ask, or Block as the owner set;
  ADR-0020 shared and private knowledge — an installed
  skill is shared team material unless the owner marks
  it private to one agent, and the difference stays
  clear in the interface; ADR-0016 zero owner operating
  cost — the marketplace is internal to the download,
  no hosted store the owner operates, no payment rail;
  ADR-0028 one home — one marketplace surface, skills
  are not also governed from a second screen.
- Staleness trigger: re-check this record at the first
  skill installed from outside the owner's own files,
  at the first skill update mechanism, at the first
  proposal to list skills for other owners, or at any
  proposal to charge for a skill — whichever comes
  first.
- Supersedes: none. Superseded by: none.

## Context

The vision puts an internal skill marketplace in the
core of the complete version beside wide official
integrations, and in the same breath defers the public
agent marketplace with creator sales and revenue: a
public market needs operation, review, and payment,
outside the download model. The census marks feature
274, installable skills, buildable for personal use and
missing at the reference application, and feature 276,
public agent marketplace, hard. The reference
marketplaces named in the census are reference only,
not adopted, and no competitor marketplace design,
catalog, or skill is taken from them (ADR-0018).

The tree today does not demonstrate this. Measured
2027-01-01: 66 Dart files in tree/app/lib carry no
marketplace or skill-install code. This is governing
design, not demonstrated behaviour, and product text
must not claim a skill marketplace until a skill is
vetted, installed, and run under the owner's
permissions in evidence.

Limits declared, not discovered later. A skill is
instructions an agent will follow, so an unvetted skill
is an unreviewed order inside the team: vetting,
source, and licence come before install, never after.
Internal means the owner's own team: the moment skills
are listed for other owners, sold, or ranked by a
hosted service, it is the deferred public marketplace
and needs a new owner decision. Installing widens what
an agent knows how to do, never what it is allowed to
do: permissions, budgets, and audit stay ADR-0024's,
and a skill that asks for wider permission is refused
or narrowed, never silently granted. And a skill's
claimed effect is a claim: closure on a task that used
it still needs evidence (ADR-0015).

Design still owed, none invented here: skill package
format and manifest, vetting checklist and who signs
it, versioning and update trust, removal and rollback
of an installed skill, per-agent versus team-wide
install, and how a skill declares the tools it needs.

## Alternatives considered

The alternatives below are shapes assessed against
those constraints; the record does not claim each was
formally debated.

1. **No marketplace, skills as loose files the owner
   pastes in** — rejected: the vision names an internal
   marketplace in the core; loose files carry no source,
   licence, version, or vetting record (ADR-0018).
2. **Public marketplace from the start** — rejected:
   deferred by owner decision; it needs operation,
   review, and payment against zero owner operating
   cost (ADR-0016).
3. **Install grants the skill's requested permissions**
   — rejected: permission is the owner's per-tool
   decision, never a package's request (ADR-0024).
4. **Skills bundled only with the app, nothing
   installable** — rejected: census feature 274 is
   installable skills inside the complete version;
   bundled-only freezes the team's methods at release.
5. **Internal skill marketplace: vetted installable
   skills for the owner's own agents, source and
   licence recorded, permissions never widened by
   install, public market and payment deferred** —
   chosen.

## Decision

Majlis carries an internal skill marketplace in the
complete version: the owner discovers, vets, installs,
updates, and removes skills for their own agents from
one marketplace surface inside the download, every
skill entering only with source and licence recorded
and vetting signed before install, installing a skill
granting no tool permission, budget, or standing by
itself, shared-versus-private install clear in the
interface, and no hosted store, public listing, sale,
or payment rail operated by the owner — with the
recorded limits, that this is governing design not yet
demonstrated in the tree (66 Dart files, no marketplace
or skill-install code), that package format, vetting
checklist, versioning, and rollback are design still
owed, that the public agent marketplace and creator
sales stay deferred until an owner decision returns
them, and that no marketplace claim may appear in
product text until a vetted skill is installed and run
under the owner's permissions in evidence (owner:
Nero, 2026-12-23).

## Consequences

Easier:

- Team methods improve without a new app release: a
  vetted skill installs once and every agent it is
  shared with reads the same governing copy.
- Source and licence per skill keep reuse lawful and
  auditable from the first install (ADR-0018).
- Internal-only scope keeps owner operating cost at
  zero; no store, review queue, or payment rail to run
  (ADR-0016).

Harder:

- Vetting is real work per skill: instructions an agent
  follows must be read before install, not trusted by
  name or popularity.
- Versioning and rollback must be designed, or a bad
  skill update silently changes team behaviour.
- The internal/public line must be policed in product
  text and features; drift toward a public market is a
  scope change, not a small addition.

Watched (evidence that would reopen this record):

- First external skill: source, licence, and vetting
  recorded before install, or installed on trust?
- First skill update: version and rollback proven, or
  silent replacement of team behaviour?
- First skill requesting wider permission: refused or
  narrowed by the owner, or granted by install?
- First proposal to list or sell skills to other
  owners: returned to the owner as the deferred public
  marketplace decision, or smuggled in as internal?
- First marketplace claim in product text: vetted
  install-and-run evidence behind it, or ahead of it?

Internal skill marketplace, skill vetting, install,
update, rollback, and permission behaviour are NOT
TESTED until a vetted skill is installed and run under
the owner's permissions. Device behaviour is NOT
TESTED.
