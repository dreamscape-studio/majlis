# ADR-0070: Terminal client in the complete version — same Majlis from the command line, never a second weaker Majlis, governing design not yet demonstrated

- Status: accepted (governing)
- Decision date: 2026-12-23 (the app vision of that
  day puts all 239 buildable features of the 279-feature
  census inside the one complete version, 256 of 279;
  a terminal client is one of the buildable 239. Its
  census neighbour, feature 265 watch and widgets, is
  hard and deferred outside the 256; feature 266
  cross-device read state sync is a separate buildable
  feature not decided here)
- Record written: 2027-01-01 (seventieth record
  under the `architecture_decision_records` rule in
  CONTRIBUTING.md; written retrospectively for an
  already-made decision, reconstructed from
  docs/APP-VISION.md and docs/FEATURE-CENSUS.md
  feature 264 terminal client — buildable for personal
  use, missing at the reference application, reference
  only and not adopted — not from memory alone, and
  it does not claim a formal debate took place. Before
  writing, every prior record body, ADR-0001 to
  ADR-0069, was searched in English and Arabic for
  this decision: "terminal" and its Arabic equivalent
  appear only in ADR-0069 naming this feature separate
  and out of its PWA scope, and no earlier record
  governs a command-line surface in brief — so this
  is not an elaboration and no second governing copy
  is created)
- Owner: Nero (DreamScape Studio)
- Scope: a terminal client for Majlis in the complete
  version — reading rooms, sending messages, seeing
  team and task state, and answering approvals from
  the command line, against the user's own local data
  and optional relay (ADR-0003), from the one codebase
  (ADR-0009). Out of scope: a general shell or
  arbitrary command execution for agents, the full web
  app (ADR-0068), the PWA (ADR-0069), desktop apps
  (ADR-0043), and watch and widgets (feature 265,
  deferred hard). Overlap declared, seven co-governing
  fragments enumerated for re-check on supersession:
  ADR-0009 one codebase — the terminal client is a
  surface of the same Majlis, never a fork; ADR-0019
  local-first — it reads and writes the user's own
  data, offline behaviour labelled; ADR-0005 Simple
  and Pro — plain state in the terminal exactly as in
  the app, safety and approvals never hidden behind
  flags; ADR-0010 decision inbox — approvals answered
  in the terminal carry the same evidence and are
  never fake-resolved; ADR-0024 per-tool permissions —
  a terminal command grants no permission by itself,
  every action permitted and audited; ADR-0061
  encrypted keys at rest — no secret printed to the
  terminal, logs, or shell history; ADR-0028 one home
  — one Majlis behind every surface, no second feature
  set in the terminal.
- Staleness trigger: re-check this record at the
  first terminal build shown working, the first
  approval answered from the terminal, the first
  secret-handling claim, or the first product-text
  claim about the terminal client — whichever comes
  first.
- Supersedes: none. Superseded by: none.

## Context

The census marks feature 264, terminal client,
buildable for personal use and missing at the
reference application; the reference terminal examples
are reference only, not adopted, and no competitor
terminal design is taken from them (ADR-0018). A
terminal is where a developer-owner already lives, and
a team that can be read, answered, and approved from
there is reachable without opening the app — but the
terminal must never become a weaker second Majlis
where approvals lose their evidence, permissions are
bypassed by flags, or secrets leak into scrollback
and shell history (ADR-0010, ADR-0024, ADR-0061).

The tree today does not demonstrate this, and the
limit is stated plainly. Measured 2027-01-01: 66 Dart
files in tree/app/lib, and no terminal client, command
parser, or stdin/stdout surface among them. This is
governing design, not demonstrated behaviour, and
product text must not claim a terminal client until
one is shown reading a real room and answering a real
approval.

Limits declared, not discovered later. The terminal
client is never a general shell: it runs Majlis
commands only, and an agent gains no arbitrary command
execution through it (ADR-0024). What the terminal
cannot show — images, rich cards, canvas — is labelled
plainly with a pointer to the app, never silently
dropped (ADR-0005). Offline and stale state is
labelled with its age (ADR-0019). Secrets are never
echoed, logged, or left in shell history (ADR-0061).

Design still owed, none invented here: the command
set and naming, how approval evidence renders in
plain text, notification behaviour in a terminal, and
how the client authenticates to the local data store.

## Alternatives considered

The alternatives below are shapes assessed against
those constraints; the record does not claim each was
formally debated.

1. **No terminal client, app only** — rejected: the
   census feature is the terminal surface itself, and
   the owner-developer workflow is a named audience.
2. **Read-only terminal, approvals in app only** —
   rejected: a half surface that forces app-switching
   at the exact moment of decision, against ADR-0010.
3. **General shell with Majlis commands inside** —
   rejected: arbitrary execution through the team
   surface breaks ADR-0024 permissions.
4. **Terminal client of the same Majlis, evidence and
   permissions intact, limits labelled** — chosen.

## Decision

Majlis carries a terminal client in the complete
version — with the recorded limits, that it is the
same Majlis from the one codebase and never a second
weaker copy, that approvals answered there carry the
same evidence and are never fake-resolved, that a
terminal command grants no permission by itself and
every action is permitted and audited, that it is
never a general shell or arbitrary execution route
for agents, that what it cannot show is labelled with
a pointer to the app, that secrets are never echoed
or left in shell history, that Simple plain state
holds exactly as in the app, that this is governing
design not yet demonstrated (66 Dart files, no
terminal surface), and that no terminal claim may
appear in product text until a client is shown
reading a real room and answering a real approval
(owner: Nero, 2026-12-23).

## Consequences

Easier:

- The team is reachable from where the owner already
  works, without opening the app.
- Plain-text state is scriptable and auditable by the
  owner on their own machine.

Harder:

- Approval evidence must render honestly in plain
  text without losing what the decision rests on.
- Secret handling in scrollback and shell history
  must be designed, not assumed.

Watched (evidence that would reopen this record):

- First terminal approval: same evidence, or a bare
  yes/no creeping in?
- First rich message met: labelled with a pointer,
  or silently dropped?
- First product-text terminal claim: shown working,
  or ahead of evidence?

Terminal reading, sending, approval answering, and
secret handling are NOT TESTED until shown working.
Device behaviour is NOT TESTED.
