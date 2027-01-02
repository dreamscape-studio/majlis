# ADR-0031: Streaming agent replies — a partial reply is shown as it arrives and is never the final message, governing design not yet demonstrated

- Status: accepted (governing)
- Decision date: 2026-12-23 (the app vision of that day
  lists "Streaming agent replies" first among the 17
  hard features inside the complete version, not among
  the 21 deferred with declared reasons; the project
  plan of the same day repeats it first in its hard-17
  block; the feature census carries it as feature 39,
  hard to build for personal use, missing at the
  reference application)
- Record written: 2027-01-01 (thirty-first record
  under the `architecture_decision_records` rule in
  CONTRIBUTING.md; written retrospectively for an
  already-made decision, so the context below is
  reconstructed from project records —
  docs/APP-VISION.md, docs/PROJECT-PLAN.md, and
  docs/FEATURE-CENSUS.md — not from memory alone, and
  it does not claim a formal debate took place. This
  record exists because no earlier record governs how
  an agent reply arrives: ADR-0022 governs busy status
  and progress pulses, ADR-0007 governs stored delivery
  at scheduled check-ins, and ADR-0013 governs the
  owner's outgoing messages, leaving the reply itself
  governed by no record)
- Owner: Nero (DreamScape Studio)
- Scope: how an agent's reply reaches the owner in a
  chat — where the agent's connection route can deliver
  a reply progressively, the partial reply is shown as
  it arrives, marked as still arriving, and becomes
  the message only when the reply completes. Out of
  scope: busy-on-task status, updatable ETA, and
  progress pulses (ADR-0022), stored delivery when the
  app is closed or the agent is reached by scheduled
  check-in (ADR-0007), the owner's outgoing durable
  outbox (ADR-0013), agent-loop brakes and reply caps
  (ADR-0023), and stopping an agent response, which
  the census carries separately as feature 40 and
  which this record does not decide. Overlap declared:
  ADR-0022 already governs what the owner sees while an
  agent works — busy status and pulses are statements
  about the work, while a streamed partial is the
  reply's own text arriving, and neither may stand in
  for the other; ADR-0007 already governs the slower
  routes, where a reply is stored and delivered whole
  at the first check or next open, so streaming never
  becomes a requirement those routes must fake;
  ADR-0017 already limits every agent to a route its
  platform allows, so a platform that delivers only
  complete replies is connected honestly at that speed
  and its replies are never dressed as streamed;
  ADR-0013 already keeps an unaccepted outgoing message
  visibly not sent, and the same honesty applies in
  reverse — an unfinished incoming reply is visibly
  not final; and ADR-0023 already caps replies per
  human message, which a stream of partials must never
  inflate, one reply counting once however many
  partials it arrived in. Those five are co-governing
  fragments, enumerated here so that superseding any
  of them re-checks this record too, and superseding
  this record re-checks all five. This record is the
  governing home for streaming agent replies
  themselves, and nothing in the fragments contradicts
  it.
- Staleness trigger: re-check this record at the first
  streamed reply shown in the app, at the first agent
  route that can stream and the first that cannot, at
  the first partial reply interrupted mid-stream, at
  the first claim in product text that replies stream,
  at the first design for stopping a response
  (feature 40), or at the first accessibility pass over
  a live-updating reply — whichever comes first.
- Supersedes: none. Superseded by: none.

## Context

The vision puts this feature inside the complete
version, not after it. Its hard-features list names
"Streaming agent replies" first among the 17 hard
features that ship in the one complete version of 256
of 279 features (ADR-0004), while 21 hard features
are deferred with declared reasons and return only by
the owner's decision. The project plan repeats the
feature first in its hard-17 block. The feature census
carries streaming agent replies as feature 39, records
it missing at the reference application and hard to
build for personal use, and names reference
applications beside it; that census entry is reference
only, not adopted — no competitor streaming design,
protocol, or chunk shape is taken from it by this
record.

The reason is what the owner waits through. An agent
reply can be long, and on a route that delivers it
progressively the owner can start reading while the
rest arrives instead of watching a busy status until
the whole reply lands at once. But a partial reply is
not the reply: it can be cut off, contradicted by its
own continuation, or never completed, and treating it
as the message would put unfinished text into the
record the team works from — quoted, searched, and
summarised as if the agent had said it. The recorded
shape keeps both halves: partials are shown as they
arrive, visibly still arriving, and only the completed
reply becomes the message.

The limits are declared, not discovered later. The
sources name the feature in one line each and specify
no chunk shape, no partial-state design, no rule for
an interrupted stream, and no accessibility behaviour
for text that updates under the reader; those are
design still owed, constrained by the fragments above,
and none of them may be described as decided until a
design is recorded and reviewed. Streaming also
depends on the route: an officially connected agent
may stream, while an invited or check-in agent
(ADR-0017, ADR-0007) delivers whole replies later, so
the complete version's claim is that replies stream
where the route allows and arrive whole where it does
not, never that every agent streams. And as of this
record the shipped tree implements none of it:
searching `tree/app/lib` Dart sources finds no
streaming-reply code — the chat layer polls for stored
messages and renders complete bubbles, and the only
stream types present serve knowledge-list change
notification and voice events, neither of them an
agent reply arriving in parts — so the rule below is
governing design, not demonstrated behaviour, and
product text must not claim streaming replies until
they exist and are tested.

## Alternatives considered

The alternatives below are the shapes assessed against
those constraints; the record does not claim each was
formally debated.

1. **Whole replies only, streaming dropped** —
   rejected: the vision records streaming inside the
   complete version, and dropping it would silently
   remove a hard-17 feature instead of deciding it
   (ADR-0004), leaving the owner waiting blind on
   routes that could already show the reply arriving.
2. **Partials written straight into the message as if
   final** — rejected: an interrupted or contradicted
   partial would sit in the record as what the agent
   said, searchable and quotable, and no later
   completion could un-say it; unfinished text must
   stay visibly unfinished until the reply completes.
3. **Streaming required of every agent route** —
   rejected: invited and check-in agents deliver whole
   replies by the route their platform allows
   (ADR-0017, ADR-0007), and requiring a stream would
   either exclude them or force a faked stream —
   slicing a completed reply into timed pieces — which
   is a dishonest claim about how the reply arrived.
4. **Progress pulses instead of streamed text** —
   rejected as a substitute: pulses and busy status
   (ADR-0022) say the agent is working, not what it is
   saying, and the vision records both; pulses remain
   the honest display on routes that cannot stream,
   never a replacement where the reply itself can
   arrive progressively.
5. **Streaming where the route allows: partials shown
   as they arrive and marked still arriving, only the
   completed reply becoming the message, whole-reply
   routes declared honestly, and the undemonstrated
   state stated wherever the feature is described** —
   chosen.

## Decision

Where an agent's connection route delivers a reply
progressively, Majlis shows the partial reply as it
arrives, marked as still arriving, and the reply
becomes the message only when it completes — with the
recorded limits, that a partial is never the final
message and never enters the record as what the agent
said until completion, that one reply counts once
under the reply caps however many partials it arrived
in, that routes which deliver whole replies — invited
and scheduled-check-in agents — are declared honestly
at that speed and never dressed as streaming or faked
by slicing a completed reply, that busy status and
progress pulses remain statements about the work and
never stand in for the reply's text or the reverse,
that the sources specify no chunk shape, partial-state
design, interrupted-stream rule, or accessibility
behaviour for live-updating text, so those remain
design still owed and may not be described as decided
until recorded and reviewed, that stopping a response
is a separate census feature this record does not
decide, that the census reference beside feature 39 is
reference only and no competitor design is adopted,
and that the shipped tree today contains no
streaming-reply code, so this behaviour is governing
design and not demonstrated behaviour, never claimed
in product text until implemented and tested, stated
wherever reply delivery is described (owner: Nero,
2026-12-23).

## Consequences

Easier:

- On a route that can stream, the owner reads the
  reply as it arrives instead of waiting for the whole
  text behind a busy status.
- The record stays clean: only completed replies are
  messages, so search, summaries, and evidence quote
  what the agent actually finished saying.
- Whole-reply routes keep their honest place: an
  invited or check-in agent is slower, declared, and
  never excluded for lacking a stream.

Harder:

- Partial state must be designed: how a still-arriving
  reply looks, what an interrupted stream leaves
  behind, and how live-updating text behaves for
  screen readers and reduced motion, on every shipped
  platform.
- Each connection route must be classified honestly —
  streams, or delivers whole — and re-checked when a
  platform changes what its route allows.
- Product text must keep the undemonstrated state
  attached to the feature until streaming exists in
  the tree and is tested, including store and help
  text.

Watched (evidence that would reopen this record):

- First streamed reply in the app: partial marked
  still arriving, or indistinguishable from a final
  message?
- First interrupted stream: partial settled honestly,
  or left looking complete?
- First whole-reply route described: declared whole,
  or dressed as streaming?
- First accessibility pass over a live reply: readable
  without announcement spam, or unusable?
- First product text claiming streaming replies:
  backed by tested code in the tree, or corrected to
  governing design?

Whether streaming replies reach the owner as readable
partials that never masquerade as final messages,
across routes that stream and routes that cannot, is
NOT TESTED until a streamed reply exists in the tree
and is received through a real agent connection.
Device behaviour is NOT TESTED.
