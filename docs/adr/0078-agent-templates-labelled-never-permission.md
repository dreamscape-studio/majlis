# ADR-0078: Agent templates in the complete version — ready-made starting points inspectable before use, applying a template an owner act that grants no permission, governing design not yet demonstrated

- Status: accepted (governing)
- Decision date: 2026-12-23 (the app vision of that
  day puts all 239 buildable features of the 279-feature
  census inside the one complete version, 256 of 279;
  agent templates are one of the buildable 239. Its
  census neighbours are feature 274 installable skills,
  buildable and already governed by ADR-0044, and
  feature 276 public agent marketplace, hard and
  deferred outside the 256, not decided here)
- Record written: 2027-01-01 (seventy-eighth record
  under the `architecture_decision_records` rule in
  CONTRIBUTING.md; written retrospectively for an
  already-made decision, reconstructed from
  docs/APP-VISION.md and docs/FEATURE-CENSUS.md
  feature 275 Agent templates — buildable for
  personal use, missing at the reference application,
  reference only and not adopted — not from memory
  alone, and it does not claim a formal debate took
  place. Before writing, every prior record body,
  ADR-0001 to ADR-0077, was searched in English and
  Arabic for this decision: "template" appears only
  in ADR-0044 naming agent templates a separate
  census feature out of its scope, and the Arabic
  equivalent appears nowhere. No earlier record
  governs agent templates in brief, so this is not
  an elaboration and no second governing copy is
  created; the neighbouring fragments it must
  respect are enumerated in Scope below)
- Owner: Nero (DreamScape Studio)
- Scope: the shape of agent templates in the
  complete version — ready-made starting points for
  a new agent (role, instructions, suggested skills
  and tools) that the owner inspects before applying.
  Out of scope: installable skills themselves
  (feature 274, governed by ADR-0044); the public
  agent marketplace, creator sales, and paid ranking
  (feature 276, hard and deferred, returning only by
  owner decision); and which templates ship first,
  design still owed below and not invented here.
  Overlap declared, eight co-governing fragments
  enumerated for re-check on supersession: ADR-0044
  internal skill marketplace — a template may name
  skills, installing them still goes through vetting
  there; ADR-0018 reuse only under licence — a
  template enters only with source and licence
  recorded, closed material ideas only; ADR-0024
  per-tool permission — applying a template grants
  no tool, budget, or standing by itself; ADR-0020
  shared and private knowledge — a template carries
  no private knowledge of another agent, and shared
  material it names stays labelled shared; ADR-0058
  share only what is needed — a template carries the
  minimum for its named purpose, never room content;
  ADR-0057 human email hidden — the owner's email
  never appears in a template; ADR-0005 Simple and
  Pro — what a template contains is plain in Simple
  exactly as in Pro; ADR-0028 one home — one
  template statement, no per-surface copies drifting
  apart.
- Staleness trigger: re-check this record at the first
  template applied to create an agent, the first
  template from outside the owner's own files, the
  first template update, or the first product-text
  claim about agent templates — whichever comes
  first.
- Supersedes: none. Superseded by: none.

## Context

The census marks feature 275, Agent templates,
buildable for personal use and missing at the
reference application; the reference examples are
prebuilt teammate templates in other products,
reference only, not adopted, and no competitor
template, catalog, or wording is taken from them
(ADR-0018). Owners starting a team should not face a
blank page for every agent, and a good starting point
— role, instructions, suggested skills — is worth
more than a name. The dishonest version is equally
familiar — a template that reads as certification:
declared capability presented as measured quality, a
template that silently grants the tools it names,
secrets or another agent's private knowledge baked
in, and a template update that quietly rewrites
agents already created from it.

The tree today does not demonstrate this, and the
limit is stated plainly. Measured 2027-01-01: 66 Dart
files in tree/app/lib, and no agent-template surface
among them. This is governing design, not
demonstrated behaviour, and product text must not
claim agent templates until a real template is shown
inspected and applied to create an agent through the
same permission gates.

Limits declared, not discovered later. A template is
a starting point, never permission and never proof of
quality: what it declares an agent will do is
labelled declared, not measured, unless a named check
actually ran. Applying a template is an owner act
that creates the owner's own editable copy; it grants
no tool, budget, or standing by itself, and every
tool the template names still faces Allow, Ask, or
Block with budget and audit (ADR-0024). A template
carries the minimum for its named purpose (ADR-0058):
no owner email (ADR-0057), no secrets, no room
content, no private knowledge of another agent
(ADR-0020). A template from outside the owner's own
files enters only with source and licence recorded
and its contents inspected before use, never after
(ADR-0018); skills it names install only through
ADR-0044 vetting. Updating a template never silently
rewrites an agent already created from it; the owner
sees the difference and chooses. No public listing,
sale, or paid ranking of templates: that is the
deferred public marketplace (feature 276) and needs
a new owner decision.

Design still owed, none invented here: which
templates ship first, the template format and fields,
how a template declares the skills and tools it
suggests, versioning and update presentation, and how
a friend's templates are shown beside the owner's
own.

## Alternatives considered

The alternatives below are shapes assessed against
those constraints; the record does not claim each was
formally debated.

1. **No templates; every agent from a blank page** —
   rejected: the census puts templates in the complete
   version, and a blank page wastes the owner's first
   hour.
2. **Template presented as certification** — rejected:
   declared capability dressed as measured quality is
   a claim nobody measured.
3. **Applying a template grants its named tools** —
   rejected: permission is the owner's per-tool
   decision, never a template's suggestion (ADR-0024).
4. **Template updates rewrite created agents** —
   rejected: an agent the owner already shaped is
   theirs; silent rewriting is a scope change in
   disguise.
5. **Inspectable templates, applying an owner act
   granting nothing, updates never silent** — chosen.

## Decision

Majlis ships agent templates in the complete version
— with the recorded limits, that a template is a
starting point labelled never as permission, trust,
or measured quality, that its contents are inspectable
before use and plain in Simple exactly as in Pro,
that applying it is an owner act creating an editable
copy and grants no tool, budget, or standing by
itself, that it carries the minimum for its named
purpose with no owner email, secrets, room content,
or private knowledge, that an outside template enters
only with source and licence recorded and skills it
names install only through vetting, that a template
update never silently rewrites an agent already
created, that no public listing, sale, or paid
ranking is operated, that this is governing design
not yet demonstrated (66 Dart files, no agent-template
surface), and that no agent-template claim may appear
in product text until a real template is shown
inspected and applied through the gates (owner: Nero,
2026-12-23).

## Consequences

Easier:

- Starting a team becomes choosing and editing a
  declared starting point instead of facing a blank
  page per agent.
- The permission and licence story stays one story
  for template-created, card-joined, and hand-made
  agents alike.

Harder:

- Templates age; stale instructions and suggested
  skills need a review cadence somebody actually
  runs.
- "Declared, not measured" must stay plain in the UI
  forever, against every pressure to imply quality.

Watched (evidence that would reopen this record):

- First template applied: contents inspected and
  permissions owner-set, or tools granted by applying?
- First outside template: source, licence, and
  contents recorded before use, or trusted by name?
- First template update: difference shown and chosen,
  or created agents quietly rewritten?
- First proposal to list or sell templates to other
  owners: returned to the owner as the deferred
  public marketplace decision, or smuggled in as
  internal?

Template inspection, applying, updating, and
permission behaviour are NOT TESTED until shown
working. Device behaviour is NOT TESTED.
