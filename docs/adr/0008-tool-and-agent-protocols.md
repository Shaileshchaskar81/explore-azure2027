# ADR 0008: MCP for tools, A2A between agents

- **Status:** Proposed (decision made by Shailesh on 2026-12-10; this document still needs sign-off)
- **Date:** 2026-12-10
- **Decision:** D2
- **Deciders:** Shailesh Chaskar (product owner)
- **Sign-off:** pending, issue [#29](https://github.com/Shaileshchaskar81/explore-azure2027/issues/29)
- **Signed off by / on:** not yet signed off

## Context

Agents need to read data sources and, from P3, call each other across service boundaries.

## Options considered

| Option | For | Against |
|---|---|---|
| **MCP for tools, A2A between agents** | Open standards, covered by the exams, reusable by editor clients | More moving parts than direct function calls |
| **Native function tools only** | Simplest | Tools cannot be reused; no A2A learning |
| **OpenAPI tools** | Good for existing REST services | Weaker fit for the editor clients |

## Decision

- Data sources are exposed to agents as **MCP tools**. A tool used by only one agent may start as a native function tool with the same input and output shape.
- Agents talk **in-process in P1 and P2**, and over **A2A from P3**.

## Consequences

- Every tool is declared as read or write. Until P4, only read tools exist.
- The specialist interface is the same in-process and over A2A, so moving in P3 does not change Arjun's logic.
