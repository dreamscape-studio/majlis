# ADR-0028: One home per capability — no duplicate functions, no crowded screens, one screen for one primary action

- Status: accepted (governing)
- Decision date: 2026-12-23 (the app vision of that day
  states the interface layer in one breath: simple by
  default, one screen for one primary action, no crowding
  and no duplicated functions, and one home for every
  capability; its quality criteria repeat it — one home
  per capability, no duplicated functions, and no stuffed
  app, with no crowded or primitive screens. The project
  plan of the same day repeats it as a definition of done
  and as a quality gate: no crowded screen is accepted,
  no duplicated functions, one home per capability)
- Record written: 2027-01-01 (twenty-eighth record under
  the `architecture_decision_records` rule in
  CONTRIBUTING.md; written retrospectively for an
  already-made decision, so the context below is
  reconstructed from project records —
  docs/APP-VISION.md and docs/PROJECT-PLAN.md — not from
  memory alone, and it does not claim a formal debate
  took place)
- Owner: Nero (DreamScape Studio)
- Scope: where every capability lives in the interface
  and how much a screen may carry — each capability has
  exactly one home, the place a user goes to use it and
  the place its behaviour is maintained; no function is
  duplicated in a second home; no screen is crowded or
  stuffed; and one screen serves one primary action, with
  everything else subordinate, disclosed on request, or
  in its own home. Out of scope: which capabilities exist
  (the feature census and ADR-0004), the Simple/Pro split
  itself (ADR-0005), the visual identity and its tokens
  (ADR-0011), code structure and language per layer
  (ADR-0009), and where team data and knowledge live
  (ADR-0019 and ADR-0020). Overlap declared: ADR-0005
  already governs crowding from the disclosure side —
  showing everything at once crowds the screen, so depth
  waits behind Pro; ADR-0009 already forbids a function
  duplicated in two languages, with one owner per file,
  which is this rule at the code layer; ADR-0011 already
  makes design tokens the single source every screen
  reads, which is one home for visual values; and
  ADR-0014 already gives approvals exactly one home and
  one decider, which is this rule applied to approvals;
  and ADR-0010 already gives approvals their one
  presented home, the decision inbox, which is this
  rule applied to where approvals wait.
  Those five are co-governing fragments, enumerated here
  so that superseding any of them re-checks this record
  too, and superseding this record re-checks all five —
  the one-home principle applied to the records
  themselves. This record is the governing home for
  one-home-per-capability itself — what counts as a home,
  what counts as duplication, and how much one screen may
  carry — and nothing in the fragments contradicts it.
- Staleness trigger: re-check this record at the first
  capability reachable as a full duplicate in two homes,
  at the first screen accepted with two competing primary
  actions or judged crowded in review, at the first
  function maintained in two places because its home was
  unclear, at the first shortcut or deep link that grows
  into a second governing copy instead of pointing at the
  home, or at the first capability with no findable home
  a user can name — whichever comes first.
- Supersedes: none. Superseded by: none.

## Context

The vision states the rule twice. In its architecture
layers, the user interface is simple by default, one
screen for one primary action, with no crowding and no
duplicated functions, and one home for every capability.
In its quality criteria it repeats: professional
interactive interfaces with no crowded or primitive
screens, simple by default with professional depth on
request, and one home per capability with no duplicated
functions and no stuffed app. The project plan carries
the same rule into execution: the interface block's
definition of done is simple by default and professional
depth on request, one screen for one primary action,
one home per capability, with screenshots in Arabic and
English, dark mode, and large type reviewed by a
non-executor designer, and no crowded screen accepted;
and its quality gates repeat no crowded screen, no
duplicated functions, one home per capability.

The reason is the size of the complete version. A team
app carrying hundreds of features in one version
(ADR-0004) becomes unusable in exactly two ways: every
screen tries to show everything, or the same function
grows in several places and the copies drift until users
cannot tell which one governs. One home per capability
is the counter-rule for both. The user learns one place
per capability and returns there; the builder maintains
one place per capability and fixes it once; and a screen
with one primary action can be judged at a glance —
what it is for, whether it is crowded, and whether
anything on it belongs somewhere else.

The limits are declared, not discovered later. One home
does not mean one entry point: a shortcut, a search
result, a notification, or a deep link may point at the
home, but it must not become a second governing copy
with its own behaviour. One primary action does not
mean one button: subordinate actions, safety actions,
and help remain reachable (ADR-0005), they simply do not
compete with the primary action. And as of this record
the shipped tree embodies the rule only in part: the
design layer carries a component described as the one
primary action per screen, gold and surfaced, and
features are organised by capability directory, though
not yet strictly one directory per capability — the
decision inbox still lives inside the design directory,
but searching `tree/app/lib` and its tests finds no
one-home audit, registry, or gate that proves no
capability is duplicated across screens or that no
screen carries two primary actions — so the rule below
is governing design with a component-level embodiment,
not demonstrated behaviour across the whole interface.

## Alternatives considered

The alternatives below are the shapes assessed against
those constraints; the record does not claim each was
formally debated.

1. **Duplicate each function wherever users might look
   for it** — rejected: every copy is a second behaviour
   to maintain, copies drift, and the user can no longer
   tell which place governs; the vision forbids
   duplicated functions outright, and a pointer to the
   home serves findability without a second copy.
2. **One crowded dashboard screen carrying every
   capability** — rejected: hundreds of features on one
   surface is the stuffed app the quality criteria
   forbid, it crowds out the primary action, and it
   inverts the simple default ADR-0005 governs.
3. **Let each screen decide its own scope as it is
   built** — rejected: without a governing home rule,
   scope is decided by whoever builds first, overlap is
   discovered by users, and no review can reject a
   crowded screen against a rule that was never stated;
   the plan's gate — no crowded screen accepted — needs
   this record behind it.
4. **One home per capability, but screens may carry
   several equal primary actions** — rejected: equal
   primaries compete, the screen's purpose stops being
   readable at a glance, and crowding returns through
   the front door; subordinate and safety actions stay
   reachable without competing.
5. **One home per capability, no duplicate functions, no
   crowded screens, and one screen for one primary
   action, with pointers allowed and second governing
   copies forbidden** — chosen.

## Decision

Every Majlis capability has exactly one home — the one
place a user goes to use it and the one place its
behaviour is maintained — no function is duplicated in
a second home, no screen is crowded or stuffed, and one
screen serves one primary action with everything else
subordinate, disclosed on request, or in its own home —
with the recorded limits, that a shortcut, search
result, notification, or deep link may point at the
home but must never become a second governing copy with
its own behaviour, that subordinate, safety, and help
actions remain reachable without competing with the
primary action, that the Simple/Pro split, the design
tokens, the code-layer duplication ban, and the one
home for approvals remain governed by ADR-0005,
ADR-0011, ADR-0009, ADR-0014, and ADR-0010 as
co-governing
fragments re-checked whenever any of them or this
record is superseded, and that the shipped tree today
embodies the rule only in a one-primary-action design
component and capability directories, with no
one-home audit or gate, so this behaviour is governing
design and not demonstrated behaviour across the whole
interface, stated wherever interface completeness is
described
(owner: Nero, 2026-12-23).

## Consequences

Easier:

- A user learns one place per capability and returns
  there, and support, help, and screenshots can name
  that one home.
- A builder fixes a capability once, in its home, and
  the fix governs everywhere a pointer reaches it.
- Review can judge a screen at a glance: one primary
  action, no crowding, nothing that belongs in another
  home — the plan's screenshot gate has a rule to cite.

Harder:

- Every new capability needs a named home before it is
  built, and a capability that fits two homes forces a
  decision instead of a quiet duplicate.
- Findability must be served by pointers, search, and
  naming rather than by copies, which is design work
  that duplication would have skipped.
- The rule needs an audit or gate to be more than
  intention: a registry of homes, or a check that no
  screen carries two primary actions, does not exist in
  the tree yet.

Watched (evidence that would reopen this record):

- First duplicated capability: pointer to the home, or
  a second governing copy?
- First crowded screen in review: rejected against this
  record, or accepted because no home rule was cited?
- First screen with two primary actions: one demoted to
  subordinate, or both kept competing?
- First shortcut or deep link: still pointing at the
  home, or grown its own behaviour?
- First capability a user cannot find: home renamed or
  pointer added, or function duplicated to be found?

Whether one home per capability keeps a complete-version
interface findable and uncrowded in practice, whether
pointers serve findability as well as copies would, and
whether an audit can prove no duplication across all
screens is NOT TESTED until a home registry or audit
exists in the tree and runs over the whole interface.
Device behaviour is NOT TESTED.
