"""Record a real time window for the eval set (story 12.1).

    python evals/collect.py fault error-spike          # switch the fault on, send load, record
    python evals/collect.py healthy --minutes 4        # send load with no fault, record
    python evals/collect.py verify <case-id>           # check the window really holds telemetry

It uses pilot/faults.py, so the same rules apply: one fault at a time, it ends by itself, and
only rg-sre-dev is touched. Whatever happens, the fault is switched off at the end. A recorded
case is appended to evals/heldout.yaml. Needs `az login`.
"""

import argparse
import json
import sys
import time
import urllib.request
from datetime import UTC, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent / "pilot"))
sys.path.insert(0, str(ROOT.parent / "src"))

import faults

HELDOUT = ROOT / "heldout.yaml"
SETTLE_SECONDS = 75  # a switch starts a new revision, which takes about a minute
GAP_SECONDS = 5
# How long each fault needs to show itself in the telemetry.
LOAD_MINUTES = {
    "slow-dependency": 2,
    "error-spike": 2,
    "crash-loop": 6,
    "memory-pressure": 8,
    "bad-deployment": 2,
}


def stamp(moment: float) -> str:
    return datetime.fromtimestamp(moment, UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


def next_id(base: str, existing: str) -> str:
    """slow-dependency-b, then -c, and so on, so recorded cases never reuse an id."""
    letters = "bcdefghijklmnopqrstuvwxyz"
    for letter in letters:
        candidate = f"{base}-{letter}"
        if f"id: {candidate}\n" not in existing:
            return candidate
    raise SystemExit(f"Too many recordings of {base}.")


def case_text(case_id: str, kind: str, fault: str | None, start: str, end: str) -> str:
    lines = [f"  - id: {case_id}", f"    kind: {kind}"]
    if fault:
        lines.append(f"    fault: {fault}")
    lines += [f'    start: "{start}"', f'    end: "{end}"', ""]
    return "\n".join(lines)


def append_case(text: str, path: Path = HELDOUT) -> None:
    body = path.read_text(encoding="utf-8")
    if not body.endswith("\n"):
        body += "\n"
    path.write_text(body + text, encoding="utf-8")


def web_url(resource_group: str, run=None) -> str:
    out = faults.az(
        [
            "containerapp",
            "show",
            "-g",
            resource_group,
            "-n",
            faults.APPS["shop-web"],
            "--query",
            "properties.configuration.ingress.fqdn",
            "-o",
            "tsv",
        ],
        *([run] if run else []),
    )
    return "https://" + out.strip()


def send_load(
    url: str, minutes: float, sleep=time.sleep, clock=time.time, get=None
) -> tuple[int, int]:
    """Send checkouts for a while. Returns (requests, failures). Failures are expected in faults."""
    get = get or _get
    deadline = clock() + minutes * 60
    total = failed = 0
    while clock() < deadline:
        total += 1
        failed += 0 if get(url + "/checkout") else 1
        sleep(GAP_SECONDS)
    return total, failed


def _get(url: str) -> bool:
    try:
        with urllib.request.urlopen(url, timeout=60) as response:
            return 200 <= response.status < 300
    except Exception:  # noqa: BLE001 - a failed checkout is data, not an error
        return False


def record_fault(
    fault: str,
    resource_group: str = faults.RESOURCE_GROUP,
    minutes: float | None = None,
    *,
    run=None,
    sleep=time.sleep,
    clock=time.time,
    get=None,
    heldout: Path = HELDOUT,
) -> str:
    """Switch the fault on, send load, switch it off, and write the window. Returns the case id."""
    kwargs = {"run": run} if run else {}
    load = LOAD_MINUTES[fault] if minutes is None else minutes
    url = web_url(resource_group, run)
    try:
        faults.switch_on(fault, int(load + 10), resource_group, **kwargs)
        sleep(SETTLE_SECONDS)
        start = stamp(clock())
        send_load(url, load, sleep, clock, get)
        end = stamp(clock())
    finally:
        faults.switch_off(resource_group, **kwargs)  # always, even if stopped halfway
    existing = heldout.read_text(encoding="utf-8")
    case_id = next_id(fault, existing)
    append_case(case_text(case_id, "fault", fault, start, end), heldout)
    sleep(SETTLE_SECONDS)  # let the app recover before the next recording
    return case_id


def record_healthy(
    resource_group: str = faults.RESOURCE_GROUP,
    minutes: float = 4,
    *,
    run=None,
    sleep=time.sleep,
    clock=time.time,
    get=None,
    heldout: Path = HELDOUT,
) -> str:
    kwargs = {"run": run} if run else {}
    on = {
        app: name for app, name in faults.status(resource_group, **kwargs).items() if name != "none"
    }
    if on:
        raise faults.FaultError(f"A fault is on ({on}). Run `python pilot/faults.py off` first.")
    url = web_url(resource_group, run)
    start = stamp(clock())
    send_load(url, minutes, sleep, clock, get)
    end = stamp(clock())
    existing = heldout.read_text(encoding="utf-8")
    case_id = next_id("healthy", existing)
    append_case(case_text(case_id, "healthy", None, start, end), heldout)
    return case_id


def verify(case_id: str) -> int:
    """Count the telemetry rows in a recorded window. Wait a few minutes after recording."""
    import yaml

    from agents.sanjaya.client import make_backend, settings

    cases = {}
    for name in ("cases.yaml", "heldout.yaml"):
        for c in yaml.safe_load((ROOT / name).read_text(encoding="utf-8"))["cases"]:
            cases[c["id"]] = c
    case = cases[case_id]
    cfg = settings()
    _, rows = make_backend().run(
        cfg["workspace_id"],
        "AppRequests | summarize requests=count(), failed=countif(Success == false) by AppRoleName",
        case["start"],
        case["end"],
        30,
    )
    print(json.dumps({"case": case_id, "window": [case["start"], case["end"]], "rows": rows}))
    return 0 if rows else 1


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Record a real window for the eval set.")
    sub = parser.add_subparsers(dest="command", required=True)
    one = sub.add_parser("fault", help="switch a fault on, send load, record the window")
    one.add_argument("fault", choices=list(faults.FAULTS))
    one.add_argument("--minutes", type=float, help="minutes of load (default depends on the fault)")
    ok = sub.add_parser("healthy", help="send load with no fault and record the window")
    ok.add_argument("--minutes", type=float, default=4)
    chk = sub.add_parser("verify", help="check a recorded window holds telemetry")
    chk.add_argument("case_id")
    args = parser.parse_args(argv)
    try:
        if args.command == "fault":
            print("Recorded", record_fault(args.fault, minutes=args.minutes))
        elif args.command == "healthy":
            print("Recorded", record_healthy(minutes=args.minutes))
        else:
            return verify(args.case_id)
    except faults.FaultError as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
