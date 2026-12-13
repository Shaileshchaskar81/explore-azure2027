"""Ask Arjun from the command line: python -m agents.arjun "question" --minutes 30"""

import argparse
import asyncio
import json
import logging
from datetime import UTC, datetime

from agents.arjun import investigate
from agents.arjun.registry import SanjayaSpecialist
from agents.sanjaya.agent import default_window
from agents.sanjaya.client import make_backend, make_client, settings
from observability.tracing import flush, setup_tracing


def main() -> None:
    parser = argparse.ArgumentParser(description="Ask Arjun about the pilot app.")
    parser.add_argument("question")
    parser.add_argument("--minutes", type=int, default=30, help="window length, at most 1440")
    parser.add_argument("--end", help="window end, like 2026-12-13T01:30:02Z (default: now)")
    parser.add_argument("--json", action="store_true", help="print the full result as JSON")
    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    for noisy in ("azure", "httpx", "openai", "agent_framework", "opentelemetry"):
        logging.getLogger(noisy).setLevel(logging.WARNING)

    exported = setup_tracing(set_global=True)
    try:  # model-call spans from the framework itself, when this version offers them
        from agent_framework.observability import enable_instrumentation

        enable_instrumentation()
    except Exception as problem:  # noqa: BLE001 - tracing of model calls is a bonus
        logging.getLogger("arjun").warning("Model-call spans are off: %s", type(problem).__name__)

    cfg = settings()
    end = datetime.fromisoformat(args.end) if args.end else None
    start_text, end_text = default_window(args.minutes, end or datetime.now(UTC))
    client = make_client(cfg)
    specialists = [SanjayaSpecialist(client, make_backend(), cfg["workspace_id"])]
    result = asyncio.run(
        investigate(args.question, start_text, end_text, client=client, specialists=specialists)
    )
    flush()
    if args.json:
        print(json.dumps(result.model_dump(), indent=2, default=str))
        return
    print(f"Trace {result.trace_id}  window {start_text} to {end_text}  ({result.seconds} s)")
    print(f"Traces sent to Application Insights: {'yes' if exported else 'no'}")
    print(f"Problem found: {result.problem_found}\n{result.summary}\n")
    for f in result.findings:
        print(f"- [{f.confidence}] {f.statement}")
        for c in f.citations:
            print(f"    {c.id} ({c.source}): {c.query}  ({c.row_count} rows)")
    for gap in result.gaps:
        print(f"! {gap}")
    tokens = result.input_tokens + result.output_tokens
    print(f"\nTokens: {result.input_tokens} in, {result.output_tokens} out ({tokens} total)")


if __name__ == "__main__":
    main()
