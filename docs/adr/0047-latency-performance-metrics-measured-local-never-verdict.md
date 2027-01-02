# ADR-0047: Latency and performance metrics in the complete version — measured from local timestamps, shown with what they cover, never a verdict, governing design not yet demonstrated

- Status: accepted (governing)
- Decision date: 2026-12-23 (the app vision of that
  day puts all 239 buildable features of the 279-feature
  census inside the one complete version, 256 of 279;
  latency metrics is one of the buildable 239)
- Record written: 2027-01-01 (forty-seventh record
  under the `architecture_decision_records` rule in
  CONTRIBUTING.md; written retrospectively for an
  already-made decision, reconstructed from
  docs/APP-VISION.md and docs/FEATURE-CENSUS.md feature
  228 latency metrics — buildable for personal use,
  missing at the reference application, reference only
  and not adopted — not from memory alone, and it does
  not claim a formal debate took place. Before writing,
  every prior record body, ADR-0001 to ADR-0046, was
  searched in English and Arabic for this decision:
  no prior record governs latency metrics in brief —
  ADR-0045 and ADR-0046 each expressly left census
  feature 228 out of scope as a separate feature, and
  ADR-0007 mentions latency only as a fact of closed
  platforms — so this is not an elaboration and creates
  no second governing copy)
- Owner: Nero (DreamScape Studio)
- Scope: measured response-time figures inside Majlis
  — time from a message or task being sent to the
  agent's reply or delivery landing, and time a task
  spends waiting versus being worked — computed from
  timestamps already recorded locally. Out of scope:
  the live team status dashboard and cost display
  (ADR-0045), weekly team metrics (ADR-0046), drift
  detection (ADR-0040), evaluation suites (census
  feature 229), human annotation queues (230),
  configuration change log (234), audit log export
  (235), any speed guarantee or service-level promise,
  and any ranking, reward, or punishment of an agent
  from these numbers. Overlap declared: ADR-0022 busy
  status and ETA — a latency figure is a measured
  record of what already happened, an ETA stays that
  record's updatable estimate, and neither may dress
  as the other; ADR-0007 app-closed check-ins —
  latency on closed platforms includes check-in
  cadence, so a figure must say what span it covers
  instead of blaming the agent for the platform's
  schedule; ADR-0021 numbered tasks — waiting and
  working spans are read from the card's own recorded
  times, never inferred from silence; ADR-0015
  evidence before done — every figure is measured
  from recorded timestamps with its span named, never
  estimated into precision; ADR-0019 local-first and
  ADR-0016 zero owner operating cost — figures are
  computed and kept on the user's device, no hosted
  analytics service and no timing number sent anywhere;
  ADR-0028 one home — one latency surface, timing is
  not also governed from a second screen; ADR-0005
  Simple and Pro — Simple shows the plain wait,
  timing depth is Pro, and neither hides a failure or
  an approval.
- Staleness trigger: re-check this record at the first
  latency figure shown, at the first figure compared
  across agents or platforms, at the first proposal to
  send timing numbers anywhere outside the user's
  device, or at any proposal to rank, reward, or
  throttle an agent from them — whichever comes first.
- Supersedes: none. Superseded by: none.

## Context

The vision's complete version includes every buildable
census feature, and the census marks feature 228,
latency metrics, buildable for personal use and
missing at the reference application. The census names
observability dashboards as reference only, not
adopted, and no competitor metric definition or
dashboard design is taken from them (ADR-0018). The
live dashboard (ADR-0045) answers "what is happening
now" and the weekly roll-up (ADR-0046) answers "what
finished this week"; neither answers "how long did
that actually take, and how much of it was waiting" —
that timing question is this record's, and both prior
neighbours expressly left it undecided.

The tree today does not demonstrate this. Measured
2027-01-01: 66 Dart files in tree/app/lib carry no
latency-metrics code; the only latency in the tree is
an injectable artificial delay in a fake knowledge
adapter for tests, which measures nothing. This is
governing design, not demonstrated behaviour, and
product text must not claim latency metrics until a
figure is shown from real recorded timestamps in
evidence.

Limits declared, not discovered later. A latency
figure is a claim about a span: every number names
the span it covers — sent to first reply, sent to
delivery, waiting versus working — and a span whose
end was never recorded is labelled not recorded,
never zero and never filled by estimate (ADR-0015).
Figures from routes with different cadences are not
compared as if equal: a closed-platform check-in
route and a direct route differ by schedule, and the
display says so instead of manufacturing a ranking
(ADR-0007). An average never travels alone where the
spread is the story; the design still owed below
decides the exact summary, but a single mean hiding
long waits is the failure this limit exists to bar.
And timing is visibility, not a verdict: it ranks no
agent, changes no permission, budget, or standing by
itself, and any consequence stays the owner's
decision (ADR-0024, ADR-0040's flag rule applied to
timing).

Design still owed, none invented here: which spans
are recorded per route, how waiting versus working is
separated where a platform reports neither, the
summary statistic and spread shown, retention of old
timings, and what Simple shows versus Pro.

## Alternatives considered

The alternatives below are shapes assessed against
those constraints; the record does not claim each was
formally debated.

1. **No latency figures, owner judges speed by feel**
   — rejected: the complete version includes every
   buildable feature, and feel cannot separate waiting
   from working or platform cadence from agent time.
2. **Hosted analytics service computing timings** —
   rejected: local-first and zero owner operating cost;
   timing numbers never leave the user's device
   (ADR-0019, ADR-0016).
3. **Estimated or back-filled timings shown as exact,
   unrecorded spans shown as zero** — rejected: a
   number without recorded timestamps is an invented
   figure, and an unrecorded span is labelled not
   recorded, never zero (ADR-0015).
4. **Latency figures rank, reward, or throttle agents,
   or promise a speed level** — rejected: showing
   timing is visibility, not a verdict and not a
   guarantee; permission and budget changes stay the
   owner's per-tool decision (ADR-0024).
5. **Latency figures from local recorded timestamps:
   span named, unrecorded labelled, cadence declared
   before any comparison, nothing sent anywhere** —
   chosen.

## Decision

Majlis carries latency and performance metrics in the
complete version as one timing surface inside the
download, computed on the user's device from recorded
local timestamps, Simple showing the plain wait and
timing depth in Pro — with the recorded limits, that
every figure names the span it covers and is measured
from recorded timestamps or labelled not recorded and
never estimated into precision or shown as zero, that
routes with different cadences are declared different
before any comparison and never ranked as if equal,
that showing timing changes no permission, budget, or
standing, ranks no agent, and promises no speed
level, that no timing number leaves the user's
device, that this is governing design not yet
demonstrated in the tree (66 Dart files, no latency
metrics code), and that no latency-metrics claim may
appear in product text until a figure is shown from
real recorded timestamps in evidence (owner: Nero,
2026-12-23).

## Consequences

Easier:

- The owner sees how long work actually took and how
  much of it was waiting, without guessing from
  silence.
- Platform cadence is declared, so a slow route is
  not misread as a slow agent.
- Local computation keeps owner operating cost at
  zero and timings private (ADR-0016, ADR-0019).

Harder:

- Span definitions per route are real design work; a
  sloppy span manufactures speed differences that
  never happened.
- Platforms record timestamps unevenly, so
  not-recorded labelling must be designed, not patched
  in.
- Averages hide long waits, so the summary and its
  spread must be chosen deliberately.

Watched (evidence that would reopen this record):

- First latency figure: span named and measured from
  recorded timestamps, or estimated and shown as
  exact?
- First unrecorded span: labelled not recorded, or
  shown as zero?
- First cross-route comparison: cadence declared, or
  routes ranked as if equal?
- First average shown: spread visible where it
  matters, or a mean hiding long waits?
- First proposal to rank, reward, throttle, or
  promise speed from timings: returned to the owner,
  or smuggled in as display?
- First latency-metrics claim in product text:
  real-timestamp evidence behind it, or ahead of it?

Latency figures, span and not-recorded labelling,
cadence-declared comparison, and spread display are
NOT TESTED until shown from real recorded timestamps.
Device behaviour is NOT TESTED.
