# ADR-0001: Dual licence — AGPL-3.0 plus commercial, contributions under a CLA

- Status: accepted (governing)
- Decision date: 2026-12-30
- Record written: 2027-01-01 (first record under the
  `architecture_decision_records` rule in CONTRIBUTING.md; written
  retrospectively for an already-made decision, so the context below
  is reconstructed from project records, not from memory alone)
- Owner: Nero (DreamScape Studio)
- Scope: `LICENSE`, `README.md` (Licence section), `CONTRIBUTING.md`
  (CLA section), and every source file distributed from this
  repository. Third-party components are out of scope; they keep
  their own licences (`tree/docs/THIRD-PARTY-LICENCES.md`).
- Staleness trigger: re-check this record at the first commercial
  licence request, the first external contribution, or the
  price/payout decision — whichever comes first.
- Supersedes: none. Superseded by: none.

## Context

Majlis was about to become a public repository (created public
2026-12-30 with the owner's approval) while its licence was still an
open owner decision. Constraints at the time:
no payout route yet, a complete
downloadable version as the goal, self-service local accounts with an
optional free relay on the user's own account, and a wish for the
project to stay open without giving away a closed hosted-service
business built on it. Price and payout were explicitly left open, so
the licence had to keep a future commercial path possible without
deciding it.

## Alternatives considered

The alternatives below are the licence shapes assessed against those
constraints; the record does not claim each was formally debated.

1. **MIT / permissive only** — rejected: anyone could take Majlis,
   close their modifications, and sell a hosted service competing
   with the project, with nothing returning. It also removes the
   commercial-licence path entirely, since nobody needs to buy what
   MIT already grants.
2. **GPL-3.0 only** — rejected: GPL copyleft triggers on
   distribution, not on offering the software as a network service,
   so a modified hosted Majlis could stay closed. That is exactly
   the use this project most needs to keep open, because a relay /
   hosted deployment is part of the design.
3. **AGPL-3.0 only, no commercial licence** — rejected: it keeps
   everything open but leaves organisations that cannot comply with
   AGPL no lawful way to use Majlis, and leaves the studio no
   licensing revenue path while price/payout are undecided.
4. **Proprietary / closed source** — rejected: contradicts the
   public-repository decision and the trust model of a self-hosted,
   end-to-end-encrypted agent app whose users must be able to audit
   what runs their agents.
5. **AGPL-3.0 + separate commercial licence + CLA** — chosen.

## Decision

Majlis is dual-licensed under AGPL-3.0 for open use and a separate
commercial licence from DreamScape Studio for use without AGPL
obligations, with contributions accepted under a CLA that lets the
studio offer contributions under both licences while contributors
retain their rights (owner: Nero, 2026-12-30).

## Consequences

Easier:

- The code can be public, auditable, and self-hostable today without
  surrendering a future commercial path.
- A hosted fork must either publish its modifications (AGPL network
  clause) or come to the studio for a commercial licence.
- The CLA keeps dual licensing legally possible as outside
  contributions arrive; without it, each contribution would be
  AGPL-only and could not be relicensed commercially.

Harder:

- AGPL deters some adopters and app-store / enterprise policies;
  that friction is accepted, not accidental.
- Every dependency and asset must be licence-checked for AGPL
  compatibility before it ships; licence work is a permanent gate,
  not a one-time choice.
- The CLA is a barrier for casual contributors and must be explained
  in CONTRIBUTING.md, not buried.
- Dual licensing only works while the studio actually holds the
  rights: any contribution accepted outside the CLA, or any
  third-party code copied in without a compatible licence, breaks
  the model silently.

Watched (evidence that would reopen this record):

- First commercial licence request: is the dual offer real, priced,
  and answerable, or only text in the README?
- First external contribution: does the CLA flow work without
  losing the contributor?
- Price/payout decision: if Majlis is settled as free/open with no
  commercial intent, the commercial half of this record should be
  superseded rather than left as decoration.
- Any dependency whose licence is incompatible with AGPL entering
  the shipped tree.

Whether this record discipline changes outcomes in practice is
NOT TESTED until the watch items above are revisited against it.
