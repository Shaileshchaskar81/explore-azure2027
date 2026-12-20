# AGENTS.md

Rules for any AI agent working in this repo. Read this first, then `docs/status/STATUS.md`.

## What this project is

An Azure multi-agent platform that helps on-call engineers investigate incidents. It is built spec first with the BMAD method: brief, PRD, architecture, stories, then code. The only human is Shailesh Chaskar, the product owner and sole approver.

## Where things are

| Path | What it holds |
|---|---|
| `docs/brief.md`, `docs/prd.md`, `docs/architecture.md` | The approved specs |
| `docs/adr/` | Decision records. An ADR is binding once it is Accepted |
| `docs/stories/` | One file per story, with acceptance criteria and evidence |
| `docs/status/` | `STATUS.md`, `project-status.yaml`, `session-log.md`, `decisions-log.md`, `risks.md` |
| `infra/` | Terraform for the platform (`bootstrap/` and `envs/dev/`) |
| `cost-governance/` | Kuber's budget Terraform |
| `pilot/` | The sample two-service app the platform investigates |
| `src/`, `evals/` | The platform code and its eval set |

## Hard rules

1. **Never run `terraform apply`, `destroy` or any change to Azure without the word "apply" from Shailesh in this session.** Show the plan first. Reading Azure is fine.
2. **Never print or commit IDs, emails or secrets.** Pipeline logs are public. Pass the alert email as `TF_VAR_alert_email`. Do not commit `*.tfstate`, `*.tfplan` or `*.tfvars`. Pipe Terraform output through `infra/redact.sh` when it will be shared.
3. **Never mark a story or criterion done without evidence** written in the story file: commands, counts, results. If a check later turns out wrong, write the correction in the same story. Do not quietly fix it.
4. **Do not change a signed-off spec silently.** Specs and ADRs change only through a new revision and a new sign-off issue. A fact that contradicts a spec goes to Shailesh as a question.
5. **Stay in your lane.** Kuber writes only in `cost-governance/` and `.github/workflows/cost-*.yml`. Do not touch another agent's folders without being asked.
6. **No fix runs without human approval.** ADR 0012 applies to the platform and to us.
7. **Ask before anything outward-facing or hard to undo:** deleting runs or resources, changing GitHub environments or secrets, merging, publishing.

## How to work

- **Start** with `docs/status/STATUS.md` and the story file. Do only what the approved story asks, and list out-of-scope items rather than doing them.
- **Prefer small branches and pull requests.** One story or one document per branch. Never push to `main`.
- **Test before you claim.** Run the same checks CI runs (below).
- **Record the session** in `docs/status/session-log.md` and any decision in `decisions-log.md`. If it is not in the state files, it did not happen.
- **Keep GitHub in step with the repo:** an issue for each new piece of work, and the milestone, issue and board status updated as work moves.
- **Use plain English** in docs, with full forms for acronyms the first time. Keep status pages on a dark theme with a left table of contents.

## Checks to run before a PR

| Area | Command |
|---|---|
| Pilot services | `cd pilot/shop-web` (or `shop-orders`): `uv sync --frozen --python 3.12`, `uv run ruff check .`, `uv run ruff format --check .`, `uv run pytest -q` |
| Platform and evals | `cd src`: same commands, with `uv run ruff check . ../evals` |
| Terraform | `terraform fmt -check -recursive infra`, then `init -backend=false` and `validate` in each folder |
| Docs | markdownlint and link check run in `docs-ci`. Sign-off fields are checked by `signoff-check` |

## Environment notes

- Python 3.12, managed with `uv`. Terraform 1.17 or later, `azurerm` provider.
- Region is South India. Models run as Global Standard, so **synthetic data only**. Real data needs a new ADR.
- Budget is about US$25 a month. Prefer consumption pricing and remove what you are not using.
- The shell may be Git Bash or PowerShell on Windows. Use forward slashes and Unix syntax in Bash.

## When you are unsure

Stop and ask. A short question costs less than a wrong apply, a leaked ID or a rewritten spec.

TEST ONLY: see `docs/does-not-exist.md` for details.
