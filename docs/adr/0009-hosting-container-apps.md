# ADR 0009: Azure Container Apps for hosting

- **Status:** Accepted
- **Date:** 2026-12-10
- **Decision:** D3
- **Deciders:** Shailesh Chaskar (product owner)
- **Sign-off:** signed off, issue [#29](https://github.com/Shaileshchaskar81/explore-azure2027/issues/29)
- **Signed off by / on:** Shailesh Chaskar, 2026-12-10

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

## Update, 14 December 2026: the environment has a standing cost

The consequence "scales to zero" holds for the apps, not for the environment under them. The Azure
bill showed about INR 33 a day (Load Balancer about 28, Virtual Network about 5) for
`cae-sre-dev` with every app at zero copies. Because the environment is attached to our virtual
network, Azure keeps a load balancer and a public IP behind it all the time. At about INR 1,000 a
month that is nearly half of the budget, for nothing.

Decision (not a change to the choice of Container Apps): the environment now exists only while an
app is wanted. A deploy with both image tags empty removes the apps and the environment, and
everything that holds data stays: the log workspace and its telemetry, Cosmos DB, the AI account,
the Key Vault, the network and the identities. A deploy with the tags brings them back. While
parked, the pilot app and the API are off, so no fault test or `ask` works. The next unpark gives
the apps new addresses.
