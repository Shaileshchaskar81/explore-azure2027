# ADR 0007: Microsoft Agent Framework with Foundry Agent Service

- **Status:** Proposed (decision made by Shailesh on 2026-12-10; this document still needs sign-off)
- **Date:** 2026-12-10
- **Decision:** D1
- **Deciders:** Shailesh Chaskar (product owner)
- **Sign-off:** pending, issue [#29](https://github.com/Shaileshchaskar81/explore-azure2027/issues/29)
- **Signed off by / on:** not yet signed off

## Context

Arjun has to plan, delegate to specialists and combine their findings, in Python ([ADR 0006](0006-language-python.md)). The capstone leans toward what AI-103 and AI-500 cover ([ADR 0002](0002-build-vs-buy-vs-extend.md)).

## Options considered

| Option | For | Against |
|---|---|---|
| **Microsoft Agent Framework + Foundry Agent Service** | 1.0 released April 2026. Supports MCP and A2A. Matches both exams | Young framework; APIs still gain features |
| **Another framework, such as LangGraph** | Widely used, large community | Less relevant to the exams; less direct Foundry integration |

## Decision

Write agents with **Microsoft Agent Framework** (Python). Use **Azure AI Foundry Agent Service** for model access, hosted tools and tracing. Arjun orchestrates; specialists do not call each other.

## Consequences

- Package versions are pinned, and upgrades are their own change.
- Agent logic stays in this repo, so it can be tested without Azure by replacing the model client.
