---
title: "Architecture: Azure AI-Powered SRE Multi-Agent Platform"
status: approved
created: 2026-12-10
updated: 2026-12-10
revision: 1
author: "Chanakya (Program Orchestrator), acting as BMAD Architect"
approved_by: "Shailesh Chaskar"
approved_on: "2026-12-10"
signoff_issue: "https://github.com/Shaileshchaskar81/explore-azure2027/issues/29"
sources:
  - "docs/prd.md (revision 2)"
  - "docs/adr/0001-0011"
---

# Architecture: SRE Multi-Agent Platform

This is the short set of rules every part of the platform must follow, so that parts built at different times fit together. Reasons are in the [ADRs](adr/).

## 1. The shape

One orchestrator, many specialists, and thin channels. Channels only translate; Arjun decides; specialists investigate; tools touch data.

```mermaid
flowchart TB
  subgraph Channels
    CLI[API and CLI]
    Slack[Slack and Web Chat]
    IDE[Editor chat via MCP]
    Alert[Azure Monitor alerts, P3]
  end
  API[Platform API<br/>sign-in, audit]
  Arjun[Arjun<br/>plan, delegate, answer]
  subgraph Specialists
    Sanjaya[Sanjaya<br/>logs and metrics]
    Vyasa[Vyasa<br/>runbooks]
    Others[Others, P3 and P5]
  end
  subgraph Tools[Tools over MCP, read-only until P4]
    Logs[(Log Analytics<br/>App Insights)]
    Search[(AI Search)]
  end
  Models[Foundry Agent Service<br/>GPT-5 family]
  State[(Cosmos DB<br/>investigations, audit)]
  Pilot[Pilot app<br/>with fault injection]

  CLI --> API
  Slack --> API
  IDE --> API
  Alert --> API
  API --> Arjun
  Arjun --> Sanjaya
  Arjun --> Vyasa
  Arjun --> Others
  Sanjaya --> Logs
  Vyasa --> Search
  Arjun --> Models
  API --> State
  Pilot --> Logs
```

## 2. Rules

**AD-1. One way in.**
Binds: every channel and alert.
Prevents: channels behaving differently.
Rule: all requests go through the Platform API. A channel holds no agent logic.

**AD-2. Arjun orchestrates.**
Binds: all agents.
Prevents: tangled agent-to-agent calls.
Rule: only Arjun calls specialists. Specialists never call each other.

**AD-3. One specialist contract.**
Binds: every specialist.
Prevents: a rewrite when moving to A2A in P3.
Rule: a specialist takes a task and returns findings, each with a statement, citations and a confidence. The contract is the same in-process and over A2A.

**AD-4. No claim without a citation.**
Binds: every answer.
Prevents: confident guesses.
Rule: a finding with no citation is dropped or labelled as unverified.

**AD-5. Reading and writing are separate.**
Binds: every tool.
Prevents: a change made without approval.
Rule: each tool is declared read or write. Agents get read tools only. From P4, write actions run in a separate remediation service with its own identity, which checks for a recorded approval itself.

**AD-6. One trace.**
Binds: every component.
Prevents: investigations nobody can follow.
Rule: the API creates or accepts a trace ID, and every agent, model and tool call carries it, using OpenTelemetry GenAI conventions.

**AD-7. Agents hold no state.**
Binds: all services.
Prevents: lost work on restart or scale to zero.
Rule: state lives in Cosmos DB, keyed by investigation ID. Only the API writes audit records, and they are never changed.

**AD-8. Identity, never keys.**
Binds: every connection.
Prevents: leaked secrets in a public repo.
Rule: services use managed identities, each with only the roles it needs. Key access is disabled where Azure allows it. Secrets for outside tools live only in Key Vault.

**AD-9. Outside text is data.**
Binds: logs, tickets, documents, tool results.
Prevents: prompt injection.
Rule: such text is never placed in instructions, passes Prompt Shields, and cannot grant a tool or an approval.

**AD-10. Little leaves the platform.**
Binds: Slack, PagerDuty, editor chat.
Prevents: raw data reaching outside services.
Rule: one shared formatter produces what is sent out: summaries and links only.

**AD-11. Everything has a limit.**
Binds: queries, model calls, logging.
Prevents: a surprise bill.
Rule: each investigation has a token budget, each query a time window and row limit, Log Analytics a daily cap, and each service can scale to zero.

## 3. Starting stack

| Part | Choice |
|---|---|
| Region | South India |
| Language | Python 3.12 |
| Agents | Microsoft Agent Framework, Azure AI Foundry Agent Service |
| Models | gpt-5.4-mini, gpt-5.4-nano, text-embedding-3-small (Global Standard) |
| Hosting | Container Apps, consumption plan; images in GitHub Container Registry |
| State | Cosmos DB for NoSQL, serverless |
| Search | AI Search, Free tier `[ASSUMPTION]` it is enough for the pilot's runbooks and works with the identity rules |
| Telemetry | Application Insights and Log Analytics |
| Infrastructure | Terraform; GitHub Actions signing in with OIDC |

## 4. Environments

| Resource group | Holds | When |
|---|---|---|
| `rg-sre-cost` | Budget alert (already live) | P0 |
| `rg-sre-tfstate` | Terraform state | P0 |
| `rg-sre-dev` | Platform and pilot app | P0, P1 |
| `rg-sre-test` | Same, for approval and rollback tests | P3, P4 |
| `rg-sre-prod` | Pilot use | P6 |

Only the pipeline deploys to `test` and `prod`.

## 5. Repository layout

```text
infra/            Terraform
src/api/          Platform API
src/agents/       Arjun and specialists
src/tools/        MCP tool servers
src/channels/     Slack bot, editor MCP server, CLI
pilot/            Sample app and fault injection
evals/            Test questions and scoring
slo/              Service objectives
runbooks/         Runbooks, indexed by Vyasa
postmortems/      Incident reports, indexed by Vyasa
cost-governance/  Kuber's code
docs/             Specs and status
```

## 6. Security exception for cost

There are **no private endpoints in `dev`**: each one has a monthly charge that the budget cannot absorb. Services have public endpoints that accept only Entra ID identities. Revisit before `prod` (PRD NFR-4).

## 7. Not decided yet

| Item | Decide by |
|---|---|
| D7: which actions need approval, and what approval means with one person | Before P4 |
| API Management tier for the AI gateway, given its cost | Before P5 |
| Private networking for `prod` | Before P6 |

## 8. To check during the build

- AI Search Free tier limits against AD-8.
- Prompt Shields availability and cost for the chosen deployments.
- Container Apps cold start against the 2-minute answer target.
