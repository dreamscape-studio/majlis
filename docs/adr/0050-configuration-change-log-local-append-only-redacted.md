# ADR-0050: Configuration change log in the complete version — every setting change recorded on the user's device with who, when, and old to new, secrets never logged, governing design not yet demonstrated

- Status: accepted (governing)
- Decision date: 2026-12-23 (the app vision of that
  day puts all 239 buildable features of the 279-feature
  census inside the one complete version, 256 of 279;
  configuration change log is one of the buildable 239)
- Record written: 2027-01-01 (fiftieth record
  under the `architecture_decision_records` rule in
  CONTRIBUTING.md; written retrospectively for an
  already-made decision, reconstructed from
  docs/APP-VISION.md and docs/FEATURE-CENSUS.md feature
  234 configuration change log — buildable for
  personal use, missing at the reference application,
  reference only and not adopted — not from memory
  alone, and it does not claim a formal debate took
  place. Before writing, every prior record body,
  ADR-0001 to ADR-0049, was searched in English and
  Arabic for this decision: no prior record governs
  configuration change log in brief — ADR-0046,
  ADR-0047, ADR-0048, and ADR-0049 each mention census
  feature 234 only as out of scope, a separate
  feature — so this is not an elaboration and creates
  no second governing copy)
- Owner: Nero (DreamScape Studio)
- Scope: configuration change log inside Majlis — one
  append-only local record of setting and configuration
  changes: what changed, old value to new value, who
  changed it, when, and whether it applied, kept on the
  user's device. Out of scope: audit log export
  (census feature 235), production monitoring alerts
  (236), human annotation queues (ADR-0049),
  evaluation suites (ADR-0048), the decision inbox
  itself (ADR-0010), team-rules versioning design
  (ADR-0034), any hosted log service, and any
  automatic revert, permission, or budget change from
  an entry. Overlap declared, nine co-governing
  fragments enumerated for re-check on supersession:
  ADR-0024 per-tool permissions and audit — a
  configuration change is a permitted, audited action,
  and an entry in the log grants no permission by
  itself; ADR-0015 evidence before done — an entry is
  evidence a change was recorded, never proof nothing
  changed outside the log's coverage, and any period
  or setting not covered is labelled not recorded,
  never shown as unchanged; ADR-0041 reversible agent
  actions — undoing a change is a new recorded change,
  never an erasure of the entry that recorded the
  first; ADR-0034 team rules one governing copy — the
  log records that a rule or setting changed, the
  governing copy stays the rules store, and the log
  never becomes a second governing copy; ADR-0010
  decision inbox — approval of a change lives in the
  inbox, an entry approves nothing and resolves no
  decision; ADR-0019 local-first — the log lives on
  the user's device and is sent to no hosted service;
  ADR-0020 shared and private knowledge — a change to
  private configuration stays private, and secret or
  credential values are never written to the log at
  all, only that the value changed; ADR-0028 one home
  — one change-log surface, entries are not also
  governed from a second screen; ADR-0005 Simple and
  Pro — Simple shows the plain recent changes, full
  history and diffs are Pro, and neither hides a
  failed or rejected change.
- Staleness trigger: re-check this record at the first
  change log shown, at the first entry written for a
  secret or credential setting, at the first revert
  made from the log, at the first proposal to export
  or send the log anywhere outside the user's device,
  or at any proposal to edit, compact away, or delete
  entries — whichever comes first.
- Supersedes: none. Superseded by: none.

## Context

The vision's complete version includes every buildable
census feature, and the census marks feature 234,
configuration change log, buildable for personal use
and missing at the reference application. The census
names a hosted change-log product as reference only,
not adopted, and no competitor log design, entry
format, or dashboard design is taken from it
(ADR-0018). The neighbouring records answer different
questions: per-tool audit (ADR-0024) records tool
actions and their permission, the decision inbox
(ADR-0010) holds approvals, and team rules (ADR-0034)
hold the one governing copy of the rules. None answers
"what setting changed, from what to what, who changed
it, and did it apply" as one readable history — that
log is this record's, and the four neighbours named in
the header expressly left it undecided.

The tree today does not demonstrate this. Measured
2027-01-01: 66 Dart files in tree/app/lib carry no
configuration-change-log code and no change-entry
store. This is governing design, not demonstrated
behaviour, and product text must not claim a
configuration change log until a recorded change is
shown in evidence.

Limits declared, not discovered later. Every entry
names who changed what, when, and old value to new
value, and a change that failed or was rejected is
recorded as failed or rejected, never shown as
applied and never silently dropped (ADR-0015,
ADR-0005). Secret and credential values are never
written to the log: the entry records that the value
changed, never the value (ADR-0020). Entries are
append-only: a correction or revert is a new entry
that names the entry it answers, and no entry is
edited or deleted as if it never stood (ADR-0041).
And the log is visibility, not authority: an entry
grants no permission, approves nothing, and changes
no budget or standing by itself (ADR-0024, ADR-0010).

Design still owed, none invented here: which settings
and configuration surfaces are covered, the old-to-new
diff format, the redaction list for secret-bearing
settings, retention and compaction that never silently
deletes, who besides the owner may read the log, the
revert mechanism, and what Simple shows versus Pro.

## Alternatives considered

The alternatives below are shapes assessed against
those constraints; the record does not claim each was
formally debated.

1. **No change log, owner remembers or searches chat
   for what changed** — rejected: the complete version
   includes every buildable feature, and memory shows
   neither old-to-new values nor failed changes.
2. **Hosted log service holding configuration history**
   — rejected: local-first; configuration history
   never leaves the user's device (ADR-0019).
3. **Log entries editable or deletable by the agent or
   owner who made the change** — rejected: a history
   its subject can rewrite records nothing; correction
   is a new entry (ADR-0015, ADR-0041).
4. **Full secret and credential values written to the
   log for completeness** — rejected: the log records
   that a secret changed, never the secret (ADR-0020).
5. **Configuration change log on the user's device:
   append-only, old to new, secrets redacted, failed
   changes labelled** — chosen.

## Decision

Majlis carries a configuration change log in the
complete version as one change-log surface inside the
download, entries kept append-only on the user's
device, Simple showing the plain recent changes and
full history and diffs in Pro — with the recorded
limits, that every entry names who changed what and
when with old value to new value, that a failed or
rejected change is recorded as failed or rejected and
never shown as applied or silently dropped, that
secret and credential values are never written to the
log and only the fact of their change is recorded,
that a correction or revert is a new entry and no
entry is edited or deleted as if it never stood, that
an entry grants no permission, approves nothing, and
changes no budget or standing, that no entry leaves
the user's device, that this is governing design not
yet demonstrated in the tree (66 Dart files, no
configuration-change-log code), and that no
configuration-change-log claim may appear in product
text until a recorded change is shown in evidence
(owner: Nero, 2026-12-23).

## Consequences

Easier:

- The owner can answer what changed, who changed it,
  and whether it applied, instead of guessing.
- Old-to-new entries make a bad change findable and
  its revert recordable as its own change.
- Redaction keeps the history readable without
  turning the log into a secret store (ADR-0020).

Harder:

- Coverage must be honest: a setting outside the log
  is labelled not recorded, or the log overclaims.
- Append-only history grows, so retention must be
  designed without silent deletion.
- Private configuration needs the shared/private
  boundary kept in what the log shows.

Watched (evidence that would reopen this record):

- First change log shown: failed changes labelled, or
  only successes?
- First secret setting changed: fact recorded with
  value redacted, or value in the entry?
- First revert: new entry naming the first, or the
  first entry erased?
- First uncovered setting: labelled not recorded, or
  shown as unchanged?
- First proposal to export the log: returned to the
  owner under feature 235, or sent silently?
- First configuration-change-log claim in product
  text: recorded-change evidence behind it, or ahead
  of it?

Change recording, redaction, failed-change labelling,
and revert-as-new-entry are NOT TESTED until a change
is recorded and its entry shown. Device behaviour is
NOT TESTED.
