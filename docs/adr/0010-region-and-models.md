# ADR 0010: South India region and GPT-5 family models

- **Status:** Proposed (decision made by Shailesh on 2026-12-10; this document still needs sign-off)
- **Date:** 2026-12-10
- **Decision:** D6
- **Deciders:** Shailesh Chaskar (product owner)
- **Sign-off:** pending, issue [#29](https://github.com/Shaileshchaskar81/explore-azure2027/issues/29)
- **Signed off by / on:** not yet signed off

## Context

Checked on 2026-12-10 against the subscription and Microsoft's documentation:

- Central India offers Azure OpenAI models only as global provisioned (reserved) capacity, far above the budget, and is not on the Agent Service region list.
- South India is on that list and has pay-as-you-go quota. Its GPT-5 family deployments are Global Standard, which may process requests outside India. Of the current text models, only the older gpt-4.1-mini is offered for processing inside the region, and it is marked Legacy.

## Options considered

| Option | For | Against |
|---|---|---|
| **South India, GPT-5 family, Global Standard** | Current models, pay per use | Requests may be processed outside India |
| **South India, gpt-4.1-mini, regional** | Processing stays in India | Legacy model, retiring around April 2027 |
| **Central India** | Matches the brief | No affordable models |

## Decision

- Deploy the platform in **South India** (`southindia`).
- Use **Global Standard** deployments: **gpt-5.4-mini** for Arjun and the specialists, **gpt-5.4-nano** for cheap tasks such as routing and summarising, and **text-embedding-3-small** for search.
- This is acceptable **only because the platform handles synthetic data**. Real data needs a new decision first.

## Consequences

- Replaces "Central India" and in-region model processing in the brief, in section 10 of the orchestrator prompt and in PRD NFR-5. PRD revision 2 records this.
- Model names live in configuration, so a model can be changed without code changes. Each change must pass the eval set.
- The budget resource group from story 1.2 is unaffected.
