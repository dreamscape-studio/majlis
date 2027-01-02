# ADR-0016: Zero owner operating cost — a download, not a hosted service

- Status: accepted (governing)
- Decision date: 2026-12-23 (owner decisions at 00:19 and
  00:21 that day, carried in the vision cost model and
  publication path since; the feature-census admission test
  applied the same day is implementation of this decision,
  not a new one)
- Record written: 2027-01-01 (sixteenth record under the
  `architecture_decision_records` rule in CONTRIBUTING.md;
  written retrospectively for an already-made decision, so
  the context below is reconstructed from project records —
  the vision cost model, publication path, and census scope
  in docs/APP-VISION.md, the capacity arithmetic in
  docs/FREE-RELAY-CAPACITY.md, and the open-decisions line
  in README.md — not from memory alone, and it does not
  claim a formal debate took place)
- Owner: Nero (DreamScape Studio)
- Scope: who pays to run Majlis, and therefore what may be
  admitted into the product. The owner operating cost is
  zero: Majlis is a downloadable copy each user runs on
  their own device or their own free account, data stays
  with the user, and no feature may create a recurring
  hosting, provider, media, marketplace, or support-infrastructure
  bill for the owner. This is an admission test, not a
  preference: of the 38 hard census features, the 17 that
  need no hosted server and no owner operating cost are in
  the complete version (ADR-0004), and the 21 deferred with stated reasons — mostly
  continuous operation, a provider bill, or a hosted
  service, some enterprise need, closed-platform limits,
  or store review — return only
  by a new owner decision. Income, when it comes, is from
  selling the copy or a paid deeper-features version, never
  from operating people's accounts; there is no hosted
  subscription service in the current plan, and the owner's
  private copy is likewise deferred. Out of scope: the
  relay's shape (ADR-0003), local accounts (ADR-0008), the
  licence (ADR-0001), what Simple hides (ADR-0005 — if paid
  deeper features ever meant paid Pro, that record's
  staleness trigger fires), and the
  still-open price, payment route, and support limits,
  which this record does not decide.
- Staleness trigger: re-check this record at the first
  feature proposal that needs an owner-paid server, provider,
  or continuous operation, at the first free-tier terms or
  limits change that breaks the user's own-account route,
  at the first price or payment-route decision, at the
  first hosted-service or subscription proposal, or at the
  first support load that behaves like an operating cost —
  whichever comes first.
- Supersedes: none. Superseded by: none.
- Elaborated by: ADR-0072 (free self-hosting).
- Elaborated by: ADR-0064 (the agents-on-own-plans
  fragment above, elaborated 2027-01-01;
  this record remains an originating governing
  record for that clause).

## Context

A hosted service would make the owner pay for other
people's usage,
and a hosted agent-team service bills its operator for every
user, every message, and every stored byte, forever. The
vision cost model answers by removing the operator from the
running product entirely: owner cost zero in the download
and self-hosting model, each user runs their own copy and
bears their own device or free service, and income comes
from selling the copy or a paid deeper-features version, not
from running people's accounts. There is no hosted
subscription service in the current plan; it was deferred by
owner decision on 2026-12-23, together with the owner's
private copy, and neither returns except by a new owner
decision. Publishing itself remains the owner's decision
alone.

The decision is load-bearing because it filters the feature
census. The complete version admits the 17 hard features
that need no hosted server and no owner operating cost, and
defers the 21 whose reasons are mostly this decision in
different clothes: an agent phone number and a computer per
agent are a provider bill; voice and video rooms, recorded
meetings, and a meeting notetaker are media infrastructure
with continuous operation; per-person and per-workspace
subscriptions, prepaid credits, and per-agent-hour billing
are the hosted-service model itself; creator agent sales, a
revenue dashboard, and a public marketplace need operation,
review, and payments. Each deferred feature is named with
its reason in the vision census, none dropped silently,
so the cost line is
visible in the scope rather than discovered in a bill.

Capacity arithmetic shows the model can hold without the
owner in the loop. The optional relay runs on the user's
own free account (ADR-0003): at the recorded assumptions a
small user fits roughly 250 monthly-active users per free
account, a medium
user 66, a heavy user 10, against a 100,000-request daily
free limit — and the local copy without a relay has no user
limit at the owner at all, because every user runs their
own. Large files stay outside the relay, messages stay small
text, and old material is archived and compressed, so the
free route is protected by shape, not by hope.

The limits are part of the decision. Zero owner operating
cost is not zero cost: the user pays in setup effort, in
their device, and in the limits of whatever free service
they choose, and self-setup is harder than a ready hosted
service, answered only by guided one-step connection.
Free-tier limits and commercial terms change, and the
vision itself requires re-checking them before any launch
that is sold; a terms change can break the user's route
through no fault of the product. The model also refuses
whole feature classes users may ask for — hosted convenience,
subscriptions, a public marketplace — until the owner
decides otherwise, and it leaves price, payment route, and
support limits undecided: README.md still lists them as open
owner decisions, so no price or payout claim may be read
into this record. Finally, selling a copy still creates
support expectations, and support time is a real cost even
when servers are not; the record governs operating cost,
not the owner's hours.

## Alternatives considered

The alternatives below are the shapes assessed against those
constraints; the record does not claim each was formally debated.

1. **Hosted subscription service** — rejected: the owner
   would pay continuously for every user's running costs
   and carry accounts, billing, and uptime; deferred by
   owner decision on 2026-12-23, returning only by a new
   owner decision.
2. **Owner-operated free service, monetised later** —
   rejected: free to users is not free to run; the bill
   arrives before the income, and a later paywall would
   strand the users the free service attracted.
3. **Admit every census feature and absorb the cost** —
   rejected: the 21 deferred features are deferred precisely
   because they need continuous operation or a provider
   bill; admitting them breaks the zero-cost line the
   complete version is scoped by.
4. **Owner's private copy first, public version later** —
   rejected: deferred by the same 2026-12-23 decision; the
   focus is the downloadable copy for people with
   self-service accounts and self-connected agents.
5. **Downloadable copy, zero owner operating cost, user
   runs their own, income from selling the copy or deeper
   features, cost as a feature-admission test, limits
   declared** — chosen.

## Decision

Majlis is a downloadable copy each user runs on their own
device or their own free account with zero owner operating
cost, no feature may create a recurring hosting, provider,
media, marketplace, or support-infrastructure bill for the
owner, the cost line is a feature-admission test that admits
the 17 hard features needing no hosted server or owner cost
and defers the 21 with stated reasons, mostly continuous
operation or a provider bill and some enterprise need,
closed-platform limits, or store review, returning only by a new owner
decision, income comes from selling the copy or a paid
deeper-features version and never from operating people's
accounts, and there is no hosted subscription service and no
owner private copy in the current plan, with the recorded
limits, that zero owner cost is not zero cost because the
user pays in setup effort, device, and free-service limits,
that free-tier terms and limits change and must be re-checked
before any sold launch, that whole hosted feature classes
stay refused until the owner decides otherwise, that price,
payment route, and support limits remain open owner decisions
this record does not decide, and that support time is a real
cost this record does not govern, stated wherever the cost
model or a deferred feature is described (owner: Nero,
2026-12-23).

## Consequences

Easier:

- The product can grow users without growing a bill: every
  user runs their own copy, so adoption is not a cost risk.
- Scope arguments have a test, not a taste: a feature that
  needs the owner to operate or pay is deferred with its
  reason named, however attractive it is.
- No accounts, billing, or uptime duty sits with the owner,
  matching the local-account and own-account relay records.

Harder:

- Setup effort moves to the user, and guided connection has
  to carry weight a hosted signup would have carried.
- Free services the user depends on can change limits or
  terms, and the product must absorb or route around that
  without an owner-operated fallback.
- Whole feature classes stay out — subscriptions, public
  marketplace, media rooms — even when users ask, until a
  new owner decision reopens them.

Watched (evidence that would reopen this record):

- First feature proposal needing an owner-paid server,
  provider, or continuous operation: deferred by this
  record, or a new owner decision with the bill named?
- First free-tier terms or limits change breaking the
  user's own-account route: routed around, or does the
  model need an owner-operated piece?
- Price and payment-route decision: does selling the copy
  stay inside this record, and what support limit comes
  with it?
- Support load in practice: does owner time behave like an
  operating cost the record refused to count?
- First hosted-service proposal: judged as a new decision
  superseding this record, never as a quiet addition?

Whether the zero-cost model holds at real user scale, whether
users complete self-setup unaided, and what support actually
costs in owner time are NOT TESTED until real users run real
copies. Free-tier durability and device behaviour are also
NOT TESTED.
