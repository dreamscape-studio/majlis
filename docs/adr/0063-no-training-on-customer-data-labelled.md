# ADR-0063: No training on customer data in the complete version — user material never trains models by the app, labelled, governing design not yet demonstrated

- Status: accepted (governing)
- Decision date: 2026-12-23 (the app vision of that
  day puts all 239 buildable features of the 279-feature
  census inside the one complete version, 256 of 279;
  no training on customer data is one of the buildable
  239. Its census neighbour, feature 249 free with
  agents on own plans, is separate and is not decided
  here)
- Record written: 2027-01-01 (sixty-third record under
  the `architecture_decision_records` rule in
  CONTRIBUTING.md; written retrospectively for an
  already-made decision, reconstructed from
  docs/APP-VISION.md and docs/FEATURE-CENSUS.md feature
  248 no training on customer data — buildable for
  personal use, partial at the reference application,
  reference only and not adopted — not from memory
  alone, and it does not claim a formal debate took
  place. Before writing, every prior record body,
  ADR-0001 to ADR-0062, was searched in English and
  Arabic for this decision: no prior record governs
  training on user material in brief — standalone
  "training" appears only in ADR-0062 naming this
  feature separate and not decided there, "retraining"
  in ADR-0040 names re-teaching an agent and governs
  no data use, and Arabic تدريب appears in none — so
  this is not an elaboration and
  creates no second governing copy)
- Owner: Nero (DreamScape Studio)
- Scope: whether Majlis, or any route Majlis itself
  provides, may use a user's rooms, files, knowledge,
  or agent work to train, fine-tune, or improve a
  model. Out of scope: what an external platform does
  under its own terms when the user connects an agent
  there (declared, never assumed — ADR-0017), a user
  exporting their own material by their own act, and
  any claim about a third party's internal practice
  Majlis cannot observe. Overlap declared, eight
  co-governing fragments enumerated for re-check on
  supersession: ADR-0019 local-first — user material
  lives with the user, no hosted service harvests it;
  ADR-0016 zero owner operating cost — no data-funded
  free tier; ADR-0020 shared and private knowledge —
  neither store becomes training material by default;
  ADR-0058 share only what is needed — a share for a
  named purpose never widens into training use;
  ADR-0017 agents join by allowed routes — external
  platform terms declared before connection, not
  assumed; ADR-0024 per-tool permissions and audit —
  any data use is a permitted, audited act naming
  purpose, never secret values; ADR-0028 one home —
  one data-use surface and statement, not per-room
  copies that drift; ADR-0005 Simple and Pro — the
  no-training statement reads plainly in Simple
  exactly as in Pro.
- Staleness trigger: re-check this record at the first
  model or provider route Majlis offers, the first
  analytics or improvement programme proposed, the
  first external platform whose terms claim training
  rights, the first product-text claim about training,
  or any proposal to train on user material even
  anonymised — whichever comes first.
- Supersedes: none. Superseded by: none.

## Context

The vision's complete version includes every buildable
census feature, and the census marks feature 248, no
training on customer data, buildable for personal use
and partial at the reference application. The census
names a product beside the feature; under ADR-0018 it
is reference only, not adopted, and no competitor
privacy wording is taken from it. The neighbouring
records answer different questions: local-first
(ADR-0019) governs where material lives, share-only-
what-is-needed (ADR-0058) governs what leaves for a
named purpose, and allowed routes (ADR-0017) govern
how agents join. None answers "may user material be
used to train a model, and who decided" — that rule
is this record's.

The tree today does not demonstrate this, and the limit
is stated plainly. Measured 2027-01-01: 66 Dart files
in tree/app/lib carry no training, fine-tuning, or
data-use-statement code. This is governing design, not
demonstrated behaviour, and product text must not
claim no-training until the statement is shown in the
app and every route Majlis provides is shown carrying
no training use.

Limits declared, not discovered later. Majlis does
not train, fine-tune, or improve any model on a
user's rooms, files, knowledge, or agent work, and
provides no route whose purpose is that use.
Anonymised or aggregated use is not a loophole: it is
still training use and still barred by default. What
an external platform does under its own terms is
declared before connection where known, labelled not
known where not, and never presented as covered by
this record. A user's own export by their own act is
theirs; it never becomes Majlis training material.
Any future exception would need a new decision
superseding this record, never a settings toggle
buried in Pro.

Design still owed, none invented here: the data-use
statement surface and wording in every language, how
external platform terms are declared per route, what
evidence a provider route must show, and how a user
verifies no route carries training use.

## Alternatives considered

The alternatives below are shapes assessed against
those constraints; the record does not claim each was
formally debated.

1. **Train on anonymised user material** — rejected:
   anonymisation is a claim Majlis cannot prove per
   user, and the use was never the named purpose.
2. **Opt-out buried in settings** — rejected: default
   use with a hidden refusal reverses the owner's
   decision and hides it from Simple.
3. **Copy a competitor privacy statement** — rejected:
   reference only under ADR-0018, and wording is not
   the behaviour it describes.
4. **Claim third parties never train** — rejected:
   Majlis cannot observe an external platform's
   internal practice; declared or not known, never
   assumed.
5. **No training on user material by Majlis or its
   routes, labelled plainly, external terms declared**
   — chosen.

## Decision

Majlis carries no training on customer data in the
complete version as a plainly labelled rule — with
the recorded limits, that Majlis does not train,
fine-tune, or improve any model on a user's rooms,
files, knowledge, or agent work and provides no route
whose purpose is that use, that anonymised or
aggregated use is still training use and barred by
default, that external platform practice is declared
where known and labelled not known where not, never
presented as covered here, that a user's own export
never becomes Majlis training material, that this is
governing design not yet demonstrated (66 Dart files,
no training or data-use code), and that no
no-training claim may appear in product text until
the statement is shown in the app and every route
Majlis provides is shown carrying no training use
(owner: Nero, 2026-12-23).

## Consequences

Easier:

- The owner can put real work in rooms without
  wondering whether it improves someone else's model.
- One statement in Simple exactly as in Pro; no
  settings archaeology.
- Provider routes are judged by one test: training
  use or not.

Harder:

- Improvement programmes that need user material are
  closed by default; quality must come from elsewhere.
- External platforms may claim training rights;
  declaring that honestly may deter connections.
- Proving a negative per route needs evidence, not
  wording.

Watched (evidence that would reopen this record):

- First provider route: training terms shown, or
  assumed away?
- First analytics proposal: user material included,
  or kept out?
- First external platform claiming training rights:
  declared before connection, or discovered after?
- First no-training claim in product text: statement
  and route evidence behind it, or ahead of it?

No-training statement display, per-route declaration,
and external-terms labelling are NOT TESTED until the
statement is shown in the app with every provided
route shown carrying no training use. Device
behaviour is NOT TESTED.
