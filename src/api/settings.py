"""API settings, read from the environment. No IDs or secrets live in the repo."""

import os
from dataclasses import dataclass, field


@dataclass(frozen=True)
class Settings:
    tenant_id: str
    audience: str  # the app registration's ID or its api:// address
    allowed_oids: frozenset[str] = field(default_factory=frozenset)
    daily_limit: int = 30
    default_window_minutes: int = 30
    max_window_minutes: int = 1440
    max_question_chars: int = 500
    retention_seconds: int = 90 * 24 * 3600  # investigations expire after 90 days


def from_env() -> Settings:
    missing = [
        n
        for n in ("SRE_TENANT_ID", "SRE_API_AUDIENCE", "SRE_ALLOWED_OIDS")
        if not os.environ.get(n)
    ]
    if missing:
        raise SystemExit("Set these environment variables first: " + ", ".join(missing))
    allowed = frozenset(x.strip() for x in os.environ["SRE_ALLOWED_OIDS"].split(",") if x.strip())
    return Settings(
        tenant_id=os.environ["SRE_TENANT_ID"],
        audience=os.environ["SRE_API_AUDIENCE"],
        allowed_oids=allowed,
        daily_limit=int(os.environ.get("SRE_DAILY_LIMIT", "30")),
    )
