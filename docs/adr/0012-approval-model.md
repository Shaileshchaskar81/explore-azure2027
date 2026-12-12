# ADR 0012: Approval model for remediation

- **Status:** Accepted
- **Date:** 2026-12-12
- **Decision:** D7
- **Deciders:** Shailesh Chaskar (product owner)
- **Sign-off:** signed off, issue [#35](https://github.com/Shaileshchaskar81/explore-azure2027/issues/35)
- **Signed off by / on:** Shailesh Chaskar, 2026-12-12

## Context

From phase P4 the platform may change things in Azure (restart, scale, roll back). The PRD says no change runs without a recorded approval (FR-22, SM-3). The PRD also warns that one person is the builder, the user and the only approver, so approval can turn into clicking yes to your own request (risk R7, PRD open question 1).

We cannot add a second human. We can make the approval specific, hard to do by accident, and impossible for an agent to give.

## Options considered

| Option | For | Against |
|---|---|---|
| **A. One approval for every fix** | Simple | A restart in `dev` gets the same ceremony as a rollback in `prod`, so it becomes a reflex |
| **B. Two tiers: one approval, plus a short wait for riskier fixes** | Friction matches risk; one person can run it; easy to explain | Needs the tier rules written down |
| **C. Auto-run low-risk fixes** | Fastest | Breaks SM-3 (zero fixes without approval) and the project's core promise |
| **D. Two approvers** | Real separation of duties | There is only one human |

## Decision

Use **option B**.

1. **No fix ever runs without an approval.** There is no automatic tier.
2. **An approval covers one exact proposal.** It is tied to the target, the action, its settings and an expiry time. If any of these change, the approval no longer applies.
3. **Only a signed-in human can approve.** An agent, a tool result or text from outside cannot (AD-9). The approval carries the approver's Entra ID identity, whichever channel they used (Slack button, approval page or editor).
4. **Two tiers.**
   - **Tier 1, single approval:** a restart, or a scale change inside set limits, on one resource in `dev` or `test`.
   - **Tier 2, approval plus a 5-minute wait:** a rollback, anything in `prod`, or anything touching more than one resource. The proposal shows a countdown and can be cancelled until it ends.
5. **The proposal must show:** what will change, why, the expected effect, how to undo it, and the result of a dry run where one exists.
6. **Approvals expire after 30 minutes** and work once only.
7. **The remediation service checks for itself** (AD-5): the approval exists, matches, has not expired or been used, the kill switch is off, and the action is inside its allowed limits. It does not trust the agent's word.
8. **Recovery is checked** against the service objective (FR-24). If it has not recovered, the incident stays open and a rollback is proposed as a new request.
9. **Every step is written to the audit store** (ADR 0011): proposal, approval, wait, run, result. Records are added only, never changed.
10. **If you are unavailable, nothing runs.** There is no delegate and no automatic approval. The platform stays read-only.

## Consequences

- Self-approval is still possible, because you are the only human. The proposal detail, the tier 2 wait and the audit trail are the controls, and they are weaker than two people.
- The exact tier rules and limits are finalized in the P4 stories and reviewed then.
- Slack (ADR 0003, not yet signed off) is only one way to deliver the request. The approval itself is checked by our own API, so the model does not depend on that choice.
- Risk R7 stays open but is reduced, and PRD open question 1 is answered by this record.
