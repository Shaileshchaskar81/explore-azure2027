# ADR 0002: Build all agents ourselves (no buy, no extend)

- **Status:** Proposed (decision made by Shailesh on 2026-11-29; this document still needs his sign-off)
- **Date:** 2026-11-29
- **Decision:** A3 (brief open question 8)
- **Deciders:** Shailesh Chaskar (product owner)
- **Sign-off:** pending, issue [#3](https://github.com/Shaileshchaskar81/explore-azure2027/issues/3)
- **Signed off by / on:** not yet signed off

## Context

Three options were weighed:

- **Build** all nine agents on Azure AI Foundry.
- **Extend** Microsoft's managed Azure SRE Agent.
- **Buy** a vendor AIOps tool.

This project is Shailesh's **AgentOps capstone**. Its main goal is learning and a portfolio that shows it, not the fastest route to a working SRE tool. The goals come from the AgentOps series (Part 3: certification plan, Part 4: multi-agent, A2A and capstones):

- Pass **AI-103** (Azure AI Apps and Agents Developer), then **AI-500** (Multi-Agent AI Solutions Expert).
- Show the three capstone levels in one platform:
  - **A: single grounded agent.** Foundry agent, AI Search over runbooks, read-only tools over MCP, tracing, an eval set, Prompt Shields, a token budget.
  - **B: multi-agent incident response.** Agents talk over A2A, one trace ID runs across agents, A2A and MCP, a human approval gate in Teams, an SLO dashboard, a kill switch and read-only fallback, and a game day with a published postmortem.
  - **C: governance.** API Management AI gateway, per-agent token limits and cost chargeback, an agent inventory, Agent Governance Toolkit policy checks.
- End with a portfolio repo: README with an architecture diagram and a multi-agent trace screenshot, plus `/infra`, `/evals`, `/slo`, `/runbooks`, `/postmortems`.

## Decision

**Build.** We build all nine agents (Chanakya runs the programme; the platform is Arjun, Vishwakarma, Sanjaya, Bheem, Kavach, Kuber, Dhruv and Vyasa) and the supporting layers ourselves. We do not adopt Azure SRE Agent or a vendor AIOps product as part of the platform.

## Consequences

- **Scope stays large for one person.** The thin-slice phase plan (P0–P6) and the phase gates matter even more. The milestones line up with the capstones:
  - P1–P2 is capstone A level.
  - P3–P4 is capstone B level.
  - P5–P6 adds capstone C.
- **Learning goals are requirements.** The PRD treats AI-103 and AI-500 skill coverage, OpenTelemetry tracing, evals and the game day as first-class acceptance criteria, not extras.
- **Open decisions should lean toward what the exams and the series cover.** These still need their own ADRs:
  - D1: Microsoft Agent Framework with Foundry Agent Service.
  - D2: MCP for tools and A2A between agents.
  - D4: IaC deployable with `azd`.
- **Cost:** build-only keeps spend to consumption-priced services on the Pay-As-You-Go subscription. The P0 budget slice (ADR 0001) comes first.
- **Allowed:** Azure SRE Agent may still be used as an informal reference to learn from. It is not a dependency and not a gate.
