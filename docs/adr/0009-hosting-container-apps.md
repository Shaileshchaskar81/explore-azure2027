# ADR 0009: Azure Container Apps for hosting

- **Status:** Proposed (decision made by Shailesh on 2026-12-10; this document still needs sign-off)
- **Date:** 2026-12-10
- **Decision:** D3
- **Deciders:** Shailesh Chaskar (product owner)
- **Sign-off:** pending, issue [#29](https://github.com/Shaileshchaskar81/explore-azure2027/issues/29)
- **Signed off by / on:** not yet signed off

## Context

The API, bot, MCP server, agents and pilot app need somewhere to run within INR 2200 a month.

## Options considered

| Option | For | Against |
|---|---|---|
| **Container Apps (consumption)** | Scales to zero; runs any container; built-in HTTPS | Cold start after idle |
| **AKS** | Most learning about Kubernetes | Nodes bill all the time and would use most of the budget |
| **Azure Functions** | Very cheap | Awkward for long agent conversations |

## Decision

Run our services and the pilot app on **Azure Container Apps** on the consumption plan, with a minimum of zero replicas. Functions may be used for small event handlers.

## Consequences

- The first request after idle is slower.
- Images are stored in GitHub Container Registry, which avoids a monthly registry charge. The repo is public, so images must contain no secrets or IDs.
