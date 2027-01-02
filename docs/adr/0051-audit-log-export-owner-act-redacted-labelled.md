# ADR-0051: Audit log export in the complete version — the owner exports a named, redacted copy of the audit history, partial labelled partial, governing design not yet demonstrated

- Status: accepted (governing)
- Decision date: 2026-12-23 (the app vision of that
  day puts all 239 buildable features of the 279-feature
  census inside the one complete version, 256 of 279;
  audit log export is one of the buildable 239)
- Record written: 2027-01-01 (fifty-first record
  under the `architecture_decision_records` rule in
  CONTRIBUTING.md; written retrospectively for an
  already-made decision, reconstructed from
  docs/APP-VISION.md and docs/FEATURE-CENSUS.md feature
  235 audit log export — buildable for personal use,
  missing at the reference application, reference only
  and not adopted — not from memory alone, and it does
  not claim a formal debate took place. Before writing,
  every prior record body, ADR-0001 to ADR-0050, was
  searched in English and Arabic for this decision: no
  prior record governs audit log export in brief —
  ADR-0046, ADR-0047, ADR-0048, ADR-0049, and ADR-0050
  each mention census feature 235 only as out of scope,
  a separate feature
  — so this is not an elaboration and creates no
  second governing copy)
- Owner: Nero (DreamScape Studio)
- Scope: audit log export inside Majlis — one export
  surface by which the owner takes a copy of the audit
  history (per-tool actions and their permission,
  ADR-0024, and the configuration change log,
  ADR-0050) out of the app as a file the owner holds.
  Out of scope: production monitoring alerts (census
  feature 236), the audit trail itself (ADR-0024), the
  configuration change log itself (ADR-0050), any
  hosted log service or automatic sending of the
  export anywhere, and any permission, approval, or
  standing change from an export. Overlap declared,
  eight co-governing fragments enumerated for re-check
  on supersession: ADR-0024 per-tool permissions and
  audit — the export carries the audit trail as
  recorded, exporting is itself a permitted, audited
  action, and an export grants no permission by
  itself; ADR-0050 configuration change log — exported
  entries keep their failed-or-rejected labelling and
  secret redaction exactly as recorded, never cleaned
  up for export; ADR-0015 evidence before done — an
  export is evidence of what the log held for the
  named range, never proof nothing happened outside
  that range or outside the log's coverage, and a
  partial export is labelled partial with its range
  named, never shown as the whole history; ADR-0019
  local-first — the log lives on the user's device,
  the export is a copy the owner takes by their own
  explicit act, and nothing is sent to a hosted
  service by the app; ADR-0020 shared and private
  knowledge — private material stays private, secret
  and credential values are never in the export, only
  the fact of their change as recorded; ADR-0027 data
  stays light — a large export is a file the owner
  holds or moves through their own storage, never
  pushed through the relay; ADR-0028 one home — one
  export surface, the history is not also governed
  from a second screen; ADR-0005 Simple and Pro —
  Simple exports the plain recent history, range and
  format choices are Pro, and neither hides a failed,
  rejected, or unrecorded entry.
- Staleness trigger: re-check this record at the first
  audit log export made, at the first export covering
  a secret or credential change, at the first partial
  or range-limited export, at the first proposal to
  send an export anywhere automatically or to a hosted
  service, or at any proposal to edit entries before
  or during export — whichever comes first.
- Supersedes: none. Superseded by: none.

## Context

The vision's complete version includes every buildable
census feature, and the census marks feature 235,
audit log export, buildable for personal use and
missing at the reference application. The census names
hosted and reference export products as reference only,
not adopted, and no competitor export design, format,
or dashboard design is taken from them (ADR-0018). The
neighbouring records answer different questions: the
audit trail (ADR-0024) records tool actions and their
permission, and the configuration change log
(ADR-0050) records setting changes old to new. Neither
answers "how does the owner take this history out of
the app, whole or in a named part, without it being
cleaned up or sent anywhere by itself" — that export
is this record's, and the neighbours named in the
header expressly left it undecided.

The tree today does not demonstrate this. Measured
2027-01-01: 66 Dart files in tree/app/lib carry no
audit-log-export code and no working export surface —
only generic `audit_log` and `exports` screen specs
declared in the activity catalog, with no export
behind them. This is
governing design, not demonstrated behaviour, and
product text must not claim audit log export until an
exported file is shown in evidence.

Limits declared, not discovered later. The export
happens only by the owner's explicit act: the app
never sends the history anywhere by itself, and no
hosted service receives it (ADR-0019). What is
exported is the history as recorded — failed and
rejected entries keep their labelling, and secret and
credential values stay redacted exactly as recorded,
never restored for export (ADR-0050, ADR-0020). A
partial or range-limited export names its range and
is labelled partial, never shown as the whole history,
and a period or surface the log never covered is
labelled not recorded, never shown as empty or
unchanged (ADR-0015). And the export is a copy, not
authority: it grants no permission, approves nothing,
and changes no budget or standing by itself
(ADR-0024).

Design still owed, none invented here: the export
file format, range and filter choices, integrity
checking of the exported copy, the redaction list
carried into export, how a large export is split or
compressed, who besides the owner may export, and
what Simple exports versus Pro.

## Alternatives considered

The alternatives below are shapes assessed against
those constraints; the record does not claim each was
formally debated.

1. **No export, history readable only inside the
   app** — rejected: the complete version includes
   every buildable feature, and the owner must be able
   to hold their own history outside one app.
2. **Automatic sending of the audit history to a
   hosted log service** — rejected: local-first; the
   history leaves the device only by the owner's
   explicit act, never by the app itself (ADR-0019).
3. **Export cleaned up for presentation, failed or
   rejected entries dropped** — rejected: an export
   that hides failures records a history that never
   stood (ADR-0015, ADR-0050).
4. **Full secret and credential values restored into
   the export for completeness** — rejected: the
   export records that a secret changed, never the
   secret (ADR-0020).
5. **Audit log export by the owner's explicit act:
   named range, redacted as recorded, partial labelled
   partial** — chosen.

## Decision

Majlis carries audit log export in the complete
version as one export surface inside the download,
Simple exporting the plain recent history and range
and format choices in Pro — with the recorded limits,
that the export happens only by the owner's explicit
act and the app never sends the history anywhere by
itself or to a hosted service, that what is exported
is the history as recorded with failed and rejected
entries keeping their labelling, that secret and
credential values are never in the export and only
the fact of their change as recorded, that a partial
or range-limited export names its range and is
labelled partial and never shown as the whole history,
that a period or surface the log never covered is
labelled not recorded and never shown as empty or
unchanged, that an export grants no permission,
approves nothing, and changes no budget or standing,
that this is governing design not yet demonstrated in
the tree (66 Dart files, no audit-log-export code),
and that no audit-log-export claim may appear in
product text until an exported file is shown in
evidence (owner: Nero, 2026-12-23).

## Consequences

Easier:

- The owner can hold, archive, or hand over their own
  audit history instead of it living in one app only.
- A named-range export makes a specific incident
  reviewable without exporting everything.
- Redaction as recorded keeps the copy safe to hold
  without turning it into a secret store (ADR-0020).

Harder:

- Coverage must be honest: an uncovered period is
  labelled not recorded, or the export overclaims.
- The exported copy can drift from the live log, so
  its range and moment must travel with it.
- Private material needs the shared/private boundary
  kept in what the export contains.

Watched (evidence that would reopen this record):

- First export made: owner's explicit act, or sent
  anywhere by the app itself?
- First secret change exported: fact recorded with
  value redacted, or value in the file?
- First partial export: range named and labelled
  partial, or shown as the whole history?
- First uncovered period: labelled not recorded, or
  shown as empty?
- First proposal to clean up entries for export:
  refused under this record, or quietly applied?
- First audit-log-export claim in product text:
  exported-file evidence behind it, or ahead of it?

Exporting, redaction in export, partial labelling,
and range naming are NOT TESTED until an export is
made and its file shown. Device behaviour is
NOT TESTED.
