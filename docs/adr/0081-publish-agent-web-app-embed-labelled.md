# ADR-0081: Publish agent as web app or embed in the complete version — owner publishes a named version to a page or widget they control, labelled published, never a public marketplace, governing design not yet demonstrated

- Status: accepted (governing)
- Decision date: 2026-12-23 (the app vision of that
  day puts all 239 buildable features of the 279-feature
  census inside the one complete version, 256 of 279;
  publishing an agent as a web app or embed is one of
  the buildable 239 and the last census feature, 279.
  Its census neighbours are feature 278 test
  playground, governed by ADR-0080, and feature 276
  public agent marketplace, hard and deferred outside
  the 256)
- Record written: 2027-01-01 (eighty-first record
  under the `architecture_decision_records` rule in
  CONTRIBUTING.md; written retrospectively for an
  already-made decision, reconstructed from
  docs/APP-VISION.md and docs/FEATURE-CENSUS.md
  feature 279 Publish agent as web app or embed —
  buildable for personal use, missing at the reference
  application, reference only and not adopted — not
  from memory alone, and it does not claim a formal
  debate took place. Before writing, every prior record
  body, ADR-0001 to ADR-0080, was searched in English
  and Arabic for this decision: "embed" appears only
  for embedding code or a competitor's builder
  (ADR-0017, ADR-0018, ADR-0035, ADR-0037) and in
  ADR-0080 naming feature 279 separate and not decided
  there; the Arabic equivalent appears nowhere
  governing a published agent surface. No earlier
  record governs publishing an agent in brief, so this
  is not an elaboration and no second governing copy
  is created; the neighbouring fragments it must
  respect are enumerated in Scope below)
- Owner: Nero (DreamScape Studio)
- Scope: the shape of publishing one of the owner's
  agents as a web app page or an embeddable widget in
  the complete version — a named, immutable version
  (ADR-0079) served from hosting the owner controls,
  reachable by the people the owner chooses. Out of
  scope: a public agent marketplace (feature 276,
  hard, deferred); the full Majlis web app
  (ADR-0068); and trying a draft before publishing
  (ADR-0080). Overlap declared, thirteen co-governing
  fragments enumerated for re-check on supersession:
  ADR-0079 immutable versions — publishing names an
  exact version, editing makes a new one, unpublishing
  is exact and audited; ADR-0014 owner-only decisions
  — publishing and unpublishing are owner acts, never
  an agent's; ADR-0024 per-tool permission — a
  published agent faces the same Allow/Ask/Block
  gates, publishing widens nothing; ADR-0010 decision
  inbox — approvals asked by a published agent are
  real decisions, never fake-resolved because a
  visitor is waiting; ADR-0058 share only what is
  needed — the published surface carries the minimum,
  no room content, owner email, or private knowledge
  by default; ADR-0057 email hidden — the owner's
  email never appears on the published page; ADR-0061
  encrypted keys — secrets are never in the page,
  widget code, or logs; ADR-0005 Simple and Pro — the
  published state is plain in Simple exactly as in
  Pro; ADR-0028 one home — one publishing surface, no
  per-screen publish copies drifting apart; ADR-0077
  discoverable Agent Card — a published page is a
  usable surface, a card is a declaration, never
  conflated; ADR-0016 zero owner operating cost and
  ADR-0072 free self-hosting — hosting is the owner's,
  never a Majlis-operated service or bill; ADR-0044
  internal skill marketplace — publishing an agent is
  not listing it for sale or install.
- Staleness trigger: re-check this record at the first
  published agent page or embed, the first visitor
  conversation, the first product-text claim about
  publishing an agent, or the first proposal for a
  public listing — whichever comes first.
- Supersedes: none. Superseded by: none.

## Context

The census marks feature 279, Publish agent as web
app or embed, buildable for personal use and missing
at the reference application; the reference examples
are publish/embed surfaces in other products,
reference only, not adopted, and no competitor design
or wording is taken from them (ADR-0018). An owner who
tuned an agent may want friends or visitors to use it
from a page, without handing them the whole Majlis.
The dishonest version is equally familiar — a publish
button that quietly makes the agent public to the
world, leaks the owner's rooms or email into the page,
spends the owner's plan without saying so, or turns
into a marketplace listing nobody decided.

The tree today does not demonstrate this, and the
limit is stated plainly. Measured 2027-01-01: 66 Dart
files in tree/app/lib, and no publish or embed surface
among them (the two "embed" hits are comments about
error text and widget layout). This is governing
design, not demonstrated behaviour, and product text
must not claim publishing an agent until a real named
version is shown published to an owner-controlled
page, labelled, and unpublished again.

Limits declared, not discovered later. Publishing is
an owner act naming an exact version (ADR-0014,
ADR-0079), served from hosting the owner controls,
never a Majlis-operated hosted service and never a
public marketplace listing (feature 276 stays
deferred). Who may reach the page — named people, a
link the owner shares, or open — is chosen by the
owner and labelled plainly in Simple exactly as in
Pro (ADR-0005); the default is never open to the
world by silence. A published agent faces the same
per-tool gates and decision inbox as in the app
(ADR-0024, ADR-0010); a visitor's request grants no
permission. The surface carries the minimum: no room
content, private knowledge, owner email, or secrets
in the page or widget (ADR-0058, ADR-0057, ADR-0061).
What visitor use spent of the owner's own platform
plan is declared where known, labelled not known
where not, and a cap the owner sets stops it visibly
— publishing is not free by magic. Unpublishing
stops the surface and is audited; it never deletes
the agent or its history.

Design still owed, none invented here: the hosting
form (owner's relay, own account, or exported page),
visitor identity or anonymity, conversation retention
on the published surface, abuse and rate limits, and
how a friend's agent is published beside the owner's
own.

## Alternatives considered

The alternatives below are shapes assessed against
those constraints; the record does not claim each was
formally debated.

1. **No publishing; agents only inside Majlis** —
   rejected: the census puts publishing in the
   complete version, and owners will route around it
   with screenshots and shared logins.
2. **Publish means public marketplace listing** —
   rejected: feature 276 is hard and deferred; a
   listing nobody decided is scope smuggled in.
3. **Published agent bypasses permission gates for
   visitors** — rejected: then publishing is a
   privileged door pointed at strangers.
4. **Majlis hosts published agents centrally** —
   rejected: that is the hosted service ADR-0016 and
   ADR-0072 refuse, with the owner's bill attached.
5. **Owner publishes a named version to hosting they
   control, audience chosen and labelled, same gates,
   unpublish exact** — chosen.

## Decision

Majlis ships publishing an agent as a web app or
embed in the complete version — with the recorded
limits, that publishing and unpublishing are owner
acts naming an exact version, that the surface is
served from hosting the owner controls and is never
a public marketplace listing or a Majlis-hosted
service, that the audience is owner-chosen and
labelled in Simple exactly as in Pro with no open
default by silence, that a published agent faces the
same per-tool gates and real decision inbox, that
the surface carries the minimum with no room content,
owner email, or secrets, that visitor spend of the
owner's plan is declared or labelled not known under
an owner cap, that this is governing design not yet
demonstrated (66 Dart files, no publish surface), and
that no publishing claim may appear in product text
until a real named version is shown published to an
owner-controlled page, labelled, and unpublished
again (owner: Nero, 2026-12-23).

## Consequences

Easier:

- A tuned agent reaches the people the owner chose,
  without handing over the whole team or rooms.
- "The published agent" names an exact version, so a
  visitor's report is comparable instead of folklore.

Harder:

- A public-facing surface needs abuse, rate-limit,
  and retention answers before it is safe to open.
- The audience label must stay honest forever,
  against every pressure to make published mean
  public by default.

Watched (evidence that would reopen this record):

- First published page: audience labelled as chosen,
  or open by silence?
- First visitor conversation: same gates and real
  approvals, or waved through for a stranger?
- First unpublish: surface stopped and audited, or
  still answering somewhere?
- First proposal for a public listing: returned to
  the owner as the deferred feature 276 decision, or
  smuggled in as a publish option?

Publishing, audience labelling, gating, and
unpublishing behaviour are NOT TESTED until shown
working. Device behaviour is NOT TESTED.
