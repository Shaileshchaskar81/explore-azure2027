"""Run Sanjaya from the command line: python -m agents.sanjaya "question" --minutes 30"""

import argparse
import asyncio
import json
import logging
import uuid
from datetime import UTC, datetime

from agents.sanjaya import investigate, make_task
from agents.sanjaya.agent import default_window
from agents.sanjaya.client import make_backend, make_client, settings


def main() -> None:
    parser = argparse.ArgumentParser(description="Ask Sanjaya about the pilot app's telemetry.")
    parser.add_argument("question")
    parser.add_argument("--minutes", type=int, default=30, help="window length, at most 1440")
    parser.add_argument("--end", help="window end, like 2026-12-13T01:30:02Z (default: now)")
    parser.add_argument("--json", action="store_true", help="print the full result as JSON")
    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    for noisy in ("azure", "httpx", "openai", "agent_framework"):
        logging.getLogger(noisy).setLevel(logging.WARNING)
    cfg = settings()
    end = datetime.fromisoformat(args.end) if args.end else None
    start_text, end_text = default_window(args.minutes, end or datetime.now(UTC))
    task = make_task(args.question, start_text, end_text, str(uuid.uuid4()))
    result = asyncio.run(
        investigate(
            task, client=make_client(cfg), backend=make_backend(), workspace_id=cfg["workspace_id"]
        )
    )
    if args.json:
        print(json.dumps(result.model_dump(), indent=2, default=str))
        return
    print(f"Trace {result.trace_id}  window {start_text} to {end_text}")
    print(f"Problem found: {result.problem_found}\n{result.summary}\n")
    for finding in result.findings:
        print(f"- [{finding.confidence}] {finding.statement}")
        for cite in finding.citations:
            print(f"    {cite.id}: {cite.query}  ({cite.row_count} rows)")
    print(f"\nTokens: {result.input_tokens} in, {result.output_tokens} out")


if __name__ == "__main__":
    main()
