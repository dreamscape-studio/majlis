# ADR-0052: Production monitoring alerts in the complete version — local alerts on recorded signals, labelled, never a verdict, governing design not yet demonstrated

- Status: accepted (governing)
- Decision date: 2026-12-23 (the app vision of that
  day puts all 239 buildable features of the 279-feature
  census inside the one complete version, 256 of 279;
  production monitoring alerts is one of the buildable
  239)
- Record written: 2027-01-01 (fifty-second record
  under the `architecture_decision_records` rule in
  CONTRIBUTING.md; written retrospectively for an
  already-made decision, reconstructed from
  docs/APP-VISION.md and docs/FEATURE-CENSUS.md feature
  236 production monitoring alerts — buildable for
  personal use, missing at the reference application,
  reference only and not adopted — not from memory
  alone, and it does not claim a formal debate took
  place. Before writing, every prior record body,
  ADR-0001 to ADR-0051, was searched in English and
  Arabic, whitespace-normalised, for this decision: no
  prior record governs production monitoring alerts in
  brief — ADR-0049, ADR-0050, and ADR-0051 each mention
  it only as out of scope, a separate feature, and the
  word alert in ADR-0022 and ADR-0024 names their own
  silence and budget alerts, and its one hit in
  ADR-0023 names ADR-0022's long-silence alert, not
  production monitoring — so this is not an elaboration
  and creates no second governing copy)
- Owner: Nero (DreamScape Studio)
- Scope: production monitoring alerts inside Majlis —
  alerts to the owner when a recorded production signal
  crosses a declared threshold (failures, cost, latency,
  drift, silence), computed on the user's device from
  local records. Out of scope: the signals themselves
  (drift ADR-0040, dashboard ADR-0045, metrics
  ADR-0046 and ADR-0047, audit ADR-0024), any hosted
  monitoring service or telemetry leaving the device,
  alerting anyone but the owner, and any automatic
  action, permission, approval, or standing change
  triggered by an alert. Overlap declared, eight
  co-governing fragments enumerated for re-check on
  supersession: ADR-0022 busy status and honest silence
  — a silence alert follows its unconfirmed-never-
  disconnected rule, never declaring an agent dead;
  ADR-0023 loop brakes — a brake stop may raise an
  alert, the alert never restarts or widens the loop;
  ADR-0024 per-tool permissions, budget, and audit —
  budget alerts keep its alert-and-block meaning, an
  alert grants no permission and every alert is itself
  auditable; ADR-0040 drift detection — a drift flag
  may surface as an alert, flag and alert alike never a
  verdict; ADR-0015 evidence before done — an alert
  shows the recorded numbers, window, and threshold
  behind it, an unrecorded signal is labelled not
  recorded and never shown as healthy or zero;
  ADR-0019 local-first — monitoring is computed and
  kept on the user's device, no telemetry is sent to a
  hosted service by the app; ADR-0028 one home — one
  alert surface, thresholds are not also governed from
  a second screen; ADR-0005 Simple and Pro — Simple
  gets plain alerts that matter, thresholds and routing
  choices are Pro, and neither hides a firing alert.
- Staleness trigger: re-check this record at the first
  production monitoring alert fired, at the first
  threshold set or changed, at the first alert on an
  unrecorded or partial signal, at the first proposal
  to send telemetry or alerts to a hosted service or
  another person, or at any proposal for an alert to
  act automatically — whichever comes first.
- Supersedes: none. Superseded by: none.

## Context

The vision's complete version includes every buildable
census feature, and the census marks feature 236,
production monitoring alerts, buildable for personal
use and missing at the reference application. The
census names hosted monitoring products as reference
only, not adopted, and no competitor monitoring
design, threshold, or dashboard design is taken from
them (ADR-0018). The neighbouring records answer
different questions: drift detection (ADR-0040) flags
a quality slide, the dashboard (ADR-0045) shows live
status and cost, and the metrics records (ADR-0046,
ADR-0047) roll up the week and the timing. None
answers "when does the app interrupt the owner, on
what recorded signal, and with what honesty about
coverage" — that alerting is this record's, and the
neighbours named in the header expressly left it
undecided.

The tree today does not demonstrate this. Measured
2027-01-01: 66 Dart files in tree/app/lib carry no
production-monitoring or alerting code — alert hits
are two generic `AlertDialog` widgets, a monitor icon,
a generic notifications screen spec, and generated
localisation strings, with no signal, threshold, or
alerting logic behind any of them. This is governing design,
not demonstrated behaviour, and product text must not
claim production monitoring alerts until a fired alert
is shown in evidence.

Limits declared, not discovered later. Alerts are
computed on the user's device from local records; no
telemetry leaves the device and no hosted service
watches the team (ADR-0019). Every alert shows the
recorded numbers, window, and threshold behind it; a
signal the app never recorded is labelled not
recorded, never shown as healthy, zero, or unchanged
(ADR-0015). An alert is a flag to look, never a
verdict on an agent, and it acts on nothing by itself:
it grants no permission, approves nothing, restarts no
loop, and changes no budget or standing (ADR-0040,
ADR-0023, ADR-0024). And silence stays honest: an
agent quiet past its threshold is unconfirmed, never
declared disconnected or dead (ADR-0022).

Design still owed, none invented here: which signals
alert by default, threshold values and who sets them,
alert routing and quiet hours, repeat and escalation
rules, how alerts reach the owner with the app closed,
and what Simple alerts versus Pro.

## Alternatives considered

The alternatives below are shapes assessed against
those constraints; the record does not claim each was
formally debated.

1. **No alerts, owner checks the dashboard** —
   rejected: the complete version includes every
   buildable feature, and a failure nobody is told
   about is found late.
2. **Hosted monitoring service watching the team** —
   rejected: local-first; telemetry never leaves the
   device by the app itself (ADR-0019).
3. **Alerts that act automatically, restarting or
   cutting off an agent** — rejected: an alert is a
   flag, never a verdict or an action; brakes and
   cut-off keep their own records (ADR-0023, ADR-0033).
4. **Alert on every event** — rejected: noise trains
   the owner to ignore the one alert that matters;
   thresholds are declared, not maximal.
5. **Local production monitoring alerts on recorded
   signals: numbers shown, unrecorded labelled, never
   a verdict** — chosen.

## Decision

Majlis carries production monitoring alerts in the
complete version as one alert surface inside the
download, Simple getting plain alerts that matter and
threshold and routing choices in Pro — with the
recorded limits, that alerts are computed on the
user's device from local records and no telemetry is
sent to a hosted service by the app, that every alert
shows the recorded numbers, window, and threshold
behind it, that a signal never recorded is labelled
not recorded and never shown as healthy or zero, that
an alert is a flag to look and never a verdict on an
agent, that an alert grants no permission, approves
nothing, restarts no loop, and changes no budget or
standing by itself, that a quiet agent past threshold
is unconfirmed and never declared disconnected, that
this is governing design not yet demonstrated in the
tree (66 Dart files, no production-monitoring code),
and that no production-monitoring-alert claim may
appear in product text until a fired alert is shown in
evidence (owner: Nero, 2026-12-23).

## Consequences

Easier:

- A failure, cost spike, or long silence reaches the
  owner instead of waiting for a manual check.
- Numbers, window, and threshold on the alert make it
  checkable instead of alarming.
- Local computation keeps monitoring inside the
  local-first promise (ADR-0019).

Harder:

- Coverage must be honest: an unrecorded signal
  labelled healthy would make silence look like proof.
- Thresholds set badly either cry wolf or stay silent
  through a real failure.
- Reaching the owner with the app closed depends on
  platform routes not yet designed.

Watched (evidence that would reopen this record):

- First alert fired: numbers, window, and threshold
  shown, or a bare alarm?
- First unrecorded signal: labelled not recorded, or
  shown as healthy?
- First silence alert: unconfirmed, or declared
  disconnected?
- First proposal to send telemetry to a hosted
  service: refused under this record, or quietly
  applied?
- First proposal for an alert to act automatically:
  refused, or applied?
- First production-monitoring claim in product text:
  fired-alert evidence behind it, or ahead of it?

Alerting, thresholds, routing, and app-closed delivery
are NOT TESTED until an alert fires and is shown.
Device behaviour is NOT TESTED.
