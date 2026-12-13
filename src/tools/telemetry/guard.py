"""Rules for the telemetry query tool (story 3.1, AC 1 and 2).

The tool only reads, and Log Analytics cannot change data. These rules keep a query small and
inside this workspace: one statement, one allowed table to start from, and nothing that reaches
other workspaces, other tables or outside data.
"""

import re
from datetime import datetime, timedelta

ALLOWED_TABLES = (
    "AppRequests",
    "AppDependencies",
    "AppTraces",
    "AppExceptions",
    "AppMetrics",
    "ContainerAppConsoleLogs_CL",
    "ContainerAppSystemLogs_CL",
)
MAX_WINDOW = timedelta(hours=24)
MAX_ROWS = 200
TIME_LIMIT_SECONDS = 30
MAX_QUERY_CHARS = 2000

_FORBIDDEN = (
    "externaldata",
    "evaluate",
    "invoke",
    "http_request",
    "http_request_post",
    "workspace",
    "app",
    "resource",
    "cluster",
    "database",
    "union",
    "search",
    "find",
    "let",
    "render",
    "materialize",
    "toscalar",
    "set",
    "declare",
    "restrict",
    "alias",
)


class QueryRefused(Exception):
    """The query or its window is not allowed. The message says why."""


def _strip_comments(query: str) -> str:
    return re.sub(r"//[^\n]*", "", query)


def _first_word(text: str) -> str:
    match = re.match(r"\s*([A-Za-z_][A-Za-z0-9_]*)", text)
    return match.group(1) if match else ""


def check_query(query: str) -> str:
    """Return the cleaned query, or raise QueryRefused."""
    cleaned = _strip_comments(query).strip()
    if not cleaned:
        raise QueryRefused("The query is empty.")
    if len(cleaned) > MAX_QUERY_CHARS:
        raise QueryRefused(f"The query is longer than {MAX_QUERY_CHARS} characters.")
    if cleaned.startswith("."):
        raise QueryRefused("Management commands are not allowed.")
    if ";" in cleaned:
        raise QueryRefused("Only one statement is allowed, so ';' is not allowed.")
    if _first_word(cleaned) not in ALLOWED_TABLES:
        raise QueryRefused("A query must start with one of: " + ", ".join(ALLOWED_TABLES) + ".")
    # Look at words and function calls outside of quoted text.
    unquoted = re.sub(r"'[^']*'|\"[^\"]*\"", "''", cleaned)
    for word in _FORBIDDEN:
        if re.search(rf"(?<![A-Za-z0-9_.]){word}(?![A-Za-z0-9_])", unquoted, re.IGNORECASE):
            is_call_word = word in ("app", "resource", "workspace", "cluster", "database")
            if is_call_word and not re.search(rf"\b{word}\s*\(", unquoted, re.IGNORECASE):
                continue
            raise QueryRefused(f"'{word}' is not allowed in a query.")
    for match in re.finditer(
        r"\bjoin\b\s*(?:kind\s*=\s*\w+\s*)?\(?\s*([A-Za-z_]\w*)", unquoted, re.IGNORECASE
    ):
        if match.group(1) not in ALLOWED_TABLES:
            raise QueryRefused(f"A join may only use these tables: {', '.join(ALLOWED_TABLES)}.")
    for match in re.finditer(r"\(\s*([A-Za-z_]\w*)\s*\|", unquoted):
        if match.group(1) not in ALLOWED_TABLES:
            raise QueryRefused(f"A subquery may only start from: {', '.join(ALLOWED_TABLES)}.")
    return cleaned


def parse_time(text: str) -> datetime:
    """Read an ISO time such as 2026-12-13T01:28:36Z."""
    try:
        value = datetime.fromisoformat(text.strip())
    except ValueError as error:
        raise QueryRefused(f"'{text}' is not a time like 2026-12-13T01:28:36Z.") from error
    if value.tzinfo is None:
        raise QueryRefused("Times must end with Z or an offset, for example 2026-12-13T01:28:36Z.")
    return value


def check_window(start: datetime, end: datetime) -> None:
    if end <= start:
        raise QueryRefused("The end of the window must be after its start.")
    if end - start > MAX_WINDOW:
        raise QueryRefused("The window may be 24 hours long at most.")
