# Project status: Azure AI-Powered SRE Multi-Agent Platform

**Week of 2026-11-29** · Phase P0 (Foundations) · Health: 🟡 Amber

**Progress:** The P0 scaffold (Chanakya, BMAD v6.12.4, brief, ADRs 0001–0002) is in PR #1, so story 1.1 is in review. The project context is confirmed: one Pay-As-You-Go subscription with environments split by resource group, Central India, data kept in India, a team of one, and a pilot sample app on Container Apps with fault injection. Decisions so far:
- **ADR 0001 (D9):** Kuber's work lives under `cost-governance/`. A notify-only budget alert (story 1.2) is deployed first, at **US$25/month**.
- **ADR 0002 (A3): Build.** This is an AgentOps capstone (AI-103 then AI-500; capstone A/B/C mapped to P1–P2, P3–P4, P5–P6), and the learning goals are PRD requirements.
- **ADR 0003 (channels):** paging is **PagerDuty Free**. ChatOps and approvals use one **Azure Bot Service bot: Slack first, Web Chat as the fallback, Teams-ready**. Total channel cost is $0. The P2 exit criterion now reads "Slack user asks an incident question and gets an answer citing runbook/RCA sources (Teams-ready bot)".

Brief revision 4 at `docs/brief.md` is ready for review. 0 of 4 P0 exit criteria met.

**Next week:** Merge PR #1 and commit the later doc revisions. Approve the brief. Draft and approve story 1.2 (budget slice). Draft the D4 (IaC) and D5 (language) ADRs. Start the PRD.

**Risks:** No budget alert yet (R4, story 1.2). Slack and PagerDuty store incident text outside India (R8, new). Slack's 90-day history and other free-plan limits (DP2, new). Team of one: large scope and self-approval (R7, R1). Also unsafe remediation (R2), prompt injection (R3) and one subscription for all environments (R5).

**Asks:** Merge PR #1. Approve brief revision 4. Decide how to handle R8 before P2: send only summaries and links, or record a documented residency exception.
