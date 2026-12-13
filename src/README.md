# Platform code

Agents and the tools they use. Story 3.1 adds Sanjaya, the first agent, with one read-only tool.

- `tools/telemetry/` : the query tool and its guard. Only listed tables, one statement, at most
  24 hours, 200 rows and 30 seconds.
- `agents/sanjaya/` : the agent, its instructions and the citation check.
- `tests/` : unit tests with a fake model. They need no Azure and no money.
- `../evals/` : the small scored eval. It calls the real model.

## Run it from your laptop

Set these three variables (the first two come from `terraform output` and `az`; none is a secret):

```text
SANJAYA_AI_ENDPOINT, SANJAYA_MODEL, SANJAYA_WORKSPACE_ID
```

Then, from this folder, with `UV_CACHE_DIR` pointing at a drive with space if C: is full:

```text
uv run python -m agents.sanjaya "Why is checkout slow?" --minutes 30
uv run python ../evals/run.py
```

Sign in first with `az login`. No keys are used.
