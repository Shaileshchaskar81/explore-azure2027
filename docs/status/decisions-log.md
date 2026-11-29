# Decisions log

Non-architectural decisions, newest first. Architectural decisions go in `docs/adr/`.

| Date | Decision | Made by | Context |
|------|----------|---------|---------|
| 2026-11-29 | Channels decided: paging is **PagerDuty Free**; ChatOps and approvals use **Slack Free via Azure Bot Service**, with Web Chat as the fallback and Teams later on the same bot. Google Chat and Google Meet rejected. Total channel cost $0. Architectural detail is in ADR 0003 | Shailesh Chaskar | `docs/adr/0003-paging-and-chatops-channels.md`; closes brief open question 4; P2 exit criterion reworded |
| 2026-11-29 | A3 decided: **Build** all agents ourselves; no buy, no extend. AgentOps capstone (AI-103 then AI-500; capstone levels A/B/C mapped to P1–P2, P3–P4, P5–P6). Learning goals become PRD requirements. Architectural detail is in ADR 0002 | Shailesh Chaskar | `docs/adr/0002-build-vs-buy-vs-extend.md`; closes RAID A3 |
| 2026-11-29 | Section 10 project context confirmed. Items not readable from Azure are tagged [CONFIRMED]: environments by resource group (`rg-sre-dev`, `rg-sre-test`, later `rg-sre-prod`) in the one Pay-As-You-Go subscription; no DR region; team of one (Shailesh); pilot is a sample app on Container Apps in `rg-sre-dev` with fault injection; no fixed dates, the P1 demo is the first milestone; ServiceNow developer instance (PDI) for P3, Teams for notifications, Managed Grafana in P5; runbooks/RCAs written in this repo; consumption-priced services; data stays in India; design to SOC 2 / ISO controls without certification | Shailesh Chaskar | Closes B1 and I1. Applied in brief revision 2 |
| 2026-11-29 | D9 decided: Kuber works only under `cost-governance/`; a notify-only P0 budget slice comes first (story 1.2). Architectural detail is in ADR 0001 | Shailesh Chaskar | `docs/adr/0001-kuber-cost-governance-placement.md` |
| 2026-11-29 | Use BMAD v6 (6.12.4, installed at `_bmad/`, skills in `.claude/skills/`) rather than the v4 `.bmad-core/` layout the orchestrator prompt describes. Planning outputs go to `docs/`, story files to `docs/stories/` (per `_bmad/config.toml`) | Shailesh Chaskar | `npx bmad-method install` installed v6. The prompt's section 5 paths still apply. |
| 2026-11-29 | Run the project with BMAD, orchestrated by the Chanakya agent (`.claude/agents/sre-program-orchestrator.md`) | Shailesh Chaskar | Project kickoff |
| 2026-11-29 | Keep the source prompt at `prompts/sre-platform-orchestrator.prompt.md` | Shailesh Chaskar | Repo layout |
| 2026-11-29 | Give every agent an Indian name: Chanakya (orchestrator), Arjun (Commander), Vishwakarma, Sanjaya, Bheem, Kavach, Kuber, Dhruv, Vyasa | Shailesh Chaskar | Naming; see prompt section 2.2.1 |
| 2026-11-29 | Monthly Azure budget is US$25 (story 1.2 thresholds: Actual 50/80/100%, Forecasted 100/110%) | Shailesh Chaskar | P0 budget slice (ADR 0001) |
