# ADR-0048: Evaluation suites and datasets in the complete version — fixed test sets run locally, results measured and shown with what they cover, never a verdict, governing design not yet demonstrated

- Status: accepted (governing)
- Decision date: 2026-12-23 (the app vision of that
  day puts all 239 buildable features of the 279-feature
  census inside the one complete version, 256 of 279;
  evaluation suites is one of the buildable 239)
- Record written: 2027-01-01 (forty-eighth record
  under the `architecture_decision_records` rule in
  CONTRIBUTING.md; written retrospectively for an
  already-made decision, reconstructed from
  docs/APP-VISION.md and docs/FEATURE-CENSUS.md feature
  229 evaluation suites and datasets — buildable for
  personal use, missing at the reference application,
  reference only and not adopted — not from memory
  alone, and it does not claim a formal debate took
  place. Before writing, every prior record body,
  ADR-0001 to ADR-0047, was searched in English and
  Arabic for this decision: no prior record governs
  evaluation suites in brief — ADR-0045, ADR-0046, and
  ADR-0047 each expressly left census feature 229 out
  of scope as a separate feature — so this is not an
  elaboration and creates no second governing copy)
- Owner: Nero (DreamScape Studio)
- Scope: fixed evaluation suites inside Majlis — named
  sets of test cases with expected outcomes, kept as
  datasets on the user's device, run against an agent
  on the owner's word, with each run's pass, fail, and
  not-run cases recorded and shown. Out of scope:
  human annotation queues (census feature 230), drift
  detection (ADR-0040), latency metrics (ADR-0047),
  weekly team metrics (ADR-0046), the live dashboard
  (ADR-0045), configuration change log (234), audit
  log export (235), any hosted evaluation service, any
  public leaderboard or ranking of agents, and any
  automatic reward, punishment, permission, or budget
  change from a score. Overlap declared: ADR-0015
  evidence before done — a suite result is measured
  evidence about the cases run, never a claim about
  work the suite did not cover, and a green suite is
  a record, not proof of general quality; ADR-0021
  numbered tasks — a suite run is owned work with a
  delivery, and the agent being evaluated never
  reviews its own run; ADR-0023 brakes and ADR-0024
  per-tool permissions — running a suite spends the
  same caps and permissions as ordinary work and
  widens neither; ADR-0019 local-first and ADR-0016
  zero owner operating cost — suites, datasets, and
  results live on the user's device and no case or
  result is sent to a hosted service; ADR-0020 shared
  and private knowledge — a suite built from private
  material stays private and is never silently shared
  with the team or another owner; ADR-0028 one home —
  one evaluation surface, suites are not also governed
  from a second screen; ADR-0005 Simple and Pro —
  Simple shows the plain result, suite depth is Pro,
  and neither hides a failure.
- Staleness trigger: re-check this record at the first
  suite run shown, at the first result compared across
  agents, at the first proposal to send cases or
  results anywhere outside the user's device, or at
  any proposal to rank, reward, or throttle an agent
  from a score — whichever comes first.
- Supersedes: none. Superseded by: none.

## Context

The vision's complete version includes every buildable
census feature, and the census marks feature 229,
evaluation suites and datasets, buildable for personal
use and missing at the reference application. The
census names hosted evaluation products as reference
only, not adopted, and no competitor dataset, scoring
definition, or dashboard design is taken from them
(ADR-0018). The neighbouring records answer different
questions: drift detection (ADR-0040) flags a slide in
reviewed work, latency (ADR-0047) measures how long
work took, and the dashboard and weekly metrics
(ADR-0045, ADR-0046) show what is happening and what
finished. None answers "does this agent still pass the
same fixed cases it passed before" — that repeatable
question is this record's, and all three neighbours
expressly left it undecided.

The tree today does not demonstrate this. Measured
2027-01-01: 66 Dart files in tree/app/lib carry no
evaluation-suite code and no dataset store. This is
governing design, not demonstrated behaviour, and
product text must not claim evaluation suites until a
suite is run and its recorded result shown in
evidence.

Limits declared, not discovered later. A score is a
claim about the cases run: every result names the
suite, its version, and the cases covered, and cases
not run are labelled not run, never counted as passed
and never silently dropped from the denominator
(ADR-0015). A suite changed between runs is a
different suite: results across versions are declared
different before any comparison, never compared as if
equal. The agent under evaluation never grades itself
and never edits the expected outcomes of its own
suite (ADR-0021). Running a suite is real work with
real cost: it obeys the same brakes, permissions, and
budgets as any task, and its cost is shown, not hidden
(ADR-0023, ADR-0024, ADR-0045). And a score is
visibility, not a verdict: it ranks no agent, changes
no permission, budget, or standing by itself, and any
consequence stays the owner's decision (ADR-0024,
ADR-0040's flag rule applied to scores).

Design still owed, none invented here: the case and
expected-outcome format, how partial credit is shown
where an outcome is not pass-or-fail, suite versioning
and change history, who may author or edit a suite,
retention of old runs, and what Simple shows versus
Pro.

## Alternatives considered

The alternatives below are shapes assessed against
those constraints; the record does not claim each was
formally debated.

1. **No evaluation suites, owner judges quality by
   feel and reviewed work alone** — rejected: the
   complete version includes every buildable feature,
   and feel cannot re-run the same fixed cases after a
   change to show what moved.
2. **Hosted evaluation service holding cases and
   scoring runs** — rejected: local-first and zero
   owner operating cost; cases and results never leave
   the user's device (ADR-0019, ADR-0016).
3. **Agent grades its own run, or edits expected
   outcomes to match its answers** — rejected: the
   evaluated agent never reviews its own work, and a
   suite it can rewrite measures nothing (ADR-0021,
   ADR-0015).
4. **Scores rank, reward, or throttle agents
   automatically** — rejected: showing a score is
   visibility, not a verdict; permission and budget
   changes stay the owner's per-tool decision
   (ADR-0024).
5. **Fixed suites and datasets on the user's device:
   version named, not-run labelled, cost shown,
   nothing sent anywhere** — chosen.

## Decision

Majlis carries evaluation suites and datasets in the
complete version as one evaluation surface inside the
download, suites and results kept on the user's device
and run on the owner's word under the same brakes,
permissions, and budgets as ordinary work, Simple
showing the plain result and suite depth in Pro — with
the recorded limits, that every result names the suite
and version it covers and cases not run are labelled
not run and never counted as passed or dropped from
the denominator, that results across suite versions
are declared different before any comparison, that the
evaluated agent never grades itself or edits its own
expected outcomes, that showing a score changes no
permission, budget, or standing and ranks no agent,
that no case or result leaves the user's device, that
this is governing design not yet demonstrated in the
tree (66 Dart files, no evaluation-suite code), and
that no evaluation-suites claim may appear in product
text until a suite run and its recorded result are
shown in evidence (owner: Nero, 2026-12-23).

## Consequences

Easier:

- The owner re-runs the same fixed cases after a
  change and sees what moved, instead of guessing.
- Version and not-run labelling keep two scores from
  being compared as if they measured the same thing.
- Local suites and results keep owner operating cost
  at zero and private material private (ADR-0016,
  ADR-0019, ADR-0020).

Harder:

- Writing cases with honest expected outcomes is real
  work; a lazy suite manufactures confidence.
- Partial outcomes resist pass-or-fail, so the result
  display must be designed, not patched in.
- Suite runs spend real budget, so run cost and caps
  must be visible before the run, not after.

Watched (evidence that would reopen this record):

- First suite result shown: suite and version named
  and not-run cases labelled, or a bare score?
- First result after a suite change: versions declared
  different, or compared as if equal?
- First run by the evaluated agent: graded by another
  hand, or self-graded?
- First suite built from private material: kept
  private, or silently shared?
- First proposal to rank, reward, or throttle from a
  score: returned to the owner, or smuggled in as
  display?
- First evaluation-suites claim in product text:
  recorded-run evidence behind it, or ahead of it?

Suite runs, version and not-run labelling, cross-version
comparison, and private-suite handling are NOT TESTED
until a suite is run and its result shown. Device
behaviour is NOT TESTED.
