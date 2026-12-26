# Session log

## 2026-11-29: Session 1 (kickoff) [Role: Orchestrator]
- New project, no prior state.
- Moved the prompt to `prompts/` and created the Atlas agent (renamed to Chanakya later that day) at `.claude/agents/sre-program-orchestrator.md`.
- Scaffolded `docs/` (adr, stories, qa/gates, prd, architecture, status).
- Seeded `project-status.yaml` with P0–P6, E1–E14 and D1–D8. Seeded the RAID, decisions and STATUS files.
- Opened blocker B1: section 10 project context missing.
- Next: section 10 values, then BMAD install, then `*brief`.

## 2026-11-29: Session 2 (`*brief`) [Role: Analyst]
- Loaded state and reconciled it with the repo. BMAD v6.12.4 is installed at `_bmad/`, with 29 skills under `.claude/skills/`. The state file still listed "Install BMAD" as a next action, so I fixed that. Git still has only the initial commit, and all scaffold work is uncommitted.
- Recorded story 1.1 "Repo scaffold and BMAD install" under E1 as `in_progress`, not done, because nothing is committed or merged.
- Drafted `docs/brief.md` with the BMAD `bmad-product-brief` template, Fast path. `uv` is missing, so I skipped the memlog and customization-resolver steps and did not create a `.memlog.md` or run folder. The brief was written straight to `docs/brief.md`. Every inferred value is tagged `[ASSUMPTION]`, and the section 10 gaps are listed under Open Questions.
- Raised a build vs. buy vs. extend question (Azure SRE Agent and vendor AIOps tools) for the human to answer before the PRD is approved.
- Logged decision: BMAD v6, not v4. Added RAID item I2 (`uv` missing).
- Next: Shailesh reviews the brief and supplies section 10. After that, commit on a branch, then `*prd`.

## 2026-11-29: Session 3 (section 10 context) [Role: Orchestrator]
- Derived the project context from the signed-in Azure CLI session using read-only commands only (az account, group, resource, provider and model list). Nothing was created or changed.
- Found: one Pay-As-You-Go subscription; Central India is the main region; every resource group is empty; no budget is set; GPT-4.1, GPT-4o, o1 and o4-mini are available in Central India.
- Filled in prompt section 10 with [DERIVED] and [ASSUMED] tags, and synced the agent file.
- B1 is partially resolved. Added R4 (no budget alert), R5 (one subscription for all environments) and I3 (no workload to observe).

## 2026-11-29: Session 4 (Kuber agent reconciled) [Role: Orchestrator]
- Found the new agent `.claude/agents/kuber-cost-governance.md` (Kuber, FinOps: Terraform, GitHub Actions and Python Functions for budgets, alert routing and safe remediation).
- Compared it with the section 10 facts. It assumes two subscriptions (there is one), and Terraform and Python (D4 and D5 are still open). It would write README.md and docs/ files here.
- Added decision D9 (where Kuber lives and how it is adapted) and risk R6.

## 2026-11-29: Session 5 (`*brief` update mode) [Role: Analyst / Orchestrator]
- Loaded state and reconciled it with the repo. Git still has only the initial commit; all scaffold work is uncommitted. No `cost-governance/` folder exists yet. Section 10 is synced in both the prompt and the agent file, now with [DERIVED] / [CONFIRMED] tags. ADR 0001 (D9) is Accepted, and the Kuber agent file has its "Placement (ADR 0001)" override.
- Rewrote `docs/brief.md` as revision 2 (still `status: draft`). Replaced every section 10 `[ASSUMPTION]` with the fact: one Pay-As-You-Go subscription with RG-separated environments, Central India, data in India, no DR region, team of one, pilot is a sample app on Container Apps (not AKS) with fault injection, ServiceNow PDI in P3, no PagerDuty in the subscription, runbooks/RCAs written in this repo, consumption-priced services. Added the Kuber P0 budget slice as the first P0 deliverable. Framed build vs. buy vs. extend neutrally and kept it open.
- `project-status.yaml`: D9 decided (ADR 0001). B1 resolved today. Added story 1.2 "P0 budget slice (Kuber, cost-governance/)" as draft under E1. Story 1.1 stays in_progress (Shailesh handles the branch and PR). Next actions refreshed. Health stays amber: no budget applied yet, A3 open, nothing committed.
- RAID: I1 and A2 closed. R4 now "mitigation planned: story 1.2". R6 mitigated by ADR 0001. A1 widened to cover in-region model processing. DP1 narrowed to the ServiceNow PDI. Added R7 (team of one: only builder and only approver, so approvals are self-approvals).
- Decisions log: section 10 confirmed by Shailesh; D9 cross-referenced. Dropping PagerDuty from P3 is left as an `[ASSUMPTION]` in the brief (open question 4), not logged as a decision.
- No Azure commands, no git writes, no installs.

## 2026-11-29: Session 6 (A3 decided: Build) [Role: Analyst / Orchestrator]
- Read `docs/adr/0002-build-vs-buy-vs-extend.md` (Accepted). Decision: Build all agents ourselves. The project is Shailesh's AgentOps capstone: AI-103 then AI-500, with capstone levels A/B/C mapped to P1–P2, P3–P4 and P5–P6.
- `docs/brief.md` revision 3 (still `status: draft`): replaced the neutral build/buy/extend paragraph with the decision and removed its `[ASSUMPTION]` tag. Added a "Learning Goals (capstone)" section covering the exams, the A/B/C to phase mapping, the portfolio folders (`/infra`, `/evals`, `/slo`, `/runbooks`, `/postmortems`) and ADR 0002's lean on D1/D2/D4, and stated that the learning goals are PRD requirements. Added capstone-evidence and certification rows to the success criteria. New open question: how the portfolio folders relate to `docs/runbooks/`, `docs/rca/` and `cost-governance/`.
- `project-status.yaml`: A3 recorded under `open_decisions` as decided (ADR 0002). Next actions refreshed: "decide A3" removed; commit/PR, `*story 1.2` and the D4/D5 ADRs kept.
- RAID: A3 closed by ADR 0002. R7 noted as larger because the scope stays large. Decisions log cross-references ADR 0002.
- Still open for Shailesh: budget amount (story 1.2) and PagerDuty in P3.
- No Azure commands, no git writes, no installs.

## 2026-11-29: Session 7 (budget and paging) [Role: Orchestrator]
- Shailesh set the monthly budget at US$25; recorded in the brief, the decisions log and story 1.2.
- Asked for a free paging tool. Proposed the PagerDuty Free plan, with Azure mobile app push as the fallback. Waiting for confirmation.

## 2026-11-29: Session 8 (paging and ChatOps channels) [Role: Architect / Orchestrator]
- Reconciled first. Session 7 had set the budget at US$25 and proposed PagerDuty Free. Git now has PR #1 (commit 3daa6ac) with story 1.1 in `review`, plus 2 more commits. The "commit scaffold" next action was stale, so I replaced it with "merge PR #1". The US$25 amount was missing from the story 1.2 notes, so I added it.
- Wrote `docs/adr/0003-paging-and-chatops-channels.md` (Accepted).
  - Paging: PagerDuty Free. Main path is Bheem calling Events API v2. Fallback is an Action Group webhook, with an optional Function or Logic App to reformat. Optional P4 ack/resolve callbacks. Mobile app push. Keys only in Key Vault.
  - ChatOps: one bot on Azure Bot Service / M365 Agents SDK. Slack first, Web Chat as the fallback, Teams-ready. The D7 gate runs on Slack buttons with one approver.
  - Rejected: Google Chat, Google Meet, Grafana OnCall OSS (archived March 2026) and standalone Opsgenie (folded into JSM).
- `docs/brief.md` revision 4 (still draft):
  - Teams ChatOps replaced by "ChatOps bot on Azure Bot Service: Slack first, Teams-ready" in the loop, scope, P2 success criterion and later phases.
  - PagerDuty question decided and its `[ASSUMPTION]` removed. Channel cost $0 noted. Google Chat and Meet listed as out of scope.
- `project-status.yaml`:
  - Added D10 (paging) and D11 (ChatOps), both decided via ADR 0003.
  - P2 renamed, and its exit criterion reworded as requested. P3 criterion now names Slack and PagerDuty. E5 title updated.
  - Next actions and health comment refreshed.
- RAID: DP1 widened (PDI, PagerDuty Free, Slack workspace). Added DP2 (free-plan limits, including Slack's 90-day history) and R8 (Slack and PagerDuty hold data outside India, which conflicts with the residency constraint; decide before P2).
- Decisions log cross-references ADR 0003.
- No Azure commands, no git writes, no installs.

## 2026-11-29: Session 9 (IDE chat intake via MCP) [Role: Architect / Orchestrator]
- Reconciled first. The working tree was clean: Session 8's work, plus a new `docs/status/dashboard.html`, was committed as 6eb793f on `feat/p0-scaffold-bmad-brief` (PR #1). The "commit the post-PR revisions" next action was out of date, so I replaced it. The orchestrator prompt now includes a dashboard refresh in operating-loop step 6.
- Wrote `docs/adr/0004-ide-chat-intake-via-mcp.md` (Accepted).
  - Options: no IDE intake, a GitHub Copilot Extension, or direct API calls (the CLI covers these). Rejected in favour of a remote platform MCP server over the P1 API on the same Container Apps.
  - Tools: `ask_sre`, `get_incident`, `get_slo_status`. Until Dhruv exists in P5, `get_slo_status` returns what Sanjaya can compute.
  - Guardrails: read-only, with fixes going to the Slack gate; Entra ID OAuth on every call; one OTel GenAI trace.
  - Placement: an E5 story in P2. M365 Copilot stays in P5.
  - Also noted: R3 prompt injection applies in both directions, and hosting follows the current direction while D3 still needs its ADR.
- `docs/brief.md` revision 5 (still draft):
  - Intake line replaced with the exact wording requested.
  - MCP server added to P2 scope, to the channel cost line, to the P2 success criteria and to the out-of-scope list (no write tools).
  - R8 wording widened.
- `project-status.yaml`:
  - Added D12, decided via ADR 0004.
  - E5 title now includes IDE chat via MCP.
  - P2 has the new MCP exit criterion, so it now has 2 criteria.
  - Brief evidence, health comment and next actions refreshed.
- RAID: R8 widened to cover IDE chat through GitHub's and Anthropic's model services. No new risk opened.
- Decisions log cross-references ADR 0004.
- `docs/status/dashboard.html`: content only. ADRs 4, documents 16, ADR 0004 and dashboard rows added, decisions 7 made / 8 open, R8 text, next actions.
- No Azure commands, no git writes, no installs.

## 2026-11-29: Session 10 (spec-driven sign-off and GitHub setup) [Role: Orchestrator / PO]
- PR #1 merged (398d4af), so story 1.1 is done. Work continues on branch `chore/p0-sdd-signoff-github`.
- Sign-off fields added to ADRs 0001-0004 (Status back to Proposed), the brief frontmatter and both agent prompts. Each document links its sign-off issue.
- GitHub setup:
  - 18 labels and 7 milestones (P0-P6).
  - 15 P0 issues, #2-#16: sign-offs #2-#8 in priority order, R8 #9, story 1.2 #10, D4 #11, D5 #12, other ADRs #13, PRD #14, dev environment #15, chores #16.
  - Issue templates: sign-off, decision, story, risk.
  - The project board was not created because the gh token lacks the `project` scope.
- Workflows added:
  - `docs-ci.yml`: markdownlint, yamllint, offline link check, and a check that each prompt matches its agent file.
  - `secret-scan.yml`: gitleaks.
  - `pages.yml`: publishes the dashboard to GitHub Pages.
  - `signoff-check.yml`: checks the sign-off fields.
  - Markdown formatting rules are relaxed for now rather than reformatting documents that are still waiting for sign-off.
- Chanakya's prompt now has section 3.3 (spec sign-off), the `*signoff` and `*issues` commands, a GitHub issue check in its routine, and a guardrail on issue writes.
- `project-status.yaml` was checked with a real YAML parser (js-yaml) for the first time: it is valid.

## 2026-12-02: Session 11 (first sign-offs) [Role: Orchestrator]
- PR #17 merged (5bf9eec). GitHub Pages published the dashboard.
- Shailesh signed off #2 (Chanakya prompt) and #3 (ADR 0002) by commenting "Signed-off" and closing each issue.
- Sign-off commit: the prompt header now names who signed it off and when; ADR 0002 is Accepted, signed off by Shailesh on 2026-12-02. The status file and dashboard show 2 of 7.
- Next sign-off: #4, ADR 0001 (Kuber placement and the US$25 budget). It unblocks story 1.2 together with #6.

## 2026-12-02: Session 12 (diagram and third sign-off) [Role: Orchestrator]

- PR #19 merged: original concept diagram added to docs/architecture and the README.
- Shailesh signed off #4 (ADR 0001). Story 1.2 now waits only on #6 (Kuber prompt).

## 2026-12-02: Session 13 (brief and Kuber sign-offs) [Role: Orchestrator]

- Shailesh signed off #5 (brief, now approved) and #6 (Kuber prompt).
- Story 1.2 (#10) and the PRD (#14) are unblocked. Sign-offs #7 and #8 remain, needed before P2.

## 2026-12-10: Session 14 (story 1.2 build) [Role: SM / Dev]

- Story 1.2 drafted and approved with a budget of INR 2200 (the subscription bills in INR; October 2026 spend was about INR 13,700).
- Terraform written in cost-governance/, plus cost-ci.yml. fmt and validate pass; plan shows 3 to add, 0 to change, 0 to destroy.
- Nothing applied to Azure yet.
- Shailesh approved apply. Terraform created rg-sre-cost, ag-sre-cost and budget-sre-monthly; the second plan shows no changes.
- Test notification sent (service health sample); receipt to be confirmed.
- Shailesh confirmed the test email. Story 1.2 is done and R4 is closed. Next: D4 (#11) and D5 (#12).

## 2026-12-10: Session 15 (D4 and D5) [Role: Architect]

- Shailesh chose Terraform (D4) and Python (D5). Wrote ADR 0005 and 0006 as Proposed, with sign-off issues #23 and #24.
- Shailesh commented "Signed-off" on #23 and #24; ADR 0005 and 0006 set to Accepted.

## 2026-12-10: Session 16 (PRD draft) [Role: PM]

- Closed #11 and #12. Drafted `docs/prd.md` (BMAD fast path) and opened sign-off #27.
- Shailesh signed off the PRD on #27. Started the architecture.
- Checked Azure (read-only): Central India cannot host the models. Shailesh chose D1, D3, D6, D8 (D2 follows ADR 0002). Drafted architecture and ADRs 0007-0011; opened #29.
- Shailesh signed off #29. Drafted story 1.3 (dev environment).
- Story 1.3 approved. Upgraded Terraform to 1.17.3, wrote `infra/` and three workflows. Bootstrap plan: 9 to add. Not applied.

## 2026-12-12: Session 17 (story 1.3 bootstrap) [Role: Dev]

- Applied the bootstrap: 9 added, no further changes. Set up the GitHub dev environment. Closed #14 and #9.
- Ran the pipeline: deploy (7 added), repeat (0 changes), destroy (7), rebuild (7). Story 1.3 done.
- Story 1.3 closed (#15). Drafted ADR 0012, the D7 approval model, with sign-off issue #35.
- Shailesh signed off ADR 0012 (#35). D1-D8 all decided; all four P0 exit criteria met.
- Ran the P0 phase gate: all four exit criteria met with evidence. P0 closed, P1 started. Closed #13; #16 (chores) stays open.
- Chores #16 done: uv 0.13.14 installed (user scope), BMAD user_name set in the gitignored personal config. P0 milestone 20 of 20.

## 2026-12-12: Session 18 (P1 start) [Role: SM]

- P0 closed. Created six P1 story issues (#40 to #45) in the existing P1 milestone and on the board. Drafted story 1.4 (pilot app), awaiting approval.
- Shailesh approved story 1.4 with its three decisions. Wrote the two pilot services, two workflows and the Terraform for the Container Apps environment, Application Insights and the apps. Tests pass; not deployed.
- PR #47 merged; images built and public. Added a plan-only workflow (Infrastructure plan (dev)) so the plan can be reviewed before apply.
- Found that public pipeline logs contained one base64-encoded ID string holding the tenant and subscription IDs (5 runs). Fixed the redaction script; deleting the old run logs awaits Shailesh's approval. Story 1.4 plan: 4 to add, 0 to change, 0 to destroy.
- Merged the redaction fix and deleted the five affected runs. Scan of remaining run logs found no encoded ID.
- Story 1.4 first deploy: 4 added; repeat-plan check failed on Azure's default workload profile. Fixing with ignore_changes and a 45 s orders timeout (cold start).
- Story 1.4 deployed (second run passes). One connected trace across shop-web and shop-orders confirmed in Log Analytics; both apps scale to 0. Destroy and rebuild left.
- Story 1.4 done: destroy (11) and rebuild (11) passed, the pilot app answers /checkout again, no IDs in logs. Closed #40.
- Drafted story 1.5 (fault injection, five faults), awaiting approval.
- Story 1.5 approved. Wrote the fault module for both services, the laptop command, the answer key and Terraform FAULT=none. Tests pass; not deployed.
- Story 1.5 deployed (repeat plan clean) and all five faults tested; each shows its symptom in the telemetry. Corrected two evidence lines in the answer key. Left: a deploy while a fault is on (AC 6).
- Story 1.5 done: deploy while a fault was on reset it to none and the repeat plan was clean. Closed #41.
- Drafted story 3.1 (Sanjaya queries telemetry), awaiting approval. Model gpt-5.4-mini is available in South India with quota; price not found.
- Added a small scored eval (8 cases, code graders, answer key used only for grading) to story 3.1 at Shailesh's request; now four decisions to confirm.
- Story 3.1: Sanjaya code merged (PR #59) and deployed (5 resources, repeat plan clean). Eval ran four times: 5, 7, 6, 6 of 8. Target not reliably met; story stays In progress.
- Story 3.1 PR #60 merged; Shailesh chose to move on to Arjun at the eval's 79%. Drafted story 2.1 (Arjun).
- Story 2.1 approved. Found ADR 0003 and 0004 had been signed off on 2026-12-09 (#7, #8 closed); corrected ADRs and status files. Board Status set for all items; follow-up issues #62-#65 created.
- Story 2.1 done: three real Arjun runs (24-32 s), one trace ID across both agents in log-sre-dev, eval through Arjun 5 and 6 of 8. About 180,000 tokens used. Service name fixed.
- PR #68 merged; closed #43. Drafted story 5.1 (API and CLI with sign-in, first hosting in Azure). Opened #69 for the deferred Foundry Agent Service project.
- Story 5.1 done: API and CLI live in Azure (warm 13 s, cold 40 s), audit read from Cosmos; two audit flaws found and fixed (PRs 72, 73). Read-only audit role created for Shailesh.
- PR #74 merged; closed #44. Drafted story 12.1 (26 eval questions, CI gate, ratchet threshold, 365-day log retention). Opened #75 (Prompt Shields, P2) and #76 (improvement round, P1).
- Added `AGENTS.md` and `CLAUDE.md` (chore #81, PR #82). Drafted story 13.1, harness engineering v1 (rules as checks), issue #84, awaiting approval. No change to the PRD or architecture: it is a process story, and signed-off specs change only through a new revision.
- Found from the Azure bill that the Container Apps environment costs about INR 33 a day even when idle (load balancer and public IP). Shailesh approved a way to park it: the environment exists only while an image tag is set (ADR 0009 update, risk R9).
- 19 December 2026: parked the dev Container Apps environment. Plan run 8 (tags set) showed the environment moved with 0 destroy. Plan run 9 (empty tags) listed exactly 4 removals. Deploy run 13 removed them; data checked intact. Evidence in story 1.6. Unpark test and cost check open.
- 19 December 2026: story 12.1 done. Bootstrap applied (github-eval credential), eval environment set up with Shailesh as reviewer, 13 held-out windows verified, two baseline gate runs (13 and 17 of 26), three throwaway attempts: two prompt edits passed the gate because the model ignored them, removing Arjun's tool failed it (9 of 26). 888,898 tokens in total. P1 80 percent target not met; gate noise is about 15 points.
- 20 December 2026: story 13.1 approved (three recommended decisions) and built in PR #90: Claude Code asks before terraform apply and destroy, az delete, gh pr merge and gh run delete (proven in a fresh headless session), a Harness checks workflow (tracked state files, AGENTS.md paths, settings JSON), a redaction test, a PR template and a README section. CI proofs on two throwaway PRs (#91, #92); AI review found six nits, five fixed. Template check waits for the merge.
- 20 December 2026: PR #90 (story 13.1) merged. Four untracked docs/blog files were pushed to its branch by mistake and removed again; they never reached main. Story 13.1 evidence added in a follow-up pull request; GitHub lists the PR template. Story 13.1 done with the exceptions in its story file.
