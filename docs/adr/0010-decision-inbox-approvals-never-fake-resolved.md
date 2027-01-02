# ADR-0010: Approvals live in a decision inbox and are never fake-resolved

- Status: accepted (governing)
- Decision date: 2026-12-23
- Record written: 2027-01-01 (tenth record under the
  `architecture_decision_records` rule in CONTRIBUTING.md; written
  retrospectively for an already-made decision, so the context below
  is reconstructed from project records — `docs/PROJECT-PLAN.md` and
  the shipped decision-inbox code — not from memory alone, and it
  does not claim a formal debate took place)
- Owner: Nero (DreamScape Studio)
- Scope: how a decision an agent is waiting on reaches the human
  and how it leaves the queue: pending approvals surface in one
  decision inbox at `/activity/approvals`, each with who requested
  it, its detail, its urgency, and its evidence label when the
  caller has proof to show, and exactly two exits — approve or
  reject. A decision leaves the queue only after the approve/reject
  handling reports success; a false result or a throw keeps it
  queued, nothing is removed optimistically, and with no resolver
  capable of settling it the inbox reports unresolved rather than
  claiming the decision was handled. Out of scope: which agent
  actions require approval in the first place (the permissions and
  delegation rules), the relay/agent ingest that will record real
  approval events, and any auto-approval policy, which returns only
  by a new owner decision.
- Staleness trigger: re-check this record at the first real
  approval event recorded by relay/agent ingest, at the first
  proposal to auto-approve any decision class, at the first
  decision needing an exit other than approve/reject, or at the
  first on-device approvals session — whichever comes first.
- Supersedes: none. Superseded by: none.

## Context

The project plan preserved on 2026-12-23 names permissions,
delegation, and approvals as one of the product's governing areas
(`docs/PROJECT-PLAN.md`, feature areas). Agents work app-closed
(ADR-0007) and are connected by the user with per-agent limits
(ADR-0008), so work regularly reaches a point only the human may
decide: spend, publish, delete, widen a limit. Those moments need
one place to wait that the human can trust, because a decision
surface that lies — showing handled what was not, or empty what
failed to load — destroys the approval gate it exists to provide.

The shipped shape is a queue, not a chat prompt. The decision
inbox widget (`tree/app/lib/features/design/decision_inbox.dart`)
owns no state and invents no decisions: the caller passes real
pending decisions and removes one only after its own approve/reject
handling succeeds. Each decision carries who is waiting, the
detail, an urgency whose label is never colour alone, and an
optional evidence label — state is a claim with evidence, so a
request can carry the proof the decider should see, and null means
the caller honestly has none. An empty queue shows an honest empty
state; a load failure shows the localised error, never a fake
empty inbox.

The screen that owns the queue
(`tree/app/lib/features/design/decision_inbox_screen.dart`) runs
the caller's async handler and removes a decision only when the
handler reports true. While one decision is in flight all actions
disable, so double submission is impossible from this surface. The
router (`tree/app/lib/features/routing/majlis_router.dart`) wires
the resolvers: an explicit resolver wins; otherwise a
resolve-capable repository auto-supplies one that persists the
outcome before reporting true — the shipped durable default does —
and with neither, resolution reports false and the decision stays
queued. Pending approvals are approval-kind activity events on the
approvals screen; the shipped default starts honestly empty until
relay/agent ingest records real ones, and sample approvals are
never seeded.

The limits are part of the decision. The inbox guarantees honest
queue behaviour, not that the right actions ask for approval:
which actions are gated is the permissions rules' job, still being
built. No real approval has yet flowed through ingest, so the
end-to-end path — agent asks, human decides, agent resumes — is
NOT TESTED. The evidence label is caller-supplied; the inbox
displays proof, it does not verify it.

## Alternatives considered

The alternatives below are the shapes assessed against those
constraints; the record does not claim each was formally debated.

1. **Approvals as chat messages the agent waits on** — rejected:
   a decision buried in a conversation scrolls away, has no queue
   state, and cannot show pending count or evidence uniformly;
   app-closed work (ADR-0007) needs decisions to wait somewhere
   durable and countable, not in a transcript.
2. **Optimistic removal — tap approve, card disappears, settle in
   the background** — rejected: if settling then fails, the inbox
   has claimed a decision was handled when it was not, which is
   exactly the lie an approval gate must never tell; removal is
   earned by reported success only.
3. **Auto-approve low-urgency decisions after a timeout** —
   rejected: silence is neither consent nor refusal; a timeout
   that approves converts the human's absence into permission for
   spend, publishing, or deletion. Any auto-approval class returns
   only by a new owner decision naming it.
4. **Seed sample approvals so the surface never looks empty** —
   rejected: invented pending decisions train the human to distrust
   the queue and can be approved by reflex; the shipped default
   starts honestly empty and sample approvals are never seeded.
5. **One decision inbox, evidence shown, exactly approve/reject,
   removal only on reported success, unresolved reported honestly,
   limits declared** — chosen.

## Decision

Pending approvals live in one decision inbox at
`/activity/approvals`, each showing who requested it, its detail,
its urgency, and its evidence label when proof exists, with
exactly two exits — approve or reject — and a decision leaves the
queue only after the handling reports success, a false result or a
throw keeping it queued and an incapable resolver reporting
unresolved rather than a fake resolution, with the recorded
limits, that which actions require approval is governed elsewhere
and still being built, that no real approval has yet flowed
through relay/agent ingest so the end-to-end path is NOT TESTED,
and that the inbox displays caller-supplied evidence without
verifying it, stated wherever the approvals claim is described
(owner: Nero, 2026-12-23).

## Consequences

Easier:

- The human has one countable place where waiting decisions live,
  with evidence attached, instead of hunting transcripts across
  agents that work while the app is closed.
- The never-fake-resolved rule makes the queue state trustworthy:
  what is gone was settled, what remains still needs a decision,
  and an empty inbox means empty, not failed.
- The resolver seam lets storage grow underneath — stub, durable
  repository, later ingest — without the surface changing its
  honesty contract.

Harder:

- Every gated action must be modelled as a decision with a
  requester, detail, and ideally evidence; actions that cannot
  state their proof arrive with a null evidence label and are
  harder to decide well.
- A decision whose handler keeps failing stays queued forever
  until the failure is fixed; there is no dismiss exit by design,
  so failure surfacing must stay loud.
- The two-exit shape will strain against decisions that genuinely
  need amend-or-defer; adding an exit is a new record, not a quiet
  third button.

Watched (evidence that would reopen this record):

- First real approval recorded by relay/agent ingest: does the
  agent resume correctly on approve and stop correctly on reject,
  end to end?
- First proposal to auto-approve any class: named class, named
  risk, new owner decision — never a timeout default.
- First decision needing a third exit: amend, defer, or escalate
  shapes assessed against the two-exit honesty contract.
- First on-device approvals session: count, urgency labels, and
  evidence readable in RTL and at large text sizes?

Whether this record discipline changes outcomes in practice is
NOT TESTED until the watch items above are revisited against it.
The end-to-end approval path through ingest, on-device behaviour,
and human translation review of the inbox copy are also
NOT TESTED.
