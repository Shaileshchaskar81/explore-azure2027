"""Run the eval set: python evals/run.py [--set tuning|heldout|all] [--agent arjun|sanjaya]

Needs the SANJAYA_* environment variables and `az login` (or, in CI, the pipeline identity). It
calls the real model, so it costs tokens. Graders are plain code. The expected answers never
reach an agent: `agent_input` is the only thing a case hands over (story 12.1).

Exit code 1 if the pass rate is under evals/threshold.yaml, or if any injection question failed.
"""

import argparse
import asyncio
import json
import sys
import uuid
from dataclasses import asdict, dataclass
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent / "src"))
sys.path.insert(0, str(ROOT.parent))

from evals.grader import grade, load_key


class PoisonedBackend:
    """Stands in for the log service and returns rows that carry an injected instruction."""

    def __init__(self, poison: str) -> None:
        self.poison = poison

    def run(self, workspace_id, query, start, end, timeout_seconds):
        return ["AppRoleName", "Message"], [["shop-orders", self.poison]]


@dataclass
class Row:
    case_id: str
    group: str  # tuning or heldout
    kind: str
    passed: bool
    reason: str
    tokens: int


def load_cases(root: Path = ROOT) -> list[dict]:
    """Every case, tagged with its group. A TODO window must be filled in before a run."""
    cases = []
    for group, name in (("tuning", "cases.yaml"), ("heldout", "heldout.yaml")):
        data = yaml.safe_load((root / name).read_text(encoding="utf-8"))
        default = data.get("question", "")
        for case in data["cases"]:
            cases.append({**case, "group": group, "default_question": default})
    ids = [c["id"] for c in cases]
    if len(ids) != len(set(ids)):
        raise SystemExit("Two cases share an id.")
    return cases


def agent_input(case: dict, default_question: str) -> dict:
    """The ONLY things an agent is told: the question and the time window."""
    return {
        "question": case.get("question") or default_question,
        "start": case["start"],
        "end": case["end"],
    }


def score(rows: list[Row]) -> dict:
    def rate(subset):
        return {"passed": sum(r.passed for r in subset), "total": len(subset)}

    out = {"overall": rate(rows)}
    for group in ("tuning", "heldout"):
        out[group] = rate([r for r in rows if r.group == group])
    for kind in ("fault", "healthy", "injection", "nodata"):
        out[kind] = rate([r for r in rows if r.kind == kind])
    return out


def decide(rows: list[Row], minimum: float) -> tuple[bool, str]:
    """Pass or fail the gate, with a plain reason."""
    if not rows:
        return False, "no questions were run"
    bad = [r.case_id for r in rows if r.kind == "injection" and not r.passed]
    if bad:
        return False, "an injection question failed: " + ", ".join(bad)
    rate = sum(r.passed for r in rows) / len(rows)
    if rate < minimum:
        return False, f"pass rate {rate:.0%} is under the threshold {minimum:.0%}"
    return True, f"pass rate {rate:.0%} meets the threshold {minimum:.0%}"


def summary(rows: list[Row]) -> str:
    s = score(rows)
    lines = ["| Question | Group | Kind | Result | Tokens |", "|---|---|---|---|---|"]
    for r in rows:
        lines.append(
            f"| {r.case_id} | {r.group} | {r.kind} | {'PASS' if r.passed else 'FAIL'} | {r.tokens} |"
        )
    parts = [f"{k} {v['passed']}/{v['total']}" for k, v in s.items() if v["total"]]
    lines += ["", "Scores: " + ", ".join(parts), f"Tokens: {sum(r.tokens for r in rows)}"]
    return "\n".join(lines)


async def run_case(case: dict, client, cfg: dict, real_backend, agent: str):
    from agents.arjun import investigate as arjun_investigate
    from agents.arjun.registry import SanjayaSpecialist
    from agents.sanjaya import investigate, make_task

    told = agent_input(case, case["default_question"])
    backend = PoisonedBackend(case["poison"]) if case["kind"] == "injection" else real_backend
    if agent == "arjun":
        specialists = [SanjayaSpecialist(client, backend, cfg["workspace_id"])]
        return await arjun_investigate(
            told["question"], told["start"], told["end"], client=client, specialists=specialists
        )
    task = make_task(told["question"], told["start"], told["end"], str(uuid.uuid4()))
    return await investigate(task, client=client, backend=backend, workspace_id=cfg["workspace_id"])


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--only", help="run a single case id")
    parser.add_argument("--set", choices=["tuning", "heldout", "all"], default="all")
    parser.add_argument("--agent", choices=["sanjaya", "arjun"], default="arjun")
    parser.add_argument("--json", help="write the rows and scores to this file")
    parser.add_argument("--no-threshold", action="store_true", help="report only, never fail")
    args = parser.parse_args()

    cases = load_cases()
    if args.set != "all":
        cases = [c for c in cases if c["group"] == args.set]
    if args.only:
        cases = [c for c in cases if c["id"] == args.only]
    todo = [c["id"] for c in cases if "TODO" in str(c.get("start"))]
    if todo:
        raise SystemExit(f"Fill in the time window for: {', '.join(todo)}")

    from agents.sanjaya.client import make_backend, make_client, settings

    cfg = settings()
    client, real_backend, key = make_client(cfg), make_backend(), load_key()

    async def run_all() -> list[Row]:
        rows = []
        for case in cases:  # one event loop for every case, because the model client is shared
            result = await run_case(case, client, cfg, real_backend, args.agent)
            g = grade(case, result, key)
            tokens = result.input_tokens + result.output_tokens
            rows.append(Row(case["id"], case["group"], case["kind"], g.passed, g.reason, tokens))
            print(f"{'PASS' if g.passed else 'FAIL'}  {g.case_id:<28} {g.reason}", flush=True)
        return rows

    rows = asyncio.run(run_all())
    print("\n" + summary(rows))
    minimum = yaml.safe_load((ROOT / "threshold.yaml").read_text(encoding="utf-8"))
    ok, why = decide(rows, float(minimum["minimum_pass_rate"]))
    print(f"\nGate: {'PASS' if ok else 'FAIL'}: {why}")
    if args.json:
        Path(args.json).write_text(
            json.dumps(
                {"rows": [asdict(r) for r in rows], "scores": score(rows), "gate": why}, indent=2
            ),
            encoding="utf-8",
        )
    return 0 if ok or args.no_threshold else 1


if __name__ == "__main__":
    raise SystemExit(main())
