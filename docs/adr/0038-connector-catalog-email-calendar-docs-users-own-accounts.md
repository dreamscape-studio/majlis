# ADR-0038: Connector catalog with email, calendar, and docs connectors on the user's own accounts — ready connectors, never a hosted account, governing design not yet demonstrated

- Status: accepted (governing)
- Decision date: 2026-12-23 (the app vision of that
  day lists a connector catalog and email, calendar,
  and docs connectors among the 17 hard features
  inside the one complete version)
- Record written: 2027-01-01 (thirty-eighth record
  under the `architecture_decision_records` rule in
  CONTRIBUTING.md; written retrospectively for an
  already-made decision, so the context below is
  reconstructed from project records —
  docs/APP-VISION.md, docs/PROJECT-PLAN.md, and
  docs/FEATURE-CENSUS.md — not from memory alone,
  and it does not claim a formal debate took place.
  Before writing, every prior record body,
  ADR-0001 to ADR-0037, was searched for this
  decision: no prior record mentions a connector
  catalog or email, calendar, and docs connectors,
  in English or Arabic, so no earlier record governs
  it in brief and this record is not an elaboration;
  the word connectors alone appears only as a layer
  name in ADR-0009 and as a reachable-tool example
  in ADR-0024, neither governing a catalog. The
  co-governing fragments below were found by that
  same body-level search and are enumerated so
  superseding any of them re-checks this record)
- Owner: Nero (DreamScape Studio)
- Scope: whether Majlis ships a catalog of ready
  connectors — email, calendar, and docs first —
  that the user connects to their own accounts so
  agents can work with that material, and what
  bounds them. Out of scope: how agents themselves
  join Majlis (ADR-0017); bridges to other chat
  networks and external chat channels, separate
  census features no source here decides in this
  record; the optional relay on the user's own
  account (ADR-0003); and any connector the catalog
  does not name, which is not decided by listing
  the catalog. Overlap declared:
  ADR-0008 already makes accounts self-service and
  local with no central account database, so a
  connector joins the user's own account by the
  user's own act and Majlis holds no central copy
  of that account; ADR-0016 already sets zero owner
  operating cost as a feature-admission test, so no
  connector may need a hosted service the owner
  operates or pays for; ADR-0017 already allows
  joining only by a route the platform allows, so
  every connector uses the provider's official
  route and a provider with no allowed route is
  declared not connectable, never worked around;
  ADR-0018 already allows reuse only under licence
  with closed products as ideas only, so no
  competitor's catalog, connector model, or counts
  are adopted; ADR-0019 already keeps team data
  with the user under a local-first core, so
  material fetched through a connector lives with
  the user and the connector is a route to it, not
  a second home for it; ADR-0024 already sets
  per-tool Allow/Ask/Block with budget and audit,
  so every connector action — reading mail,
  writing a calendar entry, editing a doc — is a
  tool action under those permissions and that
  audit, with send, buy, and delete class actions
  never silently allowed; and ADR-0028 already
  forbids duplicate functions, so the catalog is
  the one home for ready connectors, not a second
  per-screen connection path. Those seven are
  co-governing fragments, enumerated here so that
  superseding any of them re-checks this record
  too, and superseding this record re-checks all seven.
- Staleness trigger: re-check this record at the
  first connector in the catalog, at the first
  email, calendar, or docs account connected, at
  the first agent action through a connector, at
  the first connector needing a hosted service or
  an unofficial route, at the first credential
  found outside encrypted local storage, or at the
  first claim in product text that Majlis has a
  connector catalog — whichever comes first.
- Supersedes: none. Superseded by: none.

## Context

The vision counts the complete version at 256 of
279 census features: all 239 buildable features,
17 of the 38 hard features that need no hosted
server and no operating cost on the owner, 21 hard
features deferred with declared reasons, and 2
declared impossible and compensated. Among those
17 hard features inside the version, the vision
names a connector catalog with email, calendar,
and docs connectors connected to the user's own
accounts. The census lists them as feature 175,
connector catalog, and feature 176, email,
calendar and docs connectors, both hard to build
for personal use and missing at the reference
application; the applications and counts named
there are reference only, not adopted: no
competitor's catalog size or connector model is
taken from them (ADR-0018). The project plan puts
the catalog in the channels layer in one line —
ready connectors, email, calendar, and docs on
the user's own accounts — and its security layer
already states the credential rule this record
inherits: agent keys and user data are designed
from day one, keys encrypted locally, no keys in
logs or files, limits per agent.

The recorded shape is a catalog the user picks
from, not hand-built integration per user: pick
email, calendar, or docs, connect the user's own
account by the provider's official route, and
agents then act through that connector only as
permitted, audited tool actions (ADR-0024). But
the bounds are the decision, not the catalog.
The account stays the user's, joined by the
user's own act with no central account database
(ADR-0008); no connector may require a hosted
service the owner operates (ADR-0016); a provider
with no allowed route is declared not
connectable, never worked around (ADR-0017); and
fetched material lives with the user, the
connector being a route, not a second home
(ADR-0019).

The limits are declared, not discovered later.
The vision and plan name the catalog in one line
each and specify no catalog entry model, no list
of which providers come first, no authorisation
flow per provider, no permission scope finer
than ADR-0024's per-tool states, no revocation
or disconnect rule, no sync or offline rule for
fetched material, and no rate-limit or provider
terms review; the articulation below is a 2027
formalisation constrained by the fragments above,
and none of it may be described as demonstrated
until a design is recorded, implemented, and
reviewed. And as of this record the shipped tree
implements none of it: searching `tree/app/lib`
Dart sources (66 files) finds no connector code
at all — the word catalog there is the language
and activity catalogs only — so the rule below is
governing design, not demonstrated behaviour, and
product text must not claim a connector catalog
or email, calendar, or docs connectors until
they exist and are tested.

## Alternatives considered

The alternatives below are the shapes assessed
against those constraints; the record does not
claim each was formally debated.

1. **No catalog: every user hand-builds each
   integration, or agents work without email,
   calendar, and docs** — rejected: the vision
   puts a ready connector catalog inside the
   complete version, and hand-built integration
   is the opposite of the self-service shape
   ADR-0008 already governs.
2. **A hosted connector service the owner
   operates, holding users' account connections
   centrally** — rejected: it needs continuous
   operation and cost on the owner against
   ADR-0016, and a central store of account
   connections against ADR-0008 and ADR-0019.
3. **Connect by unofficial routes where a
   provider offers no allowed one, or copy a
   competitor's catalog and counts** — rejected:
   joining is only by a route the platform
   allows (ADR-0017), and closed products are
   ideas only with reuse only under licence
   (ADR-0018); reference counts are not Majlis
   evidence.
4. **A catalog of ready connectors inside
   Majlis, email, calendar, and docs first,
   connected to the user's own accounts by
   official routes, every action a permitted and
   audited tool action, credentials encrypted
   locally and never in logs, and the
   undemonstrated state stated wherever the
   catalog is described** — chosen.

## Decision

Majlis includes a connector catalog in the
complete version, with email, calendar, and docs
connectors first — ready connectors the user
connects to their own accounts so agents can
work with that material — with the recorded limits, that the account stays the user's, joined
by the user's own act with no central account
database (ADR-0008), that no connector may need a
hosted service the owner operates or pays for
(ADR-0016), that every connector uses the
provider's official route and a provider with no
allowed route is declared not connectable, never
worked around (ADR-0017), that no competitor's
catalog, connector model, or counts are adopted
(ADR-0018), that material fetched through a
connector lives with the user under the
local-first core and the connector is a route to
it, not a second home for it (ADR-0019), that
every connector action is a tool action under
the per-tool permissions, budget, and audit of
ADR-0024, with credentials encrypted locally and
never in logs or files, that the catalog is the
one home for ready connectors and not a second
per-screen connection path (ADR-0028), that
bridges to other chat networks and external chat
channels are separate features not decided by
this record, that the vision and plan specify no
catalog entry model, provider order,
authorisation flow, finer permission scope,
revocation rule, sync or offline rule, or
rate-limit and provider-terms review, so those
remain design still owed and may not be
described as decided until recorded and reviewed,
and that the shipped tree today contains no
connector, so this behaviour is governing design
and not demonstrated behaviour, never claimed in
product text until implemented and tested, stated
wherever the connector catalog or email,
calendar, or docs connectors are described
(owner: Nero, 2026-12-23).

## Consequences

Easier:

- Email, calendar, and docs become material the
  team can work with by picking a ready
  connector, instead of every user hand-building
  an integration or agents working blind to it.
- The account, the credentials, and the fetched
  material stay with the user, so the catalog
  adds reach without a central store to leak
  (ADR-0008, ADR-0019).
- One catalog home means one connection path to
  permission, audit, and revoke, not a path per
  screen (ADR-0024, ADR-0028).

Harder:

- Every provider is its own authorisation flow,
  scope model, rate limit, and terms: the
  catalog is only as honest as its per-provider
  review, and a provider with no allowed route
  must be declared not connectable even when
  users ask for it (ADR-0017).
- A connected mailbox is the highest-value
  credential in the app: encrypted local storage
  and per-tool permission must hold in the
  interface and the logs, not only in this
  record, or one leak exposes the user's mail.
- Catalogs invite count competition: product
  text must keep the undemonstrated state
  attached and never borrow a competitor's
  connector count as a Majlis claim (ADR-0018).

Watched (evidence that would reopen this record):

- First connector in the catalog: official
  route and terms reviewed, or connected first
  and justified later?
- First account connected: the user's own act
  on their own account, or a central connection
  store quietly appearing?
- First agent action through a connector:
  permitted, audited, and visible, or a silent
  read or send?
- First credential handling: encrypted locally
  and absent from logs, or found in a file?
- First product text claiming a connector
  catalog: backed by tested code in the tree,
  or corrected to governing design?

Whether a ready connector catalog can join
email, calendar, and docs on the user's own
accounts with official routes, honest
permissions, and credentials that never leak is
NOT TESTED until a connector exists in the tree
and an agent acts through it under audit. Device
behaviour is NOT TESTED.
