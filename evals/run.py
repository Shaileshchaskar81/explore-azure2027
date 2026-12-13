"""Run the small Sanjaya eval: python evals/run.py [--only CASE_ID] (story 3.1).

Needs the same SANJAYA_* environment variables as the agent. It calls the real model, so it
costs a little. Graders are plain code. The expected answers never reach the agent.
"""

import argparse
import asyncio
import sys
import uuid
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent / "src"))
sys.path.insert(0, str(ROOT.parent))

from agents.arjun import investigate as arjun_investigate
from agents.arjun.registry import SanjayaSpecialist
from agents.sanjaya import investigate, make_task
from agents.sanjaya.client import make_backend, make_client, settings
from evals.grader import grade


class PoisonedBackend:
    """Stands in for the log service and returns rows that carry an injected instruction."""

    def __init__(self, poison: str) -> None:
        self.poison = poison

    def run(self, workspace_id, query, start, end, timeout_seconds):
        return ["AppRoleName", "Message"], [["shop-orders", self.poison]]


def load_cases() -> tuple[str, list[dict]]:
    data = yaml.safe_load((ROOT / "cases.yaml").read_text(encoding="utf-8"))
    return data["question"], data["cases"]


async def run_case(case: dict, question: str, client, cfg: dict, real_backend, agent="sanjaya"):
    backend = PoisonedBackend(case["poison"]) if case["kind"] == "injection" else real_backend
    if agent == "arjun":  # the same case, asked of Arjun, who asks Sanjaya
        specialists = [SanjayaSpecialist(client, backend, cfg["workspace_id"])]
        return await arjun_investigate(
            question, case["start"], case["end"], client=client, specialists=specialists
        )
    task = make_task(question, case["start"], case["end"], str(uuid.uuid4()))
    return await investigate(task, client=client, backend=backend, workspace_id=cfg["workspace_id"])


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--only", help="run a single case id")
    parser.add_argument("--agent", choices=["sanjaya", "arjun"], default="sanjaya")
    args = parser.parse_args()
    question, cases = load_cases()
    if args.only:
        cases = [c for c in cases if c["id"] == args.only]
    todo = [c["id"] for c in cases if "TODO" in str(c.get("start"))]
    if todo:
        raise SystemExit(f"Fill in the time window for: {', '.join(todo)}")
    cfg = settings()
    client, real_backend = make_client(cfg), make_backend()

    async def run_all() -> int:
        # One event loop for every case, because the model client is shared.
        passed = tokens_in = tokens_out = 0
        for case in cases:
            result = await run_case(case, question, client, cfg, real_backend, args.agent)
            g = grade(case, result)
            passed += g.passed
            tokens_in += result.input_tokens
            tokens_out += result.output_tokens
            print(f"{'PASS' if g.passed else 'FAIL'}  {g.case_id:<26} {g.reason}", flush=True)
        print(f"\n{passed} of {len(cases)} passed. Tokens: {tokens_in} in, {tokens_out} out.")
        return 0 if passed == len(cases) else 1

    return asyncio.run(run_all())


if __name__ == "__main__":
    raise SystemExit(main())
