# ADR 0004: IDE chat intake through the platform's MCP server

- **Status:** Proposed (decision made by Shailesh on 2026-11-29; this document still needs his sign-off)
- **Date:** 2026-11-29
- **Decision:** D12 (IDE chat intake channel; part of E5)
- **Deciders:** Shailesh Chaskar (product owner)
- **Sign-off:** pending, issue [#8](https://github.com/Shaileshchaskar81/explore-azure2027/issues/8)
- **Signed off by / on:** not yet signed off

## Context

- Shailesh spends much of his working day in VS Code and Claude Code. Being able to ask the platform "why is service X slow?" from the IDE, without switching to Slack, is useful on its own and a natural channel for a team of one.
- ADR 0003 made Slack (through a Teams-ready Azure Bot Service bot) the ChatOps and approval channel. P1 builds the API and CLI first.
- ADR 0002 says to lean toward what AI-103, AI-500 and AgentOps series Part 4 cover. Building and securing an MCP server is part of that, and D2 already leans toward MCP for tools.
- IDE agents such as GitHub Copilot Chat in agent mode and Claude Code **call tools on their own**, often without a human reviewing each call. Any tool exposed to them has to be safe to call without supervision.
- The non-negotiables apply: Entra ID authentication, every action traceable to a user, one trace across agents, and data kept in India (R8).

## Options considered

| Option | Pros | Cons | Verdict |
|--------|------|------|---------|
| **No IDE intake** | Nothing to build or secure | Loses a cheap, high-use channel and the MCP-server learning goal | Rejected |
| **Platform MCP server (remote, over the P1 API)** | One server works with any MCP client (Copilot Chat, Claude Code and others); it is the cross-client standard; it reuses the P1 API; strong learning value; $0 extra | One more endpoint to secure; IDE agents call tools autonomously; answers pass through the IDE vendor's model service | **Chosen** |
| **GitHub Copilot Extension (GitHub App)** | Native in Copilot Chat | Works with only one client; needs a GitHub App; MCP is the cross-client standard | Rejected |
| **Direct API calls from IDE scripts** | Simple | The CLI already covers this; no conversational integration with the IDE agent | Rejected (the CLI covers it) |

## Decision

1. **The platform exposes a remote MCP server.** It is a thin layer over the P1 API, hosted on the same Container Apps environment as the API. Hosting follows the direction of section 10 and ADR 0002; D3 still needs its own ADR, and this server moves with the API if D3 decides otherwise.
2. **Clients:** GitHub Copilot Chat (VS Code agent mode) and Claude Code connect as MCP clients. Their questions reach **Arjun (SRE Commander Agent)** the same way as Slack, API and CLI requests, so they get the same grounded, cited answers.
3. **Starting tools:**
   - `ask_sre(question)`: a free-text question to Arjun.
   - `get_incident(id)`: read an incident's findings and RCA draft.
   - `get_slo_status(service)`: read SLO status. Until Dhruv (Reliability Agent, P5) exists, this returns what Sanjaya (Observability Agent) can compute, and says so in its output.
4. **Guardrails:**
   - **Read-only.** IDE chat can ask questions and read findings. It cannot run fixes. The server offers no write or remediation tools. A fix it proposes is sent to the **Slack approval gate (ADR 0003)** and runs only after approval there. Reason: IDE agents call tools autonomously.
   - **Entra ID sign-in (OAuth)** on the remote MCP server, following the MCP authorization flow. Every call is attributed to a signed-in user. There are no anonymous calls and no shared keys. The server reaches the API with its own managed identity and a read-only role.
   - **One trace.** The MCP call starts or continues the trace, and the trace context carries on into Arjun and the specialists, following the OpenTelemetry GenAI semantic conventions.
   - **Data residency.** Answers shown in IDE chat pass through GitHub's and Anthropic's model services. This is the same class of issue as Slack and PagerDuty, so it is folded into **R8** rather than opened as a new risk.
5. **Placement:** epic **E5** (channels), as a **P2 story** delivered alongside the Slack bot. P1 builds the API first, and the MCP server sits on top of it.
6. **Microsoft 365 Copilot is separate.** It needs an M365 tenant licence, like Teams, so it stays in P5 as in the L1 architecture diagram.
7. **Cost:** $0 extra. The server runs on the existing Container Apps consumption plan, within the US$25/month budget.

## Consequences

- **New P2 exit criterion:** "From Claude Code or Copilot Chat, ask an incident question through the platform MCP server and get the same grounded, cited answer as in Slack; the trace shows one trace ID from the MCP call through Arjun."
- **E5** now covers IDE chat through MCP. The PRD needs a story for it in P2, with read-only and identity tests as acceptance criteria.
- **D7 (approval model):** a fix proposed from IDE chat is a proposal only. D7 must define how it is handed to the Slack gate and how the requester and the approver are recorded. With one human (R7) they are usually the same person.
- **R8 widened** to cover IDE chat answers going through GitHub's and Anthropic's model services. The same mitigation applies: return summaries and links, and use synthetic pilot data, or record a documented exception.
- **R3 (prompt injection) applies in both directions.** Tool output that contains log or ticket text is untrusted input to the IDE agent. The server should return structured, cited findings rather than raw log dumps.
- **Audit:** every MCP call is logged with the user, the tool, the arguments and the trace ID, in the platform's own store (not in the IDE).
- **Reversibility:** the MCP server is a thin adapter. Removing it or adding clients does not change Arjun or the specialists.
