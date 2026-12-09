---
title: "PRD: Azure AI-Powered SRE Multi-Agent Platform"
status: approved
created: 2026-12-10
updated: 2026-12-10
revision: 2
author: "Chanakya (Program Orchestrator), acting as BMAD PM"
reviewer: "Shailesh Chaskar"
approved_by: "Shailesh Chaskar"
approved_on: "2026-12-10"
signoff_issue: "https://github.com/Shaileshchaskar81/explore-azure2027/issues/29"
mode: fast-path
sources:
  - "docs/brief.md (revision 5, approved)"
  - "docs/adr/0001, 0002, 0005, 0006 (Accepted)"
  - "docs/adr/0003, 0004 (Proposed, awaiting sign-off)"
---

# PRD: Azure AI-Powered SRE Multi-Agent Platform

## 0. Document purpose

This PRD says **what** the platform must do. It builds on the [product brief](brief.md) and does not repeat its reasoning. How to build it belongs in the architecture document and the ADRs. Requirements have stable numbers (FR for functions, NFR for qualities, SM for success measures). Guesses are tagged `[ASSUMPTION]` and listed in section 12.

## 1. Vision

When something breaks in an Azure workload, the on-call engineer spends most of the time collecting context. The platform does that collecting. You ask a question in chat or in your code editor, or an alert arrives, and a lead agent (Arjun) sends specialist agents to look at logs, runbooks and cloud resources. You get back a likely root cause that shows its evidence. Later phases can also fix the problem, but only after a human approves.

It is also an AgentOps capstone: building it must demonstrate the skills behind AI-103 and AI-500, and leave a portfolio that shows them.

## 2. Users

### 2.1 Jobs to be done

- When an alert fires, tell me what is probably wrong and why I should believe it.
- Let me ask about a service in plain English, without writing KQL.
- Find the runbook or past incident that matches what I am seeing.
- Propose a fix, and never run it without my approval.
- Show an interviewer or examiner that I can build and operate agents safely.

### 2.2 Not users in v1

Business and executive users, and anyone running workloads outside Azure.

### 2.3 User journeys

The persona is Shailesh as the on-call engineer for the pilot app.

- **UJ-1. Ask why a service is slow.** Shailesh notices the pilot app is slow and asks "why is the orders service slow?" through the API, Slack or Claude Code. Arjun has Sanjaya query the logs and Vyasa search the runbooks. Within minutes they read a likely cause, the queries that support it, and the matching runbook. If the evidence is weak, the answer says so.
- **UJ-2. An alert arrives while nobody is watching.** A fault is injected and Azure Monitor raises an alert. Before Shailesh opens a laptop, there is a draft root-cause report in ServiceNow, a page on their phone from PagerDuty and a short summary in Slack with a link to the details.
- **UJ-3. Approve a fix.** Arjun proposes restarting a failing container. Shailesh sees what will change, why, and how to undo it, then presses **Approve** in Slack. The platform runs it, checks that the service recovered, and closes the incident. If nobody responds, nothing runs.

## 3. Glossary

| Term | Meaning |
|---|---|
| **Agent** | A model-backed component with one job and a limited set of tools |
| **Arjun** | The Commander agent: plans, delegates and writes the answer |
| **Specialist** | One of seven agents Arjun delegates to: Sanjaya (observability), Vyasa (knowledge), Bheem (incident response), Vishwakarma (cloud platform), Dhruv (reliability), Kavach (security), Kuber (cost) |
| **Pilot app** | The sample microservice app this project builds and then investigates |
| **Fault injection** | Deliberately breaking the pilot app to create a known incident |
| **Investigation** | Everything the platform does for one question or alert, under one trace ID |
| **Finding** | A statement with evidence attached |
| **Citation** | A pointer to the evidence: a query, a resource or a document |
| **Remediation** | An action that changes something in Azure |
| **Approval** | A human's recorded permission to run one specific remediation |
| **Eval set** | Fixed test questions with expected results, used to score the agents |
| **KQL** | Kusto Query Language, used to query Azure logs |
| **MCP** | Model Context Protocol, how editors and agents call tools |
| **A2A** | Agent2Agent protocol, how agents call each other |

## 4. Features

### 4.1 Platform foundations (E1) — P0

Everything is created from code so it can be rebuilt and removed.

- **FR-1 Budget alert.** The subscription has a monthly budget of INR 2200 (about US$25) with email alerts. *Done in story 1.2.*
- **FR-2 Environment from a pipeline.** A GitHub Actions run creates the `dev` environment (resource group, network, Key Vault, Log Analytics, managed identities) with Terraform. Accepted when a run on an empty resource group succeeds, a second run changes nothing, and no stored Azure secret is used.
- **FR-3 Tear down.** One documented command removes the `dev` environment, so idle resources stop costing money.

### 4.2 Pilot app (E1) — P1

- **FR-4 Pilot app.** A sample app of at least two services runs on Container Apps in `rg-sre-dev` and sends logs, metrics and traces to Application Insights and Log Analytics. `[ASSUMPTION]` Two services are enough to show cause and effect across a dependency.
- **FR-5 Fault injection.** At least five distinct faults can be switched on and off by command, for example slow dependency, error spike, crash loop, memory pressure and bad deployment. Each has a written expected root cause. `[ASSUMPTION]` Five faults.

### 4.3 Commander and agent runtime (E2) — P1, P3

- **FR-6 Plan and delegate.** Arjun accepts a question, chooses which specialists to ask, and combines their findings into one answer. Realizes UJ-1.
- **FR-7 Cited answers.** Every root-cause claim carries at least one citation. When evidence is missing or specialists disagree, the answer says so and does not guess.
- **FR-8 One trace.** Each investigation has one trace ID covering every agent step, model call and tool call, with tokens used.
- **FR-9 Agent to agent.** From P3, Arjun and the specialists communicate over A2A. `[ASSUMPTION]` P1 may call agents in-process until D1 and D2 are decided.

### 4.4 Observability: Sanjaya (E3) — P1

- **FR-10 Query telemetry.** Sanjaya answers questions by running KQL over Log Analytics and Application Insights, read-only, and returns the query it ran.
- **FR-11 Bounded queries.** Every query has a time window and a row limit.

### 4.5 Knowledge: Vyasa (E4) — P2

- **FR-12 Search runbooks and postmortems.** Vyasa indexes `/runbooks` and `/postmortems` in Azure AI Search and returns passages with a link to the source file.
- **FR-13 Stay current.** A merged change to those folders is searchable after the next ingestion run, with no manual step.

### 4.6 Channels (E5) — P1 to P5

- **FR-14 API and CLI (P1).** A signed-in user can ask a question and read an investigation through an API and a command-line tool.
- **FR-15 Slack bot (P2).** A user asks in Slack and gets a cited answer. The same bot works in Web Chat, and can add Teams later without rewriting its logic. Realizes UJ-1.
- **FR-16 MCP server for editors (P2).** Claude Code and GitHub Copilot Chat can call `ask_sre`, `get_incident` and `get_slo_status`. Accepted when:
  - the answer matches what Slack gives for the same question;
  - one trace ID runs from the MCP call through Arjun;
  - a call without Entra ID sign-in is rejected;
  - no tool on the server can change anything.
- **FR-17 Later channels (P5).** Grafana dashboards and Microsoft 365 Copilot. Microsoft 365 Copilot depends on having a licence.

### 4.7 Incident loop: Bheem and Vishwakarma (E6, E7) — P3

- **FR-18 Alert starts an investigation.** An Azure Monitor alert starts an investigation with no human input. Repeat alerts for the same problem join the existing one. Realizes UJ-2.
- **FR-19 Record and page.** Bheem writes a draft root-cause report to ServiceNow, raises a PagerDuty incident and posts a Slack summary.
- **FR-20 Cloud context.** Vishwakarma reports the affected resources, their health and recent changes, using Azure Resource Graph, read-only.

### 4.8 Remediation and approval (E8) — P4

- **FR-21 Propose.** The platform proposes a remediation with the target, the expected effect, the risk and how to undo it. The first actions are restart, scale and roll back.
- **FR-22 Approve.** No remediation runs without a recorded approval, as the approval-model ADR (D7) defines. An unanswered request expires. Realizes UJ-3.
- **FR-23 Run safely.** A remediation can be repeated without harm, is limited by role permissions, and is logged with who, what, why and the result.
- **FR-24 Verify and close.** After running, the platform checks recovery against the service's objective, attaches the evidence, and then closes or reopens the incident.
- **FR-25 Kill switch.** One action puts the whole platform into read-only mode at once.

### 4.9 Breadth: Dhruv, Kavach, Kuber (E9 to E11) — P5

- **FR-26 Reliability.** Dhruv tracks service objectives and error budgets, defined in `/slo`, and warns when a deployment is risky.
- **FR-27 Security.** Kavach adds security posture and identity changes to an investigation, read-only.
- **FR-28 Cost.** Kuber reports cost anomalies, idle resources and rightsizing suggestions. Any automatic action follows FR-22 and FR-23.

### 4.10 Agent quality (E12) — P1 onward

- **FR-29 Eval gate.** An eval set runs in CI. A change that drops the pass rate below the threshold cannot merge. P1 needs at least 20 questions at 80% or better.
- **FR-30 Prompt injection defence.** Text from logs, tickets and documents is treated as data, never as instructions. The eval set includes attack cases, and Prompt Shields is on.
- **FR-31 Token budget.** Each investigation has a token limit and stops with a partial answer when it reaches it.

### 4.11 Governance and audit (E13) — P0 to P6

- **FR-32 Audit trail.** Every question, tool call, proposal and approval is stored with the user or alert behind it.
- **FR-33 Identity.** Every channel maps to a known user. Slack users are mapped to a platform identity.
- **FR-34 Governance layer (P5 to P6).** An API Management AI gateway, per-agent token limits and cost reporting, an inventory of agents, and policy checks with the Agent Governance Toolkit.

### 4.12 Production readiness (E14) — P6

- **FR-35 Go-live checks.** Load test, red-team test, access review, platform runbooks and a signed go-live checklist.
- **FR-36 Game day.** A planned incident exercise on the pilot app, with a postmortem published in `/postmortems`.

## 5. Quality requirements

| ID | Requirement |
|---|---|
| NFR-1 | **Cost:** total Azure spend stays within INR 2200 a month. Consumption pricing is preferred, and anything idle can be scaled to zero or removed |
| NFR-2 | **Speed:** `[ASSUMPTION]` a question gets an answer in under 2 minutes, 9 times out of 10 |
| NFR-3 | **Security:** Entra ID sign-in, managed identities, least privilege, secrets only in Key Vault, no IDs or secrets in this public repo |
| NFR-4 | **Network:** private endpoints where the cost allows. `[ASSUMPTION]` Any exception caused by cost is written into the architecture |
| NFR-5 | **Region:** the platform runs and stores its data in South India. Models may process requests outside India, which is acceptable only because all data is synthetic. Real data needs a new decision first ([ADR 0010](adr/0010-region-and-models.md)) |
| NFR-6 | **External tools:** the pilot uses only synthetic data. Slack, PagerDuty and editor chat receive only short summaries and links, never raw logs or ticket text. A test checks this |
| NFR-7 | **Traceability:** OpenTelemetry GenAI conventions for all agent traces |
| NFR-8 | **Failure:** if a specialist or data source fails, the answer says what is missing |
| NFR-9 | **Code:** Terraform for infrastructure and Python 3.12 for code ([ADR 0005](adr/0005-iac-terraform.md), [ADR 0006](adr/0006-language-python.md)) |

## 6. Capstone requirements

These are requirements, not extras ([ADR 0002](adr/0002-build-vs-buy-vs-extend.md)).

| ID | Level | Accepted when | Due |
|---|---|---|---|
| CAP-A | Single grounded agent | A Foundry agent, search over runbooks, read-only tools over MCP, tracing, an eval set, Prompt Shields and a token budget can all be demonstrated (FR-7, 8, 12, 16, 29, 30, 31) | P2 exit |
| CAP-B | Multi-agent incident response | Agents talk over A2A under one trace ID, approval works in chat, an SLO dashboard exists, the kill switch works, and a game day postmortem is published (FR-8, 9, 22, 25, 36) | P4 exit |
| CAP-C | Governance | The gateway, token limits and chargeback, agent inventory and policy checks work (FR-34) | P6 exit |
| CAP-P | Portfolio | README with architecture diagram and a multi-agent trace screenshot, plus `/infra`, `/evals`, `/slo`, `/runbooks`, `/postmortems` | P2, updated at P4 and P6 |

CAP-B needs the SLO dashboard and game day by P4, although Dhruv (FR-26) and the full readiness work (E14) come later. A simple dashboard and one game day are therefore part of P4.

**Repository layout.** `/infra` (Terraform), `/evals`, `/slo`, `/runbooks` and `/postmortems` are top-level folders. Root-cause reports are postmortems. This replaces the `docs/runbooks/` and `docs/rca/` paths in the brief. Cost-governance code stays in `cost-governance/` ([ADR 0001](adr/0001-kuber-cost-governance-placement.md)).

**Certifications.** AI-103 first, then AI-500. `[ASSUMPTION]` The topic mapping below is a starting point, to be checked against the official study guides.

| Exam | Topics practised | Epics |
|---|---|---|
| AI-103 | Building agents in Azure AI Foundry, retrieval over documents, tool use, content safety, evaluation | E2, E3, E4, E12 |
| AI-500 | Multi-agent orchestration, A2A and MCP, observability, human approval, governance | E2, E5, E8, E12, E13 |

## 7. Not building

- Any change to Azure by the platform before P4.
- Fixes without human approval.
- Write tools on the MCP server.
- Other clouds or on-premises systems.
- Replacements for ServiceNow, Grafana or Azure Monitor.
- Training or fine-tuning models.
- A disaster recovery region.
- Google Chat or Google Meet.

## 8. Release scope

| Phase | Delivers | Epics | Exit test |
|---|---|---|---|
| **P0** | Budget alert, specs, `dev` environment | E1, E13 | PRD and architecture approved; `dev` deployed from the pipeline |
| **P1** | Pilot app, Arjun, Sanjaya, API and CLI, evals | E1, E2, E3, E5, E12 | A cited answer to "why is service X slow?"; 20 or more eval questions at 80% or better |
| **P2** | Vyasa, Slack bot, MCP server | E4, E5 | Cited answers from runbooks in Slack and in an editor, with one trace ID |
| P3 | Bheem, Vishwakarma, ServiceNow, PagerDuty, A2A | E6, E7 | An alert produces a draft report, a page and a Slack message |
| P4 | Remediation with approval, kill switch, game day | E8 | The full loop works in `test` with audit trail; rollback tested |
| P5 | Dhruv, Kavach, Kuber, Grafana | E9, E10, E11 | All seven specialists run in `test` and pass their evals |
| P6 | Hardening and pilot | E14 | Go-live checklist signed; pilot in use in `prod` |

**The first release (MVP) is P0 to P2:** read-only investigation of the pilot app. P3 onward is planned but can change after what the first release teaches.

## 9. Success measures

| ID | Measure | Target | When | Checks |
|---|---|---|---|---|
| SM-1 | Eval pass rate | 80% or better on 20 or more questions | P1 exit, then every merge | FR-6, 7, 10, 29 |
| SM-2 | Time to a likely root cause on injected faults | `[ASSUMPTION]` 30% faster than doing it by hand | Baseline before P2; measured in P6 | FR-5, 6, 18 |
| SM-3 | Remediations run without approval | **Zero** | P4 onward | FR-22 |
| SM-4 | Remediations with a complete audit record | 100% | P4 onward | FR-23, 32 |
| SM-5 | Monthly Azure spend | Within INR 2200 | Always | NFR-1 |
| SM-6 | Capstone levels demonstrated | A, B, C | P2, P4, P6 | Section 6 |
| SM-7 | Certifications passed | AI-103, then AI-500 | No fixed dates | Section 6 |

**Do not optimise these:**

- **SM-C1 Speed of answer** at the cost of evidence. A fast answer without citations is a failure.
- **SM-C2 Number of agents** built. A phase that works beats more agents that half work.

## 10. Risks that shape the requirements

The full list is in the [RAID log](status/risks.md).

- **Scope is large for one person.** Phase gates apply.
- **A fix could cause harm.** Read-only until P4, then approval and a kill switch.
- **Logs and tickets can carry hostile instructions.** FR-30.
- **One person approves their own requests.** D7 must say what approval means here.

## 11. Open questions

| # | Question | Needed by |
|---|---|---|
| 1 | Which actions need approval, and what does approval mean with one person (D7)? | Before P4 |
| 2 | Is the AI Search Free tier enough for the pilot? | Before P2 |
| 3 | Can private networking for `prod` fit the budget? | Before P6 |
| 4 | Sign-off of the channel decisions ([ADR 0003](adr/0003-paging-and-chatops-channels.md), [ADR 0004](adr/0004-ide-chat-intake-via-mcp.md)) | Before P2 |

## 12. Assumptions to confirm

1. The pilot app needs two services (FR-4).
2. Five injected faults are enough (FR-5).
3. P1 may call agents in-process, with A2A from P3 (FR-9).
4. A question is answered within 2 minutes, 9 times in 10 (NFR-2).
5. Private endpoints may be skipped where cost forces it, if written down (NFR-4).
6. The exam topic mapping is right (section 6).
7. A 30% time saving is a sensible target (SM-2).
