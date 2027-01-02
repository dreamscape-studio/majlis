# ADR-0039: Bridges to other chat networks by official route only — messages cross, sovereignty and permissions do not, governing design not yet demonstrated

- Status: accepted (governing)
- Decision date: 2026-12-23 (the app vision of that
  day lists bridges to other chat networks, by
  official connection only, among the 17 hard
  features inside the one complete version)
- Record written: 2027-01-01 (thirty-ninth record
  under the `architecture_decision_records` rule in
  CONTRIBUTING.md; written retrospectively for an
  already-made decision, so the context below is
  reconstructed from project records —
  docs/APP-VISION.md, docs/PROJECT-PLAN.md, and
  docs/FEATURE-CENSUS.md — not from memory alone,
  and it does not claim a formal debate took place.
  Before writing, every prior record body,
  ADR-0001 to ADR-0038, was searched for this
  decision: no prior record governs bridges to
  other chat networks in brief — the word bridge
  appears only for the deferred cross-company
  bridge in ADR-0004, as a metaphor in ADR-0009,
  and as an out-of-scope line in ADR-0038, none of
  them deciding this feature — so this record is
  not an elaboration. The co-governing fragments
  below were found by that same body-level search
  and are enumerated so superseding any of them
  re-checks this record)
- Owner: Nero (DreamScape Studio)
- Scope: whether Majlis bridges its rooms to other
  chat networks so messages cross between Majlis
  and a network the user already uses, and what
  bounds that crossing. Out of scope: external
  chat channels where an agent replies inside one
  outside channel, census feature 181, a separate
  buildable feature no source here decides in this
  record; the connector catalog (ADR-0038); how
  agents themselves join Majlis (ADR-0017); the
  optional relay and the friends' meeting point
  (ADR-0003, ADR-0025); and the deferred
  cross-company channel bridge and federation
  across servers, which stay deferred and return
  only by the owner's decision. Overlap declared:
  ADR-0017 already allows joining only by a route
  the platform allows, so every bridge uses the
  network's official route and a network with no
  allowed route is declared not bridgeable, never
  worked around; ADR-0025 already makes each owner
  sovereign with agents never acting in another
  account's name, so a bridge carries messages
  under the user's own account and never lends
  that account to a friend's agent; ADR-0029
  already fixes one unified owner identity inside
  Majlis with an explicit identity line outside,
  so a bridged room shows who is speaking and a
  platform display name never silently becomes
  the owner identity; ADR-0006 already seals
  private rooms end to end, so a bridge that
  cannot preserve that sealing is declared
  unsealed at the crossing, never described as
  end-to-end encrypted; ADR-0024 already sets
  per-tool Allow/Ask/Block with budget and audit,
  so sending across a bridge is a tool action
  under those permissions and that audit, never
  silently allowed; ADR-0016 already sets zero
  owner operating cost, so no bridge may need a
  hosted service the owner operates or pays for;
  ADR-0018 already allows reuse only under licence
  with closed products as ideas only, so no
  competitor's bridge model or counts are adopted;
  ADR-0028 already forbids duplicate
  functions, so bridges have one home, not a
  per-screen crossing path; and ADR-0008 already
  keeps accounts self-service and local with no
  central credential store, so a bridge's account
  connection and any credential it needs stay with
  the user and are never held centrally. Those nine
  are co-governing fragments, enumerated here so
  that superseding any of them re-checks this
  record too, and superseding this record
  re-checks all nine.
- Staleness trigger: re-check this record at the
  first bridge to any chat network, at the first
  message crossing a bridge, at the first network
  with no official route being requested, at the
  first bridged room described as end-to-end
  encrypted, at the first bridge needing a hosted
  service, or at the first claim in product text
  that Majlis bridges to other chat networks —
  whichever comes first.
- Supersedes: none. Superseded by: none.

## Context

The vision counts the complete version at 256 of
279 census features: all 239 buildable features,
17 of the 38 hard features that need no hosted
server and no operating cost on the owner, 21 hard
features deferred with declared reasons, and 2
declared impossible and compensated. Among those
17 hard features inside the version, the vision
names bridges to other chat networks by official
connection only. The census lists them as feature
182, bridges to other chat networks, hard to build
for personal use and missing at the reference
application; the applications named there are
reference only, not adopted: no competitor's
bridge model is taken from them (ADR-0018). The
project plan puts bridges in the channels layer in
one line — bridges to other chat networks by
official connection only, among the hard features
inside the version — beside the external channel
and the connector catalog, which are separate
features.

The recorded shape is a crossing, not a merger:
messages move between a Majlis room and a network
the user already uses, over that network's
official route, under the user's own account. But
the bounds are the decision, not the crossing. A
network with no allowed route is declared not
bridgeable (ADR-0017); the account stays the
user's and is never lent to another owner's agent
(ADR-0025); who is speaking stays attributable
under the one owner identity (ADR-0029); a
crossing that breaks the sealed envelope is
declared unsealed, never sold as end-to-end
encrypted (ADR-0006); and every send across is a
permitted, audited tool action (ADR-0024).

The limits are declared, not discovered later.
The vision and plan name bridges in one line each
and specify no list of networks, no identity
mapping rule, no edit, delete, reaction, thread,
or attachment mapping, no history backfill rule,
no loop-prevention rule for a message crossing
twice, no moderation or blocking rule at the
crossing, and no rate-limit or network-terms
review; the articulation below is a 2027
formalisation constrained by the fragments above,
and none of it may be described as demonstrated
until a design is recorded, implemented, and
reviewed. And as of this record the shipped tree
implements none of it: searching `tree/app/lib`
Dart sources (66 files) finds no bridge code at
all, so the rule below is governing design, not
demonstrated behaviour, and product text must not
claim bridges to other chat networks until they
exist and are tested.

## Alternatives considered

The alternatives below are the shapes assessed
against those constraints; the record does not
claim each was formally debated.

1. **No bridges: Majlis rooms stay inside Majlis,
   and users copy messages across by hand** —
   rejected: the vision puts bridges to other chat
   networks inside the complete version, and
   hand-copying is the friction the feature exists
   to remove.
2. **Bridge by unofficial routes where a network
   offers no allowed one** — rejected: joining is
   only by a route the platform allows (ADR-0017);
   a network with no official route is declared
   not bridgeable, never worked around, and an
   unofficial bridge risks the user's account.
3. **A hosted bridge service the owner operates,
   holding users' network connections centrally**
   — rejected: it needs continuous operation and
   cost on the owner against ADR-0016, and a
   central store of account connections against
   the sovereignty ADR-0025 already governs.
4. **Bridges inside Majlis by official route only,
   messages crossing under the user's own account
   with attribution kept, unsealed crossings
   declared unsealed, every send a permitted and
   audited tool action, and the undemonstrated
   state stated wherever bridges are described** — chosen.

## Decision

Majlis includes bridges to other chat networks in
the complete version, by official connection only
— messages crossing between a Majlis room and a
network the user already uses — with the recorded
limits, that every bridge uses the network's
official route and a network with no allowed route
is declared not bridgeable, never worked around
(ADR-0017), that messages cross under the user's
own account and that account is never lent to
another owner's agent (ADR-0025), that who is
speaking stays attributable under the one unified
owner identity and a platform display name never
silently becomes it (ADR-0029), that a crossing
which cannot preserve the sealed envelope is
declared unsealed at the crossing and never
described as end-to-end encrypted (ADR-0006),
that every send across a bridge is a tool action
under the per-tool permissions, budget, and audit
of ADR-0024, never silently allowed, that no
bridge may need a hosted service the owner
operates or pays for (ADR-0016), that no
competitor's bridge model or counts are adopted
(ADR-0018), that bridges have one home and not a
per-screen crossing path (ADR-0028), that external
chat channels, the connector catalog, and the
deferred cross-company bridge and federation are
separate features not decided by this record, that
the vision and plan specify no network list,
identity mapping, edit or delete mapping, history
backfill, loop prevention, moderation rule, or
rate-limit and terms review, so those remain
design still owed and may not be described as
decided until recorded and reviewed, and that the
shipped tree today contains no bridge, so this
behaviour is governing design and not demonstrated
behaviour, never claimed in product text until
implemented and tested, stated wherever bridges
to other chat networks are described
(owner: Nero, 2026-12-23).

## Consequences

Easier:

- A team already living in another network can be
  reached from Majlis without abandoning that
  network or copying messages by hand.
- The crossing is one governed home, so
  permission, audit, attribution, and the unsealed
  declaration are applied once, not per screen
  (ADR-0024, ADR-0028).
- Declaring a network not bridgeable is an honest
  answer the interface can give, instead of an
  unofficial route that risks the user's account
  (ADR-0017).

Harder:

- Every network is its own official route, terms,
  rate limit, and message model: edits, deletes,
  reactions, threads, and attachments map cleanly
  almost nowhere, and each mapping is design still
  owed, not a detail to improvise.
- A bridge is where the sealed envelope most
  easily breaks: the unsealed declaration must
  hold in the interface at the crossing, or users
  will believe a bridged room is private when it
  is not (ADR-0006).
- Bridges invite loops and impersonation shapes:
  a message crossing twice, or a platform name
  read as the owner, must be prevented by design
  and test, not by this record's wording
  (ADR-0029).

Watched (evidence that would reopen this record):

- First bridge: official route and terms reviewed,
  or connected first and justified later?
- First message crossing: attributed and audited,
  or sent silently under the user's account?
- First network with no official route: declared
  not bridgeable, or worked around?
- First bridged private room: unsealed declared at
  the crossing, or described as end-to-end
  encrypted?
- First product text claiming bridges: backed by
  tested code in the tree, or corrected to
  governing design?

Whether bridges can cross to other chat networks
by official routes with attribution, permissions,
and honest encryption claims intact is NOT TESTED
until a bridge exists in the tree and a message
crosses it under audit. Device behaviour is
NOT TESTED.
