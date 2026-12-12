"""Switch a pilot fault on or off (story 1.5).

Run it on your laptop after `az login`:

    python pilot/faults.py status
    python pilot/faults.py on slow-dependency --minutes 20
    python pilot/faults.py off

It changes two settings (FAULT and FAULT_UNTIL) on one pilot container app in rg-sre-dev, and
nothing else. Each change starts a new revision, so a switch takes about a minute. Only one
fault can be on at a time, and every fault ends by itself when its time is up.
"""

import argparse
import json
import shutil
import subprocess
import sys
import time

RESOURCE_GROUP = "rg-sre-dev"
APPS = {"shop-web": "ca-shop-web-dev", "shop-orders": "ca-shop-orders-dev"}
FAULTS = {
    "slow-dependency": "shop-orders",
    "error-spike": "shop-orders",
    "crash-loop": "shop-orders",
    "memory-pressure": "shop-orders",
    "bad-deployment": "shop-web",
}
DEFAULT_MINUTES = 30
MAX_MINUTES = 120


class FaultError(Exception):
    """A problem to show the user, without a stack trace."""


def az(args: list[str], run=subprocess.run) -> str:
    """Run one Azure CLI command and return its output."""
    exe = shutil.which("az")
    if exe is None:
        raise FaultError("The Azure CLI (az) was not found. Install it and run `az login`.")
    done = run([exe, *args], capture_output=True, text=True, encoding="utf-8")
    if done.returncode != 0:
        raise FaultError(f"az failed: {done.stderr.strip()[:400]}")
    return done.stdout


def read_env(app: str, resource_group: str, run=subprocess.run) -> dict[str, str]:
    out = az(
        [
            "containerapp",
            "show",
            "-g",
            resource_group,
            "-n",
            APPS[app],
            "--query",
            "properties.template.containers[0].env",
            "-o",
            "json",
        ],
        run,
    )
    return {item["name"]: item.get("value", "") for item in json.loads(out or "[]")}


def active(env: dict[str, str], now: float) -> str:
    """The fault that is on in these settings. Same rule as the services use."""
    name = env.get("FAULT", "none")
    if name == "none":
        return "none"
    try:
        until = float(env.get("FAULT_UNTIL", ""))
    except ValueError:
        return "none"
    return name if until > now else "none"


def check_group(resource_group: str) -> None:
    if resource_group != RESOURCE_GROUP:
        raise FaultError(f"Only {RESOURCE_GROUP} is allowed, not {resource_group}.")


def status(resource_group: str, run=subprocess.run, now: float | None = None) -> dict[str, str]:
    """Return {app: fault name} for both pilot apps."""
    check_group(resource_group)
    current = time.time() if now is None else now
    return {app: active(read_env(app, resource_group, run), current) for app in APPS}


def switch_on(fault, minutes, resource_group, run=subprocess.run, now: float | None = None):
    check_group(resource_group)
    if fault not in FAULTS:
        raise FaultError(f"Unknown fault {fault!r}. Choose one of: {', '.join(FAULTS)}.")
    if not 1 <= minutes <= MAX_MINUTES:
        raise FaultError(f"Minutes must be from 1 to {MAX_MINUTES}.")
    current = time.time() if now is None else now
    for app, name in status(resource_group, run, current).items():
        if name != "none":
            raise FaultError(f"{name} is already on in {app}. Run `off` first.")
    until = int(current + minutes * 60)
    az(
        [
            "containerapp",
            "update",
            "-g",
            resource_group,
            "-n",
            APPS[FAULTS[fault]],
            "--set-env-vars",
            f"FAULT={fault}",
            f"FAULT_UNTIL={until}",
        ],
        run,
    )
    return until


def switch_off(resource_group, run=subprocess.run) -> list[str]:
    """Clear the fault settings on any app that has them. Returns the apps changed."""
    check_group(resource_group)
    changed = []
    for app, resource in APPS.items():
        env = read_env(app, resource_group, run)
        if env.get("FAULT", "none") != "none" or "FAULT_UNTIL" in env:
            az(
                [
                    "containerapp",
                    "update",
                    "-g",
                    resource_group,
                    "-n",
                    resource,
                    "--set-env-vars",
                    "FAULT=none",
                    "--remove-env-vars",
                    "FAULT_UNTIL",
                ],
                run,
            )
            changed.append(app)
    return changed


def main(argv=None, run=subprocess.run, now: float | None = None) -> int:
    parser = argparse.ArgumentParser(description="Switch a pilot fault on or off.")
    parser.add_argument("--resource-group", default=RESOURCE_GROUP, help=argparse.SUPPRESS)
    sub = parser.add_subparsers(dest="command", required=True)
    on = sub.add_parser("on", help="switch a fault on")
    on.add_argument("fault", help=" | ".join(FAULTS))
    on.add_argument("--minutes", type=int, default=DEFAULT_MINUTES)
    sub.add_parser("off", help="switch any fault off")
    sub.add_parser("status", help="show which fault is on")
    args = parser.parse_args(argv)
    try:
        if args.command == "on":
            until = switch_on(args.fault, args.minutes, args.resource_group, run, now)
            print(f"{args.fault} is on until {time.strftime('%H:%M:%S', time.localtime(until))}.")
            print("The new revision takes about a minute to start.")
        elif args.command == "off":
            changed = switch_off(args.resource_group, run)
            print("Switched off in: " + ", ".join(changed) if changed else "No fault was on.")
        else:
            for app, name in status(args.resource_group, run, now).items():
                print(f"{app}: {name}")
    except FaultError as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
