# ADR-0032: Stopping an agent response — the owner can stop a reply in progress, a stopped reply is never the final message, governing design not yet demonstrated

- Status: accepted (governing)
- Decision date: 2026-12-23 (the app vision of that day
  puts every one of the 239 buildable census features
  inside the one complete version of 256 of 279
  features, and the feature census carries "Stop agent
  response" as feature 40, buildable for personal use
  and missing at the reference application, so the
  feature is inside the complete version by that
  decision, not deferred and not dropped)
- Record written: 2027-01-01 (thirty-second record
  under the `architecture_decision_records` rule in
  CONTRIBUTING.md; written retrospectively for an
  already-made decision, so the context below is
  reconstructed from project records —
  docs/APP-VISION.md and docs/FEATURE-CENSUS.md — not
  from memory alone, and it does not claim a formal
  debate took place. This record exists because
  ADR-0031 explicitly left stopping a response
  undecided: it governs how a streamed partial arrives
  and names stopping as census feature 40, a separate
  feature this record now governs, while no earlier
  record governs the owner's stop action itself)
- Owner: Nero (DreamScape Studio)
- Scope: the owner's action to stop one agent response
  that is still being produced in a chat, and what the
  app shows and keeps afterwards. Out of scope: how a
  partial reply arrives and is marked still arriving
  (ADR-0031), agent-loop brakes and reply caps, which
  stop a loop at a cap rather than one reply at the
  owner's word (ADR-0023), per-tool Allow/Ask/Block and
  budget block, which govern what an agent may reach
  (ADR-0024), the kill switch that stops or disconnects
  an agent entirely, which the census carries
  separately as feature 149 and which this record does
  not decide, busy-on-task status and progress pulses
  (ADR-0022), and stored delivery on scheduled
  check-in routes (ADR-0007). Overlap declared:
  ADR-0031 already rules that a partial is never the
  final message, and a stopped reply is the sharpest
  case of that rule — stopping settles the partial as
  stopped, never as what the agent said; ADR-0023
  already stops loops visibly at caps, and an owner
  stop is the same honesty at reply level, visible and
  attributed to the owner, never silent; ADR-0024
  already declares reversible agent actions hard and
  not claimed until demonstrated, so stopping a reply
  never claims to undo tool actions the agent already
  took while producing it; ADR-0017 already limits
  every agent to a route its platform allows, so a
  route that cannot cancel a response in progress is
  declared honestly rather than dressed as stopped at
  the source; and ADR-0007 already governs check-in
  agents whose reply may only exist when delivered
  whole, where there may be nothing in progress to
  stop. Those five are co-governing fragments,
  enumerated here so that superseding any of them
  re-checks this record too, and superseding this
  record re-checks all five. This record is the
  governing home for stopping an agent response
  itself, and nothing in the fragments contradicts it.
- Staleness trigger: re-check this record at the first
  stop control shown in the app, at the first agent
  route that can cancel a response and the first that
  cannot, at the first stopped reply whose late
  completion still arrives, at the first design for
  the feature-149 kill switch, at the first claim in
  product text that a response can be stopped, or at
  the first accessibility pass over the stop control —
  whichever comes first.
- Supersedes: none. Superseded by: none.

## Context

The feature is inside the complete version, not after
it. The vision's complete-version decision of
2026-12-23 includes all 239 buildable census features
plus 17 hard features needing no hosted server or
owner operating cost, 256 of 279 in total (ADR-0004),
with 21 hard features deferred for declared reasons
and 2 declared impossible. The census carries "Stop
agent response" as feature 40, records it missing at
the reference application and buildable for personal
use, and names reference applications beside it; that
census entry is reference only, not adopted — no
competitor stop design, control shape, or cancellation
protocol is taken from it by this record. The vision's
core list includes groups, chats, messages, and
replies, which is the surface this feature acts on,
but neither source specifies the stop behaviour
beyond naming the feature.

The reason is owner control over a reply going wrong.
An agent reply can be long, mistaken, or no longer
wanted the moment it starts arriving, and without a
stop the owner waits for the whole reply — and pays
its cost — before being able to move on. But stopping
is easy to fake: hiding the partial while the agent
keeps producing, presenting the cut-off text as the
agent's message, or claiming the agent stopped when
its route never received or never honoured a
cancellation. The recorded shape keeps the action and
its limits together: the owner can stop a response in
progress, the stop is visible and attributed, the
stopped partial never becomes the final message, and
what the route actually did — cancelled at the source,
or only settled locally because the route cannot
cancel — is declared honestly.

The limits are declared, not discovered later. The
sources name the feature in one line and specify no
control placement, no cancellation protocol per route,
no rule for a completion that arrives after the stop,
and no statement of what happens to cost already
spent or tool actions already taken; the articulation
below is a 2027 formalisation constrained by the
fragments above, and none of it may be described as
demonstrated until a design is recorded, implemented,
and reviewed. Stopping also depends on the route: an
officially connected agent may accept a cancellation,
while an invited or check-in agent (ADR-0017,
ADR-0007) may deliver only whole replies, so there may
be no in-progress response to cancel and a late whole
reply must be settled as stopped-by-owner rather than
presented as a fresh final message. And as of this
record the shipped tree implements none of it:
searching `tree/app/lib` Dart sources finds no
stop-response code — no cancellation of an agent reply
in progress exists in the chat layer — so the rule
below is governing design, not demonstrated behaviour,
and product text must not claim a stop control until
it exists and is tested.

## Alternatives considered

The alternatives below are the shapes assessed against
those constraints; the record does not claim each was
formally debated.

1. **No stop control; every reply runs to completion**
   — rejected: feature 40 is buildable and therefore
   inside the complete version by the 2026-12-23
   decision, and dropping it would silently remove a
   feature instead of deciding it (ADR-0004), leaving
   the owner waiting on and paying for replies already
   known to be unwanted.
2. **Hide the partial locally and call it stopped** —
   rejected: the agent keeps producing and spending
   behind a hidden reply, and a later completion
   surfacing as the message would contradict the stop
   the owner was shown; a stop that only hides is a
   dishonest claim about what happened.
3. **Stopped partial kept as the agent's message** —
   rejected: cut-off text would sit in the record as
   what the agent said, searchable and quotable,
   against ADR-0031's rule that an unfinished reply is
   never final; the owner stopped it precisely so it
   would not stand as the reply.
4. **Stop required to cancel at the source on every
   route** — rejected: invited and check-in agents
   deliver by the route their platform allows
   (ADR-0017, ADR-0007), and requiring source
   cancellation would either exclude them or force a
   faked claim; those routes are declared honestly,
   with the stop settling the reply locally and any
   late completion settled as stopped, never final.
5. **Owner stop on a response in progress: visible
   and attributed, cancellation requested where the
   route allows it, stopped partial never final, late
   completion settled as stopped, routes that cannot
   cancel declared honestly, and the undemonstrated
   state stated wherever the feature is described** —
   chosen.

## Decision

The owner can stop one agent response that is still
being produced, and Majlis settles that reply as
stopped — visibly, attributed to the owner's action —
requesting cancellation at the source where the
agent's connection route allows it — with the recorded
limits, that a stopped partial is never the final
message and never enters the record as what the agent
said, that a completion arriving after the stop is
settled as stopped and never presented as a fresh
final message, that routes which cannot cancel a
response in progress — invited and scheduled-check-in
agents — are declared honestly and never dressed as
cancelled at the source, that stopping a reply is not
the feature-149 kill switch and does not disconnect
the agent, stop its other work, or claim to undo tool
actions already taken or cost already spent while the
reply was being produced, that the sources specify no
control placement, cancellation protocol, or
late-completion design, so those remain design still
owed and may not be described as decided until
recorded and reviewed, that the census reference
beside feature 40 is reference only and no competitor
design is adopted, and that the shipped tree today
contains no stop-response code, so this behaviour is
governing design and not demonstrated behaviour, never
claimed in product text until implemented and tested,
stated wherever stopping a response is described
(owner: Nero, 2026-12-23).

## Consequences

Easier:

- The owner ends an unwanted reply at once instead of
  waiting for and paying for its completion.
- The record stays clean: only completed replies are
  messages, and a stopped reply is visibly the owner's
  stop, not the agent's words.
- Whole-reply routes keep their honest place: a stop
  there settles the reply locally and is declared as
  such, never faked as source cancellation.

Harder:

- Each connection route must be classified honestly —
  can cancel in progress, or cannot — and re-checked
  when a platform changes what its route allows.
- Late completion after a stop must be designed: how
  it is settled, shown, and kept out of the record as
  a final message on every shipped platform.
- The stop control must stay reachable and operable —
  keyboard, screen reader, reduced motion — without
  competing with the screen's one primary action
  (ADR-0028), and product text must keep the
  undemonstrated state attached until the control
  exists in the tree and is tested.

Watched (evidence that would reopen this record):

- First stop control in the app: visible and
  attributed, or a silent hide?
- First stopped reply: settled as stopped, or left
  standing as the agent's message?
- First late completion after a stop: settled as
  stopped, or presented as a fresh final message?
- First route that cannot cancel: declared honestly,
  or dressed as cancelled at the source?
- First product text claiming a stop control: backed
  by tested code in the tree, or corrected to
  governing design?

Whether stopping a response reaches the owner as a
visible, honest stop — cancelled where the route
allows, settled locally where it does not, and never
leaving a stopped partial standing as the final
message — is NOT TESTED until a stop control exists in
the tree and is used against a real agent connection.
Device behaviour is NOT TESTED.
