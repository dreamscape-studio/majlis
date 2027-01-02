# ADR-0076: MCP server registry in the complete version — a discoverable list of tool servers the owner can inspect before connecting, listing labelled never as trust, connecting an owner act through the same permission gates, governing design not yet demonstrated

- Status: accepted (governing)
- Decision date: 2026-12-23 (the app vision of that
  day puts all 239 buildable features of the 279-feature
  census inside the one complete version, 256 of 279;
  the MCP server registry is one of the buildable 239.
  Its census neighbours are feature 271 SDKs, buildable
  and already governed by ADR-0075, and feature 273
  discoverable Agent Card, buildable and separate, not
  decided here)
- Record written: 2027-01-01 (seventy-sixth record
  under the `architecture_decision_records` rule in
  CONTRIBUTING.md; written retrospectively for an
  already-made decision, reconstructed from
  docs/APP-VISION.md and docs/FEATURE-CENSUS.md
  feature 272 MCP server registry — buildable for
  personal use, missing at the reference application,
  reference only and not adopted — not from memory
  alone, and it does not claim a formal debate took
  place. Before writing, every prior record body,
  ADR-0001 to ADR-0075, was searched in English and
  Arabic for this decision: "MCP" appears only in
  ADR-0075 naming feature 272 separate, "registry"
  appears only for the locale registry in ADR-0012,
  a one-home registry in ADR-0028, and ADR-0075
  naming this feature, and the Arabic
  equivalents appear nowhere governing a tool-server
  list. No earlier record governs the MCP server
  registry in brief, so this is not an elaboration
  and no second governing copy is created; the
  neighbouring fragments it must respect are enumerated
  in Scope below)
- Owner: Nero (DreamScape Studio)
- Scope: the shape of the MCP server registry in the
  complete version — a discoverable list of tool
  servers with publisher, licence, tools offered, and
  data each tool touches, inspectable before any
  connection. Out of scope: the discoverable Agent Card
  (feature 273, separate); which registry source or
  sources ship first, design still owed below and not
  invented here; and any hosted marketplace, paid
  placement, or usage billing, which ADR-0016 refuses.
  Overlap declared, ten co-governing fragments
  enumerated for re-check on supersession: ADR-0018
  reuse only under licence — a listed server's licence
  is shown before connecting, reference registries are
  ideas only; ADR-0024 per-tool permission — every tool
  of a connected server gets Allow, Ask, or Block;
  ADR-0010 decision inbox — connecting never
  fake-resolves an approval; ADR-0061 encrypted keys —
  server credentials live in the key-store boundary,
  never plain files; ADR-0058 share only what is
  needed — each tool declares the minimum it receives;
  ADR-0005 Simple and Pro — what a server can do is
  plain in Simple exactly as in Pro; ADR-0028 one
  home — one registry statement, no per-surface lists
  drifting apart; ADR-0006 sealed envelope — a listed
  or connected server never receives sealed content the
  owner did not route to it; ADR-0016 zero owner
  operating cost — no paid placement, ranking sold, or
  usage bill for browsing the list; ADR-0033 kill
  switch — disconnecting is one owner act that severs
  the route to a server.
- Staleness trigger: re-check this record at the first
  listed server, the first owner connection from the
  registry, the first delisted or compromised server,
  or the first product-text claim about the registry —
  whichever comes first.
- Supersedes: none. Superseded by: none.

## Context

The census marks feature 272, MCP server registry,
buildable for personal use and missing at the reference
application; the reference example is reference only,
not adopted, and no competitor design is taken from it
(ADR-0018). Agents need tools, and owners need a way
to find tool servers without pasting unknown endpoints
from the internet. The dishonest version is equally
familiar — a registry that reads as endorsement:
listed means safe, ranking means quality, one click
connects with broad permissions, and a compromised or
abandoned server stays listed as if nothing changed.

The tree today does not demonstrate this, and the limit
is stated plainly. Measured 2027-01-01: 66 Dart files
in tree/app/lib, and the only "registry" named for
tree/app/lib is the locale registry — no MCP client, no server
list, no discovery surface. This is governing design,
not demonstrated behaviour, and product text must not
claim an MCP server registry until a real server is
shown listed, inspected, and connected by the owner
through the permission gates.

Limits declared, not discovered later. Listing is
never trust: every entry is labelled with publisher,
licence, tools offered, and data touched, and the
label says plainly that Majlis has not vouched for it
unless a named check actually ran. Connecting is an
owner act, never automatic, and each tool then faces
Allow, Ask, or Block with budget and audit (ADR-0024).
A server receives only the minimum its named purpose
needs (ADR-0058) and never sealed content the owner
did not route to it (ADR-0006). Credentials for a
server live in the encrypted key-store boundary
(ADR-0061). A delisted, abandoned, or compromised
server is labelled as such where the owner sees it,
and disconnecting is one owner act that severs the
route (ADR-0033). No paid placement, no ranking sold,
no usage bill for browsing the list (ADR-0016).

Design still owed, none invented here: which registry
source or sources ship first, how entries are verified
or signed, update and delisting cadence, and how a
locally added server is labelled beside listed ones.

## Alternatives considered

The alternatives below are shapes assessed against
those constraints; the record does not claim each was
formally debated.

1. **No registry; paste endpoints by hand** — rejected:
   discovery becomes copying unknown endpoints with no
   licence, tool, or data declaration to inspect.
2. **Curated store presented as safe** — rejected:
   listing dressed as endorsement is a trust claim
   nobody measured, and paid placement follows.
3. **Auto-connect recommended servers** — rejected:
   connecting is an owner act; a recommendation must
   never widen permission by itself.
4. **Discoverable registry, listing labelled never as
   trust, owner connects through the same gates** —
   chosen.

## Decision

Majlis ships an MCP server registry in the complete
version — with the recorded limits, that listing is
labelled never as trust or endorsement, that every
entry shows publisher, licence, tools, and data
touched before connecting, that connecting is an owner
act and each tool faces Allow, Ask, or Block with
budget and audit, that a server receives only the
minimum for its named purpose and credentials stay in
the key-store boundary, that delisted or compromised
servers are labelled where the owner sees them, that
Simple shows what a server can do exactly as Pro,
that this is governing design not yet demonstrated
(66 Dart files, locale registry only, no MCP surface),
and that no registry claim may appear in product text
until a real server is shown listed and connected
through the gates (owner: Nero, 2026-12-23).

## Consequences

Easier:

- Finding a tool server becomes inspectable discovery
  instead of pasting unknown endpoints.
- The permission story stays one story for listed,
  local, and hand-added servers alike.

Harder:

- A list ages; delisting and compromise labelling need
  a cadence somebody actually runs.
- "Listed, not vouched" must stay plain in the UI
  forever, against every pressure to imply safety.

Watched (evidence that would reopen this record):

- First listed server: publisher, licence, tools, and
  data shown, or a bare name?
- First connection: owner act through the gates, or
  one click with broad permission?
- First compromised server: labelled and severable,
  or quietly still listed?

Registry listing, owner connection, delisting labels,
and per-tool gating are NOT TESTED until shown
working. Device behaviour is NOT TESTED.
