# ADR 0006: Python for agents, tools and Functions

- **Status:** Proposed (decision made by Shailesh on 2026-12-10; this document still needs his sign-off)
- **Date:** 2026-12-10
- **Decision:** D5 ([#12](https://github.com/Shaileshchaskar81/explore-azure2027/issues/12))
- **Deciders:** Shailesh Chaskar (product owner)
- **Sign-off:** pending, issue [#24](https://github.com/Shaileshchaskar81/explore-azure2027/issues/24)
- **Signed off by / on:** not yet signed off

## Context

The platform needs one main language for the agents, their tools, the MCP server, the API, the chat bot and any Azure Functions. This is a one-person capstone ([ADR 0002](0002-build-vs-buy-vs-extend.md)), so learning value and a single toolchain matter.

## Options considered

| Option | For | Against |
|---|---|---|
| **Python** | The language of the AgentOps study plan. Supported by Microsoft Agent Framework, the Azure AI SDKs and Azure Functions. Most agent and evaluation samples exist in Python. Kuber's design already uses it | Needs discipline with typing and dependencies in a larger codebase |
| **.NET** | Strong typing and performance. Also supported by Microsoft Agent Framework | A second ecosystem to learn alongside the AI topics. Fewer evaluation examples |

## Decision

Use **Python** for all application code: agents, tools, MCP server, API, bot and Functions. Target **Python 3.12**.

## Consequences

- One toolchain: type hints, `pytest`, and pinned dependencies in every service.
- Azure sign-in in code uses `DefaultAzureCredential` and managed identities.
- The development machine has Python 3.13. Use a 3.12 virtual environment so local runs match the target.
- Kuber's prompt names Python 3.11. Where the two differ, this ADR applies; the prompt is updated at its next sign-off.
- This does not choose the agent framework (D1) or the hosting (D3). Those have their own ADRs.
