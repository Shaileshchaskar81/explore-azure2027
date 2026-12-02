# ADR 0003: Paging and ChatOps channels (PagerDuty Free; Slack via Azure Bot Service, Teams-ready)

- **Status:** Proposed (decision made by Shailesh on 2026-11-29; this document still needs his sign-off)
- **Date:** 2026-11-29
- **Decisions:** Paging tool (brief open question 4) and ChatOps / approval channel (affects E5, E6, E8 and the P2 exit criterion)
- **Deciders:** Shailesh Chaskar (product owner)
- **Sign-off:** pending, issue [#7](https://github.com/Shaileshchaskar81/explore-azure2027/issues/7)
- **Signed off by / on:** not yet signed off

## Context

- The platform plan assumed Microsoft Teams for ChatOps, notifications and the P4 approval gate, and PagerDuty for paging in P3.
- The subscription has no paging tool (section 10), and the project runs on a personal US$25/month budget, so channels should cost $0.
- A Teams bot needs a Microsoft 365 tenant. Shailesh has none, and the free Microsoft 365 developer sandbox is hard for an individual to get.
- The team is one person (R7), so the approval gate (D7) has one approver.
- Build (ADR 0002) means the channel layer is part of the learning goals: capstone B needs a human approval gate in a chat channel.

## Options considered

### ChatOps and approvals

| Option | Pros | Cons | Verdict |
|--------|------|------|---------|
| **Microsoft Teams** | Enterprise target; best Entra ID / SSO fit; native in the original design | Needs an M365 tenant; the developer sandbox is hard to get as an individual | Deferred: long-term target, added later as a channel on the same bot |
| **Google Chat** | Webhooks and apps exist | Needs a paid Google Workspace account; no native Azure Bot Service channel or Azure connector | Rejected |
| **Google Meet** | None for this use | No bot or approval capability | Rejected |
| **Slack (free plan)** | $0; interactive buttons for approvals; a supported Azure Bot Service channel | Free-plan limits (90-day message history, app/integration limits); data is hosted by Slack outside India | **Chosen** as the first channel |
| **Web Chat (Azure Bot Service)** | $0; no third-party account; same bot | Not a real ChatOps workspace; no push notifications | **Chosen** as the fallback approval page |

### Paging

| Option | Pros | Cons | Verdict |
|--------|------|------|---------|
| **PagerDuty Free plan** | $0; up to 5 users, 1 schedule, 1 escalation policy; Events API v2; a documented Azure Monitor webhook integration; good learning value | Phone/SMS allowance on the free plan is uncertain; data hosted outside India | **Chosen** |
| **Azure Monitor Action Group: Azure mobile app push** | $0; native; no third party | No schedules, escalation or acknowledge workflow | Kept as a free notification fallback |
| **Grafana OnCall OSS** | Was open source and self-hostable | Archived March 2026 | Rejected |
| **Opsgenie (standalone)** | Mature paging product | Folded into Jira Service Management; no standalone free path | Rejected |

## Decision

### 1. Paging: PagerDuty Free plan

- **Main path:** Bheem (Incident Response Agent) calls the **PagerDuty Events API v2** with the enriched summary and the RCA draft.
- **Fallback path:** an Azure Monitor Action Group **webhook receiver** pointing at the PagerDuty integration URL, as Microsoft documents. If PagerDuty does not parse the common alert schema well, a Function or Logic App sits in between to reformat the payload.
- **Optional in P4:** PagerDuty acknowledge/resolve webhooks call back to a Function, so that PagerDuty state flows back into the investigation.
- **Notifications:** use the PagerDuty mobile app push, because the free plan's phone/SMS allowance is uncertain. Azure mobile app push from Action Groups remains a free fallback.
- **Secrets:** PagerDuty integration URLs and routing keys live **only in Key Vault** and are read through managed identity. They never go in code, config files, prompts or logs.

### 2. ChatOps and approvals: Slack (free plan) through Azure Bot Service, Teams-ready

- Build **one bot** on Azure Bot Service and the Microsoft 365 Agents SDK. **Slack is the first channel.** **Web Chat** is the fallback approval page.
- **Teams** is added later as another channel on the same bot, if Shailesh gets an M365 tenant. The bot's logic must not depend on Slack-specific features beyond the channel adapter. Approval cards are rendered per channel.
- The **approval gate (D7)** runs on Slack interactive buttons, with one approver (R7). D7 still decides which action classes need approval and what "approval" means with one human.
- Teams stays the **long-term enterprise target** in the architecture diagram.

### 3. Cost

The total channel cost is **$0**: PagerDuty Free, Slack Free, Web Chat, and Azure Bot Service on its free tier for standard channels. The free tier covers standard channels only. Check during the P2 story that the Web Chat setup chosen does not use a premium channel. Bot hosting compute counts toward the US$25/month Azure budget like any other platform code.

## Consequences

- **P2 exit criterion** becomes: "Slack user asks an incident question and gets an answer citing runbook/RCA sources (Teams-ready bot)."
- **E5 (Channels)** order becomes API/CLI, then Slack and Web Chat via Azure Bot Service (P2), PagerDuty (P3), ServiceNow (P3), Grafana and Copilot M365 (P5), and Teams when a tenant exists.
- **Entra ID SSO** in P2 applies to the API and Web Chat. Slack users sign in with Slack identity, so the bot must map the Slack user to an approver identity for the audit trail. The design is part of D7 and E13.
- **Capstone B** ("human approval gate in Teams") is met with Slack and a Teams-ready bot. The portfolio states this substitution explicitly.
- **Data residency conflict (new risk R8):** Slack and PagerDuty store data outside India, but the brief says data stays in India. Before P2, Shailesh must either accept a documented exception or limit what is sent: for example, send summaries and links back to the in-region platform instead of raw logs, and use only synthetic pilot data. Until then this is an open risk, not a waiver.
- **Free-plan limits (new dependency DP2):** Slack Free keeps 90 days of message history, so the audit trail must live in the platform (Log Analytics or the D8 store), never only in Slack. PagerDuty Free allows 5 users, 1 schedule and 1 escalation policy, which is enough for a team of one.
- **Reversibility:** switching or adding Teams is a channel registration on the same bot, not a rewrite. PagerDuty can be swapped because Bheem calls it through one tool interface.
