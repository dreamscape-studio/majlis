# ADR-0033: Kill switch — the owner can stop or cut off an agent immediately, severed at the source where the route allows and refused at the Majlis side where it does not, never claimed to stop the agent running on its home platform, governing design not yet demonstrated

- Status: accepted (governing)
- Decision date: 2026-12-23 (the app vision of that day
  puts every one of the 239 buildable census features
  inside the one complete version of 256 of 279
  features, and the feature census carries "Kill switch
  / cut off agent" as feature 149, buildable for
  personal use and partial at the reference
  application, so the feature is inside the complete
  version by that decision, not deferred and not
  dropped)
- Record written: 2027-01-01 (thirty-third record
  under the `architecture_decision_records` rule in
  CONTRIBUTING.md; written retrospectively for an
  already-made decision, so the context below is
  reconstructed from project records —
  docs/APP-VISION.md and docs/FEATURE-CENSUS.md — not
  from memory alone, and it does not claim a formal
  debate took place. This record exists because
  ADR-0032 explicitly left the kill switch undecided:
  it governs stopping one response and names the kill
  switch that stops or disconnects an agent entirely
  as census feature 149, a separate feature this
  record now governs, while no earlier record governs
  the owner's cut-off action itself)
- Owner: Nero (DreamScape Studio)
- Scope: the owner's action to stop or cut off one of
  the owner's own connected agents immediately, and
  what the app shows and keeps afterwards. Out of
  scope: stopping one response in progress, which
  leaves the agent connected (ADR-0032), agent-loop
  brakes, which stop a loop automatically at a cap
  rather than at the owner's word (ADR-0023), per-tool
  Allow/Ask/Block and budget block, which bound what
  a still-connected agent may reach (ADR-0024), how an
  agent connects in the first place (ADR-0008,
  ADR-0017), a friend's agents, which only their own
  owner governs (ADR-0025), and busy-on-task status
  and progress pulses (ADR-0022). Overlap declared:
  ADR-0032 already rules that a stopped reply is
  never the final message, and cutting an agent off
  mid-reply settles that reply the same way, never as
  what the agent said; ADR-0023 already stops loops
  visibly at caps, and an owner cut-off is the same
  honesty at agent level, visible and attributed to
  the owner, never silent; ADR-0024 already requires
  an audit-trail entry for every action and declares
  reversible agent actions hard and not claimed until
  demonstrated, so a cut-off is itself audited and
  never claims to undo tool actions already taken;
  ADR-0017 already limits every agent to a route its
  platform allows, so a route that cannot be severed
  from the Majlis side beyond refusing its traffic is
  declared honestly rather than dressed as stopped at
  the source; ADR-0008 already makes connection the
  owner's own self-service act, so reconnecting after
  a cut-off is again the owner's explicit act, never
  automatic; and ADR-0025 already makes each owner
  sovereign over their own agents, so this switch
  reaches only the owner's own agents, never a
  friend's; and ADR-0007 already delivers stored
  messages at the first check or next open so nothing
  is lost, so traffic queued before a cut-off still
  arrives and must settle as cut off, never as fresh.
  Those seven are co-governing fragments,
  enumerated here so that superseding any of them
  re-checks this record too, and superseding this
  record re-checks all seven. This record is the
  governing home for the kill switch itself, and
  nothing in the fragments contradicts it.
- Staleness trigger: re-check this record at the first
  kill-switch control shown in the app, at the first
  agent route that can be severed at the source and
  the first that cannot, at the first cut-off agent
  whose queued or late message still arrives, at the
  first design for cutting off all agents at once, at
  the first reconnect after a cut-off, at the first
  claim in product text that an agent can be cut off,
  or at the first accessibility pass over the control
  — whichever comes first.
- Supersedes: none. Superseded by: none.

## Context

The feature is inside the complete version, not after
it. The vision's complete-version decision of
2026-12-23 includes all 239 buildable census features
plus 17 hard features needing no hosted server or
owner operating cost, 256 of 279 in total (ADR-0004),
with 21 hard features deferred for declared reasons
and 2 declared impossible. The census carries "Kill
switch / cut off agent" as feature 149, in the
permissions, delegation, and approvals category,
records it partial at the reference application and
buildable for personal use, and names reference
applications beside it; that census entry is
reference only, not adopted — no competitor revoke
design, control shape, or severing protocol is taken
from it by this record. The vision's core list
includes per-tool permissions, written delegation
limits, and owner approvals, which is the boundary
this feature enforces at agent level, but neither
source specifies the cut-off behaviour beyond naming
the feature.

The reason is owner control over an agent gone wrong.
Brakes stop a loop at a cap (ADR-0023), Block refuses
one tool (ADR-0024), and stopping a reply ends one
response (ADR-0032), but none of them ends the
agent's access: an agent that is misbehaving,
compromised, or simply no longer wanted keeps its
connection, its permissions, and its place in the
team until each surface is closed by hand. But a kill
switch is easy to fake: muting the agent locally
while it keeps receiving and acting, deleting the
agent and its history so the record of what it did
vanishes with it, or claiming the agent stopped when
only the Majlis side of its route was severed and it
keeps running on its home platform. The recorded
shape keeps the action and its limits together: the
owner cuts the agent off immediately, the cut-off is
visible, attributed, and audited, the agent no
longer sends or receives through Majlis, and what
the severing actually reached — cut at the source,
or only refused at the Majlis side because the route
allows no more — is declared honestly.

The limits are declared, not discovered later. The
sources name the feature in one line and specify no
control placement, no confirmation against an
accidental cut-off, no rule for messages already
queued or stored for the agent, no statement of what
happens to its numbered tasks, its credentials, or
cost already spent, and no all-agents emergency stop
beside the single-agent switch the census names; the
articulation below is a 2027 formalisation
constrained by the fragments above, and none of it
may be described as demonstrated until a design is
recorded, implemented, and reviewed. Cutting off also
depends on the route: an officially connected agent
may accept a severing at the source, while an invited
or check-in agent (ADR-0017, ADR-0007) may only be
refused at the Majlis side, so its late or queued
traffic must be settled as cut off rather than
presented as fresh messages. And as of this record
the shipped tree implements none of it: searching
`tree/app/lib` Dart sources (66 files) finds no
kill-switch code — no kill, disconnect, cut-off, or
emergency-stop code for an agent exists in the app
layer, and the sole "revoke" in those sources is a
comment about separately scoped relay tokens, not an
agent cut-off — so the rule below is governing
design, not demonstrated behaviour, and product text
must not claim a kill switch until it exists and is
tested.

## Alternatives considered

The alternatives below are the shapes assessed against
those constraints; the record does not claim each was
formally debated.

1. **No kill switch; brakes, Block, and stop-response
   are enough** — rejected: feature 149 is buildable
   and therefore inside the complete version by the
   2026-12-23 decision, and dropping it would silently
   remove a feature instead of deciding it (ADR-0004),
   leaving a misbehaving agent connected with its
   permissions intact while the owner closes surfaces
   one by one.
2. **Mute or hide the agent locally and call it cut
   off** — rejected: the agent keeps receiving,
   acting, and spending behind a hidden surface, and
   its next message surfacing would contradict the
   cut-off the owner was shown; a switch that only
   hides is a dishonest claim about what happened.
3. **Cut off by deleting the agent and its history**
   — rejected: the record of what the agent did, its
   task cards, and its audit trail would vanish with
   it, against ADR-0024's audit rule and ADR-0021's
   closure on evidence; ending access must not erase
   accountability, and a mistaken cut-off would be
   unrecoverable.
4. **Cut-off required to stop the agent on its home
   platform on every route** — rejected: invited and
   check-in agents connect by the route their platform
   allows (ADR-0017, ADR-0007), and requiring a stop
   at the source would either exclude them or force a
   faked claim; those routes are declared honestly,
   with the severing done at the Majlis side and any
   late traffic settled as cut off, never presented
   fresh.
5. **Owner kill switch on one of the owner's own
   agents: immediate, visible, attributed, and
   audited, severed at the source where the route
   allows it and refused at the Majlis side where it
   does not, history and audit kept, reconnect only
   by the owner's explicit act, routes that cannot be
   severed at the source declared honestly, and the
   undemonstrated state stated wherever the feature
   is described** — chosen.

## Decision

The owner can stop or cut off one of the owner's own
connected agents immediately, and Majlis severs that
agent's connection — visibly, attributed to the
owner's action, and entered in the audit trail —
severing at the source where the agent's connection
route allows it and refusing the agent's traffic at
the Majlis side where it does not — with the recorded
limits, that the switch reaches only the owner's own
agents and never a friend's agent, that it severs
the agent's connection to Majlis and does not stop
the agent on its home platform or outside Majlis —
the agent may keep running there — and is never
dressed as doing so, that the agent's history,
task cards, and audit trail are kept and never
deleted by the cut-off, that a reply in progress
settles as stopped and never as the final message
and queued or late traffic from the cut-off agent is
settled as cut off and never presented as fresh
messages, that reconnecting is the owner's explicit
act and never automatic, that the switch is not the
agent-loop brakes, not a per-tool Block, and not
stopping one response, and does not claim to undo
tool actions already taken or cost already spent,
that the sources specify no control placement,
accidental cut-off confirmation, queued-message,
numbered-task, or credential-revocation design and
name no all-agents emergency stop, so those remain
design still owed and may not be described as decided
until recorded and reviewed, that the census
reference beside feature 149 is reference only and no
competitor design is adopted, and that the shipped
tree today contains no kill-switch code, so this
behaviour is governing design and not demonstrated
behaviour, never claimed in product text until
implemented and tested, stated wherever the kill
switch is described (owner: Nero, 2026-12-23).

## Consequences

Easier:

- The owner ends a misbehaving agent's access at
  once, in one action, instead of closing its
  permissions, replies, and surfaces one by one.
- The record stays intact: history, task cards, and
  audit trail survive the cut-off, so what the agent
  did remains answerable after its access ends.
- Whole-reply and check-in routes keep their honest
  place: a cut-off there refuses traffic at the
  Majlis side and is declared as such, never faked
  as a stop at the source.

Harder:

- Each connection route must be classified honestly —
  can sever at the source, or only refuse at the
  Majlis side — and re-checked when a platform
  changes what its route allows.
- Queued and stored traffic, numbered tasks left
  open, and credentials held for the agent must be
  designed: how each is settled, shown, and kept
  from reviving the connection on every shipped
  platform.
- The control must stay reachable and operable —
  keyboard, screen reader, reduced motion — without
  competing with the screen's one primary action
  (ADR-0028), guarded against an accidental cut-off
  without slowing a real emergency, and product text
  must keep the undemonstrated state attached until
  the control exists in the tree and is tested.

Watched (evidence that would reopen this record):

- First kill-switch control in the app: immediate,
  visible, and audited, or a silent mute?
- First cut-off agent: access ended with history and
  audit kept, or deleted with them?
- First queued or late message from a cut-off agent:
  settled as cut off, or presented as a fresh
  message?
- First route that cannot sever at the source:
  declared honestly, or dressed as stopped on its
  home platform?
- First reconnect after a cut-off: the owner's
  explicit act, or automatic?
- First product text claiming a kill switch: backed
  by tested code in the tree, or corrected to
  governing design?

Whether the kill switch reaches the owner as a real,
immediate end of an agent's access — severed where
the route allows, refused at the Majlis side where it
does not, and never erasing the record of what the
agent did — is NOT TESTED until a kill-switch control
exists in the tree and is used against a real agent
connection. Device behaviour is NOT TESTED.
