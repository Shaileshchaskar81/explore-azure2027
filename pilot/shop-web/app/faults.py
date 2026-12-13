"""Test faults for the pilot app (story 1.5).

A fault is on only when FAULT names it and FAULT_UNTIL, a Unix time in seconds, is still
in the future. A missing, unreadable or past expiry means no fault, so a forgotten fault
always ends by itself.
"""

import os
import time

NONE = "none"


def active(now: float | None = None) -> str:
    """Return the name of the fault that is on right now, or "none"."""
    name = os.environ.get("FAULT", NONE)
    if name == NONE:
        return NONE
    try:
        until = float(os.environ.get("FAULT_UNTIL", ""))
    except ValueError:
        return NONE
    current = time.time() if now is None else now
    return name if until > current else NONE
