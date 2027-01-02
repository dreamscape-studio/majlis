# ADR-0015: Evidence before done — gates that can fail

- Status: accepted (governing)
- Decision date: 2026-12-23 (the work discipline set at
  project start and carried in the README since; the
  evidence-ledger rule was written into CONTRIBUTING.md and
  the gates multiplied in slices through 2027-01-01, which
  is implementation evidence, not a new decision)
- Record written: 2027-01-01 (fifteenth record under the
  `architecture_decision_records` rule in CONTRIBUTING.md;
  written retrospectively for an already-made decision, so
  the context below is reconstructed from project records —
  the README work-discipline line, the CONTRIBUTING.md
  practical rules and evidence-ledger section, the generated
  BUILD-FACTS.md, and the gate scripts under tree/tools/ —
  not from memory alone, and it does not claim a formal
  debate took place)
- Owner: Nero (DreamScape Studio)
- Scope: how Majlis may claim anything is done, working, or
  complete. Every delivery carries evidence — tests run,
  results, and an explicit NOT TESTED list; the executor is
  never the reviewer; a check counts only after it has
  failed once on a planted failure, so a gate that cannot
  fail proves nothing; evidence strength is labelled (unit
  test, static gate, emulator, real device, not run) and
  never collapsed into verified; evidence goes stale when
  covered code changes and a green run on old code never
  syncs a claim; counts and facts that can be generated are
  generated (BUILD-FACTS.md is written by build_facts.py and
  marked do-not-hand-edit), never hand-written numbers; a
  red gate blocks the claim it guards and is fixed at the
  cause, never weakened to pass; and the finish decision is
  recomputed from the evidence, never taken from a summary.
  Out of scope: who may decide or approve (ADR-0014), how
  approvals are presented (ADR-0010), what the complete
  version contains (ADR-0004), and any external audit or
  certification, which would return only by a new owner
  decision.
- Staleness trigger: re-check this record at the first
  release claim, at the first gate found green while the
  thing it guards was broken, at the first hand-written
  number that drifted from the generated fact, at the first
  proposal to weaken, skip, or waive a gate to ship, or at
  the first real-device evidence that contradicts an
  emulator-green claim — whichever comes first.
- Supersedes: none. Superseded by: none.

## Context

Majlis is built largely by agents, in parallel, faster than
one owner can read. In that setting the dangerous failure
is not slow work; it is confident wrong claims — a summary
that says done, a test count nobody ran, a percentage with
no denominator, a green job whose log hides failures. The
README work-discipline line answers with shape, not trust:
numbered bounded tasks, single-owner files, executor never
reviewer, delivery with evidence and explicit NOT TESTED.
CONTRIBUTING.md carries the same shape to contributors:
delivery includes tests run, results, and an explicit
NOT TESTED list for anything not verified.

The evidence-ledger rule in CONTRIBUTING.md makes the claim
itself the unit of account. What counts as working is
defined before building, each requirement paired with the
evidence that would prove it. A check counts only after it
has failed once on a planted failure: a gate that has
never been seen red may be incapable of going red, and its
green proves nothing. Strength is labelled and never
collapsed — a unit test, a static gate, an emulator run, a
real device, and not run are different claims, and calling
them all verified is how NOT TESTED work ships wearing a
done costume. Evidence goes stale when the covered code
changes; yesterday's green on yesterday's code says nothing
about today's tree. And finish is recomputed from the
ledger rows, because a wrap-up summary is exactly where
unfinished work gets hidden.

Generated facts close the other hole: numbers. BUILD-FACTS.md
is written by build_facts.py, carries a fingerprint, and is
marked do not hand-edit, so file counts and locale counts
are measured by the build, not remembered by whoever wrote
the last document. The same discipline puts the scope claim
in the README with its denominator — 256 of 279 features,
agents addable 107 of 126 — and names what is NOT TESTED in
the same breath, including real-device behaviour. A claim
without a denominator or a strength label is not a smaller
claim; it is an uncheckable one.

The limits are part of the decision. Gates prove only what
they check: a static gate passing says nothing about
runtime behaviour, an emulator screenshot says nothing
about a real phone, and a planted-failure test proves the
gate can fail on that plant, not on every real breakage.
Evidence discipline costs time on every slice — planted
tests, re-runs after code changes, non-executor review —
and that cost is accepted, not optimised away, because the
alternative is discovering false claims after release.
Review itself can be wrong: a reviewer is a second reader,
not proof, and no review upgrades a NOT TESTED row. And
the discipline binds claims, not reality: behaviour on real
devices, with real users, under real network conditions
remains NOT TESTED until it is run there, however green
the local ledger is.

## Alternatives considered

The alternatives below are the shapes assessed against those
constraints; the record does not claim each was formally debated.

1. **Trust the executor's summary** — rejected: the summary
   is the one artefact written by the party with an interest
   in done; without run evidence and a second reader, a
   confident summary and a correct one look identical.
2. **Green CI job means verified** — rejected: a job can be
   green while its log hides failures, while whole suites
   are path-filtered out, or while the check itself cannot
   fail; job colour is not evidence strength.
3. **Hand-maintained counts and status documents** —
   rejected: hand-written numbers drift from the tree
   silently and every reader trusts the stale copy;
   generated facts with a fingerprint cannot drift without
   the drift being visible.
4. **Weaken or waive a red gate when it blocks shipping** —
   rejected: a gate weakened once to pass is a gate that
   cannot fail from then on; the cause is fixed, or the
   claim it guards is withdrawn, never the gate.
5. **Evidence ledger with planted-failure checks, strength
   labels, generated facts, non-executor review, explicit
   NOT TESTED, limits declared** — chosen.

## Decision

Majlis claims done only on evidence: every delivery carries
tests run, results, and an explicit NOT TESTED list, the
executor is never the reviewer, a check counts only after
it has failed once on a planted failure, evidence strength
is labelled and never collapsed into verified, evidence
goes stale when covered code changes, generatable facts
are generated and never hand-written, a red gate blocks
the claim it guards and is fixed at the cause and never
weakened to pass, and finish is recomputed from the
evidence rather than taken from a summary, with the
recorded limits, that gates prove only what they check and
a planted failure proves a gate can fail on that plant and
not on every real breakage, that the discipline costs time
on every slice and that cost is accepted rather than
optimised away, that a reviewer is a second reader and not
proof and no review upgrades a NOT TESTED row, and that
real-device, real-user, and real-network behaviour remains
NOT TESTED until run there however green the local ledger
is, stated wherever a done or complete claim is described
(owner: Nero, 2026-12-23).

## Consequences

Easier:

- Any claim can be checked by a reader who was not there:
  the evidence, its strength, and its date are attached to
  the claim, not held in the executor's memory.
- False green is designed against, not hoped against:
  planted failures, strength labels, and log-level reading
  catch the classes of wrong claim that summaries hide.
- Generated facts end count arguments: the build measures,
  documents quote the measurement, drift shows as a
  fingerprint change.

Harder:

- Every slice pays the evidence tax — planted tests,
  re-runs when code moves, a second reader — and small
  changes carry proportionally heavier proof.
- Stale evidence blocks honest claims as well as false
  ones: a true done still needs its check re-run on the
  current tree before it may be said.
- The ledger can become theatre if rows are written to
  look complete; the planted-failure and recompute rules
  exist because the form alone does not prevent that.

Watched (evidence that would reopen this record):

- First gate found green while its guarded thing was
  broken: which class escaped, and does the planted set
  grow to cover it?
- First hand-written number found drifted from a generated
  fact: where did a document bypass the generator?
- First pressure to waive a gate to ship: the claim
  withdrawn or the cause fixed, never the gate weakened —
  and is that what actually happens?
- First real-device contradiction of an emulator-green
  claim: strength labels honoured in hindsight, or was
  emulator read as verified?
- Evidence cost in practice: slices where proof took longer
  than the change, and whether the tax stayed proportionate.

Whether this record discipline changes outcomes in practice is
NOT TESTED until the watch items above are revisited against
it. Real-device behaviour, real-user behaviour, and the
completeness of the planted-failure sets are also NOT TESTED.
