# I Wrote 12 Decision Records Before My First Agent. Here's What Broke Anyway.

*Part 1 of a series on building an Azure SRE agent platform with BMAD and AI agents.*

I'm building a team of AI agents to investigate incidents on Azure. Two weeks in, no agent exists yet. What exists is a product brief, a requirements document, an architecture, twelve decision records, a budget alert and a development environment I can delete and rebuild from a pipeline.

If that sounds like overkill for a side project, I thought so too, until the paperwork caught two mistakes that would have been expensive later. Both are below.

## Why spec first

The idea is simple. On-call engineers lose much of an incident gathering context from logs, dashboards, tickets and old runbooks. I want a commander agent that takes a question such as "why is this service slow?", hands the work to specialist agents, and returns an answer with its evidence.

That is a big scope for one person. With an AI assistant that can produce code in seconds, the risk isn't writing too little. It's building a lot of the wrong thing, very quickly. So I wrote the spec first.

## The method

I use [BMAD](https://github.com/bmad-code-org/BMAD-METHOD), a method that gives AI agents the roles of a software team: analyst, product manager, architect, developer. Each role produces a document that the next one builds on.

![The BMAD flow: brief, PRD, architecture, stories, build and verify, with sign-off gates between stages](spec-first-flow.png)

Significant choices get their own **architecture decision record (ADR)**: the context, the options, the decision and its consequences.

The gates are what make it work. A document isn't approved until I sign it off on a GitHub issue, and the approval is recorded in the document itself. Whole phases have gates too. Phase 0 had four exit criteria: an approved PRD, an approved architecture, every core decision made, and a development environment deployed from a pipeline. On 12 December I checked each one against its evidence before moving on.

I'm the only human here, so I'm the product owner, architect, developer and approver. The AI agents draft; I decide. To be clear, an AI wrote most of these documents. My part is choosing between options, signing off, and saying "apply" before anything touches Azure.

If you're wondering whether this is just Waterfall again, it isn't quite. Each phase is small, documents get revised when facts change, and a working slice shipped before the architecture was finished.

## Mistake one: an assumption that didn't survive

My approved brief said the platform would run in Central India, with all data and model processing kept in India. It also marked one thing as an assumption: that the models available there would be good enough.

They weren't available in a form I could use. Checking during the architecture stage, Central India offered Azure OpenAI models only as reserved capacity, far above my budget, and it wasn't on the supported region list for Azure AI Foundry Agent Service.

| Option | Upside | Downside |
| --- | --- | --- |
| South India, current GPT-5 family models | Pay per use | Requests may be processed outside India |
| South India, an older model kept in-region | Processing stays in India | Legacy model, due to retire around April 2027 |
| Stay in Central India | Matches the brief | No affordable models |

I chose the first, with a condition written into the decision record: it's acceptable only because the platform handles synthetic data. Real data needs a new decision.

This cost me a document edit. Found after the infrastructure code, it would have cost a rebuild.

## Mistake two: IDs in my public logs

My repo is public, so its pipeline logs are public. One acceptance criterion for the environment story was that no subscription or tenant ID appears in them. I had a script that masked IDs, and I marked the criterion as met.

While reviewing the plan for the next story, I found an ID-like string in a public log. It was the Terraform provider printing one value that is the base64 encoding of several IDs joined together, including the tenant and the subscription. My script masked the plain IDs but not that. It was in the logs of five pipeline runs.

What I did, in order:

1. Wrote the correction into the story that had claimed the criterion was met, instead of quietly fixing it.
2. Fixed the script so that it masks the encoded form.
3. Deleted the five affected runs, after approving that.
4. Scanned every remaining run log and found no other copy.

The cost is that the evidence for the earlier story now points to logs that no longer exist, and the story says so. I'd rather have that than a record that looks cleaner than it was.

## What held up: the budget alert and the rebuild

The first story was a monthly budget of about US$25 with email alerts, in Terraform, on my own pay-as-you-go subscription. It had seven acceptance criteria, and the last one mattered most: after apply, a test notification in my inbox. "Terraform apply succeeded" is not the same as "I will hear about it when spend goes up". The story stayed open until the email arrived.

The second was the development environment: a network, a key vault, a log workspace and some identities, created by a GitHub Actions pipeline. The criterion I cared about was that I could delete it and bring it back. Four runs, each approved by me before it could touch Azure:

| Run | Result |
| --- | --- |
| Deploy | 7 resources added |
| Deploy again | 0 changes |
| Destroy | 7 resources removed |
| Rebuild | 7 resources added, then a plan showing no drift |

The pipeline signs in without any stored password and deploys only from the main branch. If I'm not using the environment, I can remove it and stop paying for it.

## What was awkward

- **Documents drift.** At one point my status page still described the project as it was two weeks earlier, with no budget alert, after the alert was live.
- **Evidence can be wrong too.** The public-log criterion was marked met, with evidence, and it wasn't. A gate is only as good as the check behind it.
- **Approving your own work is odd.** With one person, a sign-off isn't a second pair of eyes. I still find it useful as a deliberate pause, but it isn't a review.
- **It's a lot of paper before much software.** For a weekend script, this would be absurd. For a multi-agent system that may one day change cloud resources, I think it's worth it. I haven't proved that yet.

## What's next

A small two-service sample application is deployed. It scales to zero when idle, shows one trace across both services, and survived its own destroy-and-rebuild test. It now needs five injected faults. Then comes the first useful behaviour: one agent that queries the telemetry, and the commander that asks it, so "why is this service slow?" gets an answer citing the queries behind it. The bar is at least 80% on a set of 20 or more test questions.

Part 2 will cover whether the specs held up once agents were running against real faults.

If you want to try this on your own project, start smaller than I did:

1. Write one page on the problem and what's out of scope.
2. Record your next real decision as an ADR, including the options you rejected.
3. Give your next task acceptance criteria that need evidence, then let the AI write the code.
