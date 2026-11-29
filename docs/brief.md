---
title: "Product Brief: Azure AI-Powered SRE Multi-Agent Platform"
status: draft
created: 2026-11-29
updated: 2026-11-29
revision: 5
author: "Chanakya (Program Orchestrator), acting as BMAD Analyst"
reviewer: "Shailesh Chaskar (pending)"
approved_by: ""          # set to "Shailesh Chaskar" at sign-off; status becomes approved
approved_on: ""
signoff_issue: "https://github.com/Shaileshchaskar81/explore-azure2027/issues/5"
bmad_version: 6.12.4
mode: fast-path
sources:
  - "prompts/sre-platform-orchestrator.prompt.md section 10 ([DERIVED] from Azure CLI, [CONFIRMED] by Shailesh, 2026-11-29)"
  - "docs/adr/0001-kuber-cost-governance-placement.md (D9, Accepted)"
  - "docs/adr/0002-build-vs-buy-vs-extend.md (A3, Accepted: Build)"
  - "docs/adr/0003-paging-and-chatops-channels.md (paging and ChatOps, Accepted)"
  - "docs/adr/0004-ide-chat-intake-via-mcp.md (IDE chat intake via MCP, Accepted)"
---

# Product Brief: Azure AI-Powered SRE Multi-Agent Platform

> **Draft, revision 5 (Fast path).** The project context (prompt section 10) is known: it was read from Azure or confirmed by Shailesh, and this brief states it as fact. Decided so far: **Build** (ADR 0002), a **US$25/month** budget, and the channels (ADR 0003): **PagerDuty Free** for paging and a **ChatOps bot on Azure Bot Service, Slack first and Teams-ready**; and **IDE chat intake through the platform's MCP server** (ADR 0004). `[ASSUMPTION]` tags remain only for things nobody knows yet: success-metric targets and whether the models are sufficient. Nothing here is approved until Shailesh signs it off.

## Executive Summary

On-call engineers who run Azure workloads lose most of an incident to gathering context, not to fixing anything. They jump between Azure Monitor, Log Analytics, Grafana, ITSM tools, Teams, runbook wikis and old RCAs, write KQL under pressure, and depend on whoever remembers the last outage. Security, cost and reliability signals sit in separate tools that nobody looks at during an incident.

We are building a multi-agent platform on Azure AI Foundry to do that context gathering. A question in chat (Slack first, Teams-ready), in an IDE chat through the platform's MCP server, or an incoming alert goes to **Arjun (SRE Commander Agent)**. Arjun plans the investigation and hands parts of it to seven specialist agents: **Sanjaya** (Observability), **Vyasa** (Knowledge/RAG), **Bheem** (Incident Response), **Vishwakarma** (Cloud Platform), **Dhruv** (Reliability), **Kavach** (Security & Compliance) and **Kuber** (FinOps). The platform returns a grounded, cited root-cause hypothesis. It can then propose a remediation, run it only after a human approves, check recovery against SLOs, and close the loop in ServiceNow, PagerDuty and the chat channel.

This is a **one-person build**: Shailesh is product owner, architect, approver and developer, working with Chanakya and the BMAD agents. It runs in **one Pay-As-You-Go subscription in Central India**, on a personal budget, so **cost control is a first-class requirement**: consumption-priced services, and a budget alert in place before anything else is deployed. There is no existing workload, so the project builds its own **pilot: a sample microservice app on Azure Container Apps with fault injection**, which gives the agents real incidents to investigate.

Why now: Azure AI Foundry Agent Service, Semantic Kernel / Microsoft Agent Framework and MCP have matured enough that multi-agent orchestration with tool calls over Azure data is practical inside one tenant, using managed identities and private networking. The first version is deliberately narrow: **read-only investigation of the pilot app**. Automation comes only after the read-only answers have earned trust.

## The Problem

- **Slow triage.** For most of an incident, responders are working out what is happening, not fixing it. `[ASSUMPTION]` Triage, meaning the time from alert to a credible hypothesis, is the largest share of MTTR. We will test this on the pilot app's injected faults rather than on a real team's history.
- **Tribal knowledge.** Runbooks and past RCAs are hard to find mid-incident. In this project none exist yet: they will be written in this repo under `docs/runbooks/` and `docs/rca/` as the pilot app and its incidents are built, and Vyasa will index them.
- **KQL and tool friction.** Getting answers from Log Analytics and App Insights takes query skill that not every on-call engineer has at 3 a.m.
- **Siloed signals.** Recent deployments, security posture changes, cost anomalies and error-budget burn live in different tools. They are rarely correlated with the incident in front of you.
- **Manual toil and manual closure.** Common fixes such as scale, restart and rollback, plus the ticket updates and stakeholder messages that follow, are done by hand and inconsistently. That leaves gaps in the audit trail.

The cost of leaving this alone is longer outages, burnt-out on-call rotations, repeated incidents because past RCAs are not reused, and remediation that is hard to audit.

## The Solution

A chat-first, alert-aware assistant that runs the core loop:

1. **Intake:** a question in the ChatOps bot (Slack first, Teams-ready), in an IDE chat (GitHub Copilot Chat or Claude Code, through the platform's MCP server), through the API or CLI, or an alert from Azure Monitor, ServiceNow or PagerDuty.
2. **Plan and delegate:** Arjun breaks the request into steps and routes them to the right specialists.
3. **Investigate:** specialists query their own data sources. Examples: KQL over Log Analytics and App Insights, Resource Graph, AI Search over runbooks and RCAs, Defender, Cost Management.
4. **Synthesize:** a root cause and recommendations, with citations to the queries, resources and documents used.
5. **Act, approval-gated:** remediation runs through Functions, Logic Apps or Automation runbooks only after approval through Slack interactive buttons (Web Chat as fallback), under the approval model that D7 will decide.
6. **Verify:** recovery is checked against SLOs and the evidence is attached.
7. **Close and notify:** ServiceNow and PagerDuty are updated and the chat channel is notified.

Every agent step is traced and attributable to a user or an alert. Agents are stateless. Investigation state lives in a managed store, to be decided by D8.

## What Makes This Different

This is an honest view, not a moat claim:

- **Decision: Build** (ADR 0002, A3). Comparable products exist: Microsoft's Azure SRE Agent, the AIOps features in ServiceNow and PagerDuty, and the AI assistants from observability vendors all cover parts of this loop. We still build every agent ourselves, because this project is Shailesh's AgentOps capstone and its main goal is learning and a portfolio that shows it, not the fastest route to a working SRE tool. Azure SRE Agent may be used as an informal reference to learn from; it is not a dependency and not a gate. The cost of this choice is a large scope for one person, which makes the thin-slice phase plan and the phase gates even more important (R1, R7).
- **Governance by design.** Least-privilege managed identities, an approval policy for every write action, a full audit trail, and no secrets in prompts or code.
- **Thin vertical slices.** We prove value with one agent and one workload before we add breadth. Our edge, if we have one, is execution discipline and integration depth, not novel technology.

## Learning Goals (capstone)

This platform is Shailesh's **AgentOps capstone** (ADR 0002). **The learning goals below are requirements for the PRD**: the PRD must turn them into acceptance criteria, not treat them as extras.

- **Certifications:** pass **AI-103** (Azure AI Apps and Agents Developer) first, then **AI-500** (Multi-Agent AI Solutions Expert). The PRD maps the skills each exam covers to epics and stories.
- **Capstone levels mapped to phases:**

| Capstone level | What it shows | Phases |
|----------------|---------------|--------|
| **A: single grounded agent** | Foundry agent, AI Search over runbooks, read-only tools over MCP, tracing, an eval set, Prompt Shields, a token budget | P1–P2 |
| **B: multi-agent incident response** | Agents talk over A2A, one trace ID across agents, A2A and MCP, a human approval gate in chat (Slack via a Teams-ready bot, ADR 0003; the series names Teams), an SLO dashboard, a kill switch and read-only fallback, a game day with a published postmortem | P3–P4 |
| **C: governance** | API Management AI gateway, per-agent token limits and cost chargeback, an agent inventory, Agent Governance Toolkit policy checks | P5–P6 |

- **Portfolio repo:** a README with an architecture diagram and a multi-agent trace screenshot, plus the folders `/infra`, `/evals`, `/slo`, `/runbooks` and `/postmortems`. The PRD and architecture must reconcile these with the paths already planned: runbooks and RCAs under `docs/runbooks/` and `docs/rca/` (section 10), and Kuber's work under `cost-governance/` (ADR 0001).
- **Effect on open decisions:** ADR 0002 says the remaining ADRs should lean toward what the exams and the series cover: D1 Microsoft Agent Framework with Foundry Agent Service, D2 MCP for tools and A2A between agents, D4 IaC deployable with `azd`. Each still needs its own ADR.

## Who This Serves

- **Pilot user:** Shailesh, acting as the on-call engineer for the sample Container Apps app. Success: a credible, cited hypothesis for each injected fault within minutes, without writing KQL by hand.
- **Target users the design must serve (beyond the pilot):** on-call SRE / DevOps engineers; platform engineers (capacity, IaC drift, Container Apps and AKS health); security engineers (posture and identity context during incidents); FinOps / engineering managers (cost anomalies and rightsizing); incident managers (consistent tickets and stakeholder updates).
- **Not served in v1:** business or exec users who want self-service dashboards. They are served in later phases through Copilot M365 and Grafana, if at all.

## Success Criteria

| Signal | Target | When |
|--------|--------|------|
| Grounded answer to "why is service X slow?" via API, with cited KQL, on the pilot app | Works end to end | P1 exit |
| Observability eval set (built from the pilot app's fault-injection scenarios) | ≥ 20 questions, ≥ 80% pass | P1 exit |
| Slack user asks an incident question and gets an answer citing runbook/RCA sources from `docs/runbooks/` and `docs/rca/` (Teams-ready bot) | Works for the pilot app | P2 exit |
| From Claude Code or Copilot Chat, the same question through the platform MCP server gets the same grounded, cited answer, with one trace ID from the MCP call through Arjun | Works for the pilot app | P2 exit |
| Alert automatically produces a correlated RCA draft in ServiceNow (developer instance), a PagerDuty incident and a Slack message | Works in `rg-sre-dev` / `rg-sre-test` | P3 exit |
| Remediations executed without the required approval | **Zero** (hard requirement) | P4 onward |
| Agent actions with a complete audit trail (who/what/why/evidence) | 100% | P4 onward |
| Budget alert in place before any other P0 resource is deployed | Subscription budget with Actual 50/80/100% and Forecasted 100/110% alerts to email (story 1.2) | P0 |
| Platform run cost | Within **US$25/month** (Azure budget set in story 1.2) | P0 onward |
| Time-to-hypothesis on injected faults | `[ASSUMPTION]` 30% reduction vs. a manual baseline Shailesh measures on the same scenarios before P2 | P6 pilot |
| Capstone evidence | Level A demonstrable at the P2 exit, level B at the P4 exit, level C at the P6 exit, each with portfolio artefacts in the folders above | P2 / P4 / P6 |
| Certifications | AI-103 passed, then AI-500 | Alongside the phases; no fixed dates |
| Pilot usefulness | `[ASSUMPTION]` Shailesh would keep using it for on-call on the pilot app; a wider user test is optional and not yet planned | P6 pilot |

The manual baseline for time-to-hypothesis must be captured on the fault-injection scenarios **before** P2, or the pilot result cannot be measured.

## Scope

**In for v1 (P0–P2): read-only investigation**
- **First P0 deliverable: the Kuber budget slice** (ADR 0001, story 1.2). A notify-only monthly subscription budget with Actual 50/80/100% and Forecasted 100/110% thresholds and one email Action Group, under `cost-governance/`. No Function and no remediation. It is provisional Terraform until D4 (IaC) and D5 (language) are decided, and is ported if D4 picks Bicep.
- Azure landing zone through IaC (resource group, VNet, Key Vault, Log Analytics, managed identities) and a CI/CD skeleton, for `rg-sre-dev` first.
- The pilot: a sample microservice app on **Azure Container Apps** (not AKS) in `rg-sre-dev`, sending telemetry to App Insights and Log Analytics, with fault injection.
- AI Foundry project, Arjun (Commander), Sanjaya (Observability: KQL over Log Analytics and App Insights), Vyasa (Knowledge/RAG over the runbooks and RCAs in this repo).
- API/CLI channel, then a **ChatOps bot on Azure Bot Service (Microsoft 365 Agents SDK): Slack first, Teams-ready**, with Web Chat as the fallback. Entra ID SSO covers the API and Web Chat; Slack users are mapped to platform identities for the audit trail (ADR 0003).
- **Platform MCP server for IDE chat** (P2, with the Slack bot; ADR 0004): a thin, read-only layer over the P1 API on the same Container Apps, for GitHub Copilot Chat (VS Code agent mode) and Claude Code. Starting tools are `ask_sre(question)`, `get_incident(id)` and `get_slo_status(service)`. Entra ID OAuth sign-in on every call, and one trace ID from the MCP call through Arjun. Microsoft 365 Copilot is separate and stays in P5 because it needs an M365 tenant licence.
- Tracing and telemetry for the agents themselves, plus an eval harness (E12).

**Later (P3–P6), planned but not committed by this brief:** Bheem and Vishwakarma with a free ServiceNow developer instance (PDI) and **PagerDuty Free** paging: Events API v2 from Bheem, with an Action Group webhook as the fallback (P3). The remediation engine and the approval gate on Slack interactive buttons, plus optional PagerDuty acknowledge/resolve callbacks (P4). Dhruv, Kavach, the rest of Kuber (E11: remediation Function, tag-based safety checks, dry-run), Azure Managed Grafana and Copilot M365 channels, secret rotation and config updates (P5). Production readiness and the pilot in `rg-sre-prod` (P6). Teams is added as a channel on the same bot whenever an M365 tenant is available; it stays the long-term enterprise target.

**Explicitly out**
- Any write or remediation action before P4 and before ADR D7 (approval model) is accepted. The P0 budget slice only sends notifications.
- Google Chat and Google Meet as channels (rejected in ADR 0003).
- Write or remediation tools on the MCP server. IDE chat is read-only, and fixes it proposes go through the Slack approval gate (ADR 0004).
- AKS for the pilot or for platform hosting in v1, unless D3 finds a reason. Container Apps and Functions are preferred on cost.
- A DR region.
- Multi-cloud or on-prem workloads.
- Replacing ServiceNow, Grafana or Azure Monitor. We integrate with them; we do not replace them.
- Autonomous (unapproved) remediation in `prod`.
- Training or fine-tuning custom models. `[ASSUMPTION]` The Azure OpenAI models available in Central India (gpt-4.1 family, gpt-4o family, o1, o4-mini) are enough.

## Key Constraints and Non-negotiables

- **One subscription, environments by resource group.** Everything runs in the single `Pay-As-You-Go` subscription. `dev`, `test` and later `prod` are the resource groups `rg-sre-dev`, `rg-sre-test` and `rg-sre-prod`. Isolation comes from per-RG RBAC and Azure Policy, which is weaker than separate subscriptions (R5; revisit before P6).
- **Region and data residency:** Central India (`centralindia`). Data stays in India. Model deployments must keep processing in-region, which rules out deployment types that route outside the region. Slack, PagerDuty and the IDE chat model services (GitHub Copilot, Anthropic) are outside India, so what the platform sends them must be limited or covered by a documented exception (R8, open question 4).
- **Channels cost $0:** PagerDuty Free (5 users, 1 schedule, 1 escalation policy), Slack Free (90-day message history, so the audit trail must live in the platform, not in Slack), Web Chat, Azure Bot Service standard channels (ADR 0003), and the MCP server on the existing Container Apps (ADR 0004). PagerDuty URLs and keys live in Key Vault only.
- **Cost:** a personal pay-as-you-go budget. Prefer consumption pricing: Container Apps and Functions over AKS, Free or Basic AI Search, Cosmos DB serverless. The budget alert (story 1.2) goes in before any other P0 resource.
- **Team of one:** Shailesh is the only human, so he is the approver for every environment. The approval model (D7) has to work with one approver; "dual approval" cannot mean two people.
- **Compliance:** no formal SOC 2 or ISO certification is required, but the platform is designed to those controls.
- **Secure:** Entra ID auth, managed identities, least privilege, private endpoints, no secrets in code or prompts.
- **Governed:** every action is logged and traceable. Every write action has an approval policy.
- **Scalable:** stateless agents, async tool calls, horizontal scale.
- **Enterprise ready:** IaC for everything, CI/CD, `dev`/`test`/`prod` environments, runbooks for the platform itself.
- **Safe remediation:** idempotent, reversible where possible, RBAC-scoped, approval-gated and audit-logged.
- **Untrusted input:** logs, tickets and documents are treated as potentially hostile, so prompt-injection defences are needed from P1 (see R3).

## Top Risks (summary; full list in `docs/status/risks.md`)

- **R1** Scope creep from building all agents at once; sharper with a team of one. Mitigation: phase gates and thin slices.
- **R2** Automated remediation causes an incident. Mitigation: read-only until P4, the D7 approval model, rollback testing.
- **R3** Prompt injection through logs, tickets or docs. Mitigation: E12 guardrails and P6 red-team testing.
- **R4** No budget or cost alert yet. Mitigation planned: story 1.2, the Kuber P0 budget slice.
- **R5** One subscription for all environments. Mitigation: per-RG RBAC and Azure Policy; revisit before P6.
- **A1** AI Foundry Agent Service availability in Central India is unverified.
- **R8** Slack, PagerDuty and IDE chat (through GitHub's and Anthropic's model services) carry incident text outside India. Mitigation: send summaries and links only, and decide on an exception before P2.
- **R7** Team of one: Shailesh is the only builder and the only approver, and Build (ADR 0002) keeps the scope large. Mitigation: thin slices, phase gates, and a D7 approval model designed for one human.

## Vision

In 2–3 years, any Azure workload that adopts the platform has an always-on reliability co-pilot. It watches error budgets and deployment risk, explains incidents in plain language with evidence, fixes routine failures safely under policy, and turns every incident into reusable knowledge. On-call becomes supervising and approving, not searching.

## Open Questions and Assumptions to Confirm

Project context (prompt section 10) is now settled, so the earlier context questions are closed. These remain:

Build vs. buy vs. extend is closed: **Build** (ADR 0002).

1. **Portfolio folder layout:** how `/infra`, `/evals`, `/slo`, `/runbooks` and `/postmortems` relate to `docs/runbooks/`, `docs/rca/` and `cost-governance/`. To settle in the PRD and architecture.
2. **Monthly budget amount:** decided, **US$25/month** (Shailesh, 2026-11-29). Story 1.2 sets the Azure budget to this, with Actual 50/80/100% (US$12.50 / US$20 / US$25) and Forecasted 100/110% thresholds.
3. **Success-metric targets:** are the 30% time-to-hypothesis reduction and the usefulness measure the right targets for a one-person pilot?
4. **Channels:** decided. Paging is **PagerDuty Free**; ChatOps and approvals use **Slack Free through Azure Bot Service, Teams-ready**, with Web Chat as the fallback (ADR 0003). **IDE chat** goes through the platform's read-only MCP server (ADR 0004). Total channel cost is $0. Still to settle before P2: how to handle data residency for Slack, PagerDuty and IDE chat (R8). The options are a documented exception, or limiting what is sent to summaries, links and synthetic pilot data.
5. **Model deployments in-region:** confirm that the chosen models can be deployed in Central India with in-region processing, and that AI Foundry Agent Service is available there (A1). This feeds D1 and D6.

**Technical decisions deferred to ADRs (not decided in this brief):** D1 agent framework, D2 tool protocol, D3 hosting, D4 IaC language, D5 language/runtime, D6 model per agent, D7 approval model, D8 memory/state store. D9 (Kuber placement and the P0 budget slice) is decided in ADR 0001, A3 (Build) in ADR 0002, the paging and ChatOps channels in ADR 0003, and IDE chat intake via MCP (D12) in ADR 0004. ADR 0002 sets a lean for D1, D2 and D4 but does not decide them.
