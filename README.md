# explore-azure2027: Azure AI-Powered SRE Multi-Agent Platform

A multi-agent AI platform on Azure. It helps SRE, DevOps, Platform and Security teams observe, understand, automate and keep Azure workloads reliable. An alert or a question in Teams goes to a Commander agent. The Commander hands the investigation to specialist agents, proposes a fix, waits for a human to approve it, checks recovery against SLOs (service level objectives), then closes the incident in ServiceNow.

> **Status:** Phase P0 (Foundations). Planning has started and no platform code exists yet. Live status is in [docs/status/STATUS.md](docs/status/STATUS.md) and on the [dashboard](https://shaileshchaskar81.github.io/explore-azure2027/).

## Architecture (original concept)

![Azure AI-Powered SRE Multi-Agent Platform: user channels, Azure AI Foundry, the SRE Commander agent, seven specialist agents, tools and automation, data and integration, and automation and remediation layers, with the seven-step end-to-end flow](docs/architecture/platform-concept-v0.png)

This is the starting concept. These decisions have changed it since:

- **Agent names:** the Commander is **Arjun**, and the specialists have names too (see [The agents](#the-agents)).
- **Chat and approvals:** Slack first through Azure Bot Service, ready for Teams later ([ADR 0003](docs/adr/0003-paging-and-chatops-channels.md)). Teams and Microsoft 365 Copilot need an M365 tenant, so they come later.
- **IDE chat:** GitHub Copilot Chat and Claude Code can ask questions through a read-only MCP server ([ADR 0004](docs/adr/0004-ide-chat-intake-via-mcp.md)).
- **Paging:** PagerDuty Free ([ADR 0003](docs/adr/0003-paging-and-chatops-channels.md)).
- **Pilot workload:** a sample app on Container Apps rather than AKS, in one Pay-As-You-Go subscription with environments separated by resource group.

The full architecture document (`docs/architecture.md`) comes later in P0.

## The agents

| Name | Role | What it does |
|------|------|--------------|
| **Chanakya** | Program Orchestrator | Runs the project with BMAD and keeps the status files up to date. This is the only agent that exists today. |
| **Arjun** | SRE Commander | Understands each request, makes a plan, delegates to the specialists and combines their findings |
| **Vishwakarma** | Cloud Platform | AKS, VMs, networking, capacity and IaC (Resource Graph, ARM, Bicep/Terraform) |
| **Sanjaya** | Observability | Metrics, logs, traces and SLO/SLI analysis (Azure Monitor, KQL, Prometheus, Grafana) |
| **Bheem** | Incident Response | Alert triage, root cause analysis (RCA), remediation and notifications (ServiceNow, PagerDuty, Teams) |
| **Kavach** | Security & Compliance | Security posture, threats, identity and policy (Defender, Sentinel, Entra ID, Azure Policy) |
| **Kuber** | FinOps | Cost analysis, rightsizing, idle resources (Cost Management, Advisor) |
| **Dhruv** | Reliability | SLOs, error budgets and deployment guardrails |
| **Vyasa** | Knowledge / RAG | Searches runbooks, past RCAs and internal docs (Azure AI Search) |

## Delivery plan

The platform is built in thin vertical slices. Each phase ends with a demo and has exit criteria that must be met before the next phase starts.

| Phase | Delivers |
|-------|----------|
| P0 | Foundations: PRD, architecture, ADRs, landing zone through IaC, CI/CD |
| P1 | Arjun and Sanjaya, read-only, behind an API, with evals |
| P2 | Vyasa and a Teams bot with Entra ID single sign-on |
| P3 | Read-only incident loop: Bheem and Vishwakarma, with ServiceNow and PagerDuty |
| P4 | Automated fixes that need human approval in Teams |
| P5 | Dhruv, Kavach, Kuber, plus Grafana and Copilot M365 channels |
| P6 | Production readiness and a pilot with one team |

The 14 epics and 8 open architecture decisions (D1–D8) are tracked in [docs/status/project-status.yaml](docs/status/project-status.yaml).

## Working with Chanakya

The project uses the [BMAD Method](https://github.com/bmad-code-org/BMAD-METHOD). In Claude Code, invoke the `sre-program-orchestrator` agent and send it a command:

| Command | Purpose |
|---------|---------|
| `*status` | Report where the project stands, without changing anything |
| `*next` | Recommend the next action and carry it out once you approve |
| `*brief` / `*prd` / `*arch` | Write or revise a planning doc |
| `*adr <topic>` | Draft an architecture decision record |
| `*story` / `*dev` / `*review` | Draft a story, implement it, review it |
| `*risk` / `*phase-gate` / `*weekly` | Update the risk log, check phase exit criteria, write the weekly status |

Chanakya never makes changes in Azure, merges a PR or touches production without explicit approval. It also never marks work done without evidence.

## How we work with AI agents

AI agents such as Claude Code work in this repo under written rules. Read [AGENTS.md](AGENTS.md) first. [CLAUDE.md](CLAUDE.md) points Claude Code to the same file. A rule written down is only advice, so the ones that matter most are also checked:

- **Permission prompts.** [.claude/settings.json](.claude/settings.json) makes Claude Code ask before `terraform apply`, `terraform destroy`, `az ... delete`, `gh pr merge` and `gh run delete`. The list is short on purpose: it covers the commands that `AGENTS.md` rules 1 and 7 name, not every command that could change something. The real protection against a mistaken apply is still the approval gate on the `dev` environment in GitHub.
- **Harness checks.** The `Harness checks` workflow fails a pull request if a Terraform state, plan or `*.tfvars` file is tracked, or if `AGENTS.md` names a path that does not exist. It also runs a test of `infra/redact.sh` that uses made-up IDs.
- **Pull request template.** [.github/pull_request_template.md](.github/pull_request_template.md) gives every reviewer, human or AI, the same checklist.
- **A human decides.** Shailesh approves every merge and every change in Azure. Agents show a plan first and never print IDs, emails or secrets.

## Repository layout

```
prompts/sre-platform-orchestrator.prompt.md   Master prompt (the source of truth)
.claude/agents/sre-program-orchestrator.md    Same prompt packaged as a Claude Code agent
docs/
  adr/            Architecture decision records
  prd/            Sharded PRD
  architecture/   Sharded architecture
  stories/        BMAD story files
  qa/gates/       QA gate results
  status/         project-status.yaml, STATUS.md, risks.md, decisions-log.md, session-log.md
```

If you edit the master prompt, rebuild the agent file from it so the two stay the same.

## Getting started

1. Fill in section 10 (project context) of the master prompt.
2. Install BMAD: `npx bmad-method install`
3. Ask Chanakya for `*brief`.
