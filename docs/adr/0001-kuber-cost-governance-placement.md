# ADR 0001: Where the Kuber cost-governance work lives, and a P0 budget slice

- **Status:** Proposed (decision made by Shailesh on 2026-11-29; this document still needs his sign-off)
- **Date:** 2026-11-29
- **Decision:** D9
- **Deciders:** Shailesh Chaskar (product owner), Chanakya (orchestrator)
- **Sign-off:** pending, issue [#4](https://github.com/Shaileshchaskar81/explore-azure2027/issues/4)
- **Signed off by / on:** not yet signed off

## Context

The Kuber agent (`.claude/agents/kuber-cost-governance.md`) builds an Azure cost-governance capability: budgets, Action Group alert routing, a Python remediation Function with tag-based safety checks, dry-run in nonprod and notify-only in prod. In the platform plan Kuber is the FinOps agent (E11, phase P5).

Three things conflict with the current state:

1. Its design assumes separate nonprod and prod subscriptions. There is one `Pay-As-You-Go` subscription (section 10).
2. It writes `README.md` and `docs/*` at the repo root, which would overwrite project files.
3. It settles Terraform (D4) and Python (D5) before their ADRs.

Separately, the subscription has no budget or cost alert (R4), and P0 is about to deploy AI and compute resources.

## Decision

1. **Own folder.** All Kuber output lives under `cost-governance/` in this repo, including its README and docs (`cost-governance/README.md`, `cost-governance/docs/`). Kuber never writes outside that folder.
2. **One subscription, separated by resource group.** "nonprod" and "prod" map to resource-group scopes inside `Pay-As-You-Go`, not to subscriptions. RBAC that the design scoped to a subscription is scoped to the target resource groups instead.
3. **P0 budget slice (notify-only).** Before any other P0 resources are deployed, deliver only:
   - a monthly subscription budget with Actual 50/80/100% and Forecasted 100/110% thresholds;
   - one Action Group with an email receiver.

   No Function and no remediation in P0. The rest of Kuber's v2 scope (Function, safety checks, dry-run, RBAC custom role, remote backend) stays in E11 / P5.
4. **IaC and language.** The P0 slice may be written in Terraform as Kuber specifies, but it is **provisional until the D4 and D5 ADRs are decided**. If D4 picks Bicep, the slice is ported.

## Consequences

- R4 (no budget alert) is closed as soon as the slice is applied. Applying it needs Shailesh's explicit approval.
- R6 (Kuber file clashes) is mitigated by the folder boundary.
- The Kuber agent file gets a "Placement (ADR 0001)" section that overrides its subscription and path assumptions.
- R5 (single subscription) remains open. Resource-group isolation is weaker than subscription isolation; revisit before P6.
