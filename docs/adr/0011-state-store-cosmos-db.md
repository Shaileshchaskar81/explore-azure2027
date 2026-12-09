# ADR 0011: Cosmos DB serverless for state and audit

- **Status:** Proposed (decision made by Shailesh on 2026-12-10; this document still needs sign-off)
- **Date:** 2026-12-10
- **Decision:** D8
- **Deciders:** Shailesh Chaskar (product owner)
- **Sign-off:** pending, issue [#29](https://github.com/Shaileshchaskar81/explore-azure2027/issues/29)
- **Signed off by / on:** not yet signed off

## Context

Agents are stateless. Investigations, conversations and the audit trail need a store.

## Options considered

| Option | For | Against |
|---|---|---|
| **Cosmos DB (serverless)** | Pay per request; flexible documents; covered by the exams | Poor choice of partition key is hard to change later |
| **Table Storage** | Cheapest | Very limited queries |

## Decision

Use **Azure Cosmos DB for NoSQL, serverless**. Investigations and audit records are partitioned by investigation ID.

## Consequences

- Access is through managed identity; account keys are disabled.
- Audit records are only ever added, never updated. The application's role must not allow deleting them.
