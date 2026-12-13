"""The command-line tool: sign in with `az login`, then ask, show or list.

    python -m cli ask "Why is checkout slow?" --minutes 30
    python -m cli show <investigation-id>
    python -m cli list

Set SRE_API_URL (the API address) and SRE_API_AUDIENCE (the app registration's ID) first.
"""

import argparse
import json
import os
import sys
import uuid

import httpx
from azure.identity import AzureCliCredential

TIMEOUT_SECONDS = 200  # cold start (~30 s) plus an investigation (up to 120 s)


def fail(message: str) -> None:
    print(message, file=sys.stderr)
    sys.exit(1)


def call(method: str, path: str, **kwargs) -> dict | list:
    base = os.environ.get("SRE_API_URL", "").rstrip("/")
    audience = os.environ.get("SRE_API_AUDIENCE", "")
    if not base or not audience:
        fail("Set SRE_API_URL and SRE_API_AUDIENCE first.")
    try:
        token = AzureCliCredential().get_token(f"api://{audience.removeprefix('api://')}/.default")
    except Exception:  # noqa: BLE001 - one short line, no stack trace
        fail("Not signed in. Run: az login")
    headers = {
        "authorization": f"Bearer {token.token}",
        # a trace header, so the whole call can be followed end to end
        "traceparent": f"00-{uuid.uuid4().hex}-{uuid.uuid4().hex[:16]}-01",
    }
    try:
        response = httpx.request(
            method, base + path, headers=headers, timeout=TIMEOUT_SECONDS, **kwargs
        )
    except httpx.HTTPError as problem:
        fail(f"Could not reach the API: {type(problem).__name__}")
    if response.status_code >= 400:
        try:
            detail = response.json().get("detail", "")
        except ValueError:
            detail = ""
        fail(f"The API said {response.status_code}: {detail}".rstrip(": "))
    return response.json()


def show_result(doc: dict) -> None:
    result = doc.get("result") or {}
    print(f"Investigation {doc['id']}  ({doc['status']})  trace {doc.get('trace_id', '-')}")
    print(f"Question: {doc['question']}")
    print(f"Problem found: {result.get('problem_found')}\n{result.get('summary', '')}\n")
    for f in result.get("findings", []):
        print(f"- [{f['confidence']}] {f['statement']}")
        for c in f.get("citations", []):
            print(f"    {c['id']}: {c['query']}  ({c['row_count']} rows)")
    for gap in result.get("gaps", []):
        print(f"! {gap}")
    if result:
        print(f"\n{result['seconds']} s, {result['input_tokens'] + result['output_tokens']} tokens")


def main() -> None:
    parser = argparse.ArgumentParser(prog="sre", description="Ask the SRE platform.")
    sub = parser.add_subparsers(dest="command", required=True)
    ask = sub.add_parser("ask", help="start an investigation")
    ask.add_argument("question")
    ask.add_argument("--minutes", type=int, default=30)
    ask.add_argument("--end", help="window end, like 2026-12-13T01:30:02Z (default: now)")
    ask.add_argument("--json", action="store_true")
    one = sub.add_parser("show", help="read an investigation back")
    one.add_argument("id")
    one.add_argument("--json", action="store_true")
    sub.add_parser("list", help="your recent investigations")
    args = parser.parse_args()

    if args.command == "ask":
        body = {"question": args.question, "minutes": args.minutes}
        if args.end:
            body["end"] = args.end
        doc = call("POST", "/investigations", json=body)
    elif args.command == "show":
        doc = call("GET", f"/investigations/{args.id}")
    else:
        for row in call("GET", "/investigations"):
            print(f"{row['id']}  {row['created']}  {row['status']:8}  {row['question'][:60]}")
        return
    if getattr(args, "json", False):
        print(json.dumps(doc, indent=2))
    else:
        show_result(doc)


if __name__ == "__main__":
    main()
