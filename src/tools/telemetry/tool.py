"""The read-only telemetry query tool (story 3.1)."""

import json
from dataclasses import asdict, dataclass, field
from datetime import UTC, datetime, timedelta
from typing import Any, Protocol

from tools.telemetry import guard

MAX_RESULT_CHARS = 20000


class LogsBackend(Protocol):
    """Anything that can run one query. The real one is AzureLogsBackend."""

    def run(
        self, workspace_id: str, query: str, start: datetime, end: datetime, timeout_seconds: int
    ) -> tuple[list[str], list[list[Any]]]: ...


@dataclass
class QueryResult:
    query: str
    start: str
    end: str
    columns: list[str] = field(default_factory=list)
    rows: list[list[Any]] = field(default_factory=list)
    row_count: int = 0
    truncated: bool = False
    error: str = ""

    def as_json(self) -> str:
        return json.dumps(asdict(self), default=str)


def _plain(value: Any) -> Any:
    if isinstance(value, datetime):
        return value.astimezone(UTC).strftime("%Y-%m-%dT%H:%M:%S.%fZ")
    if isinstance(value, timedelta):
        return value.total_seconds()
    if isinstance(value, (int, float, str, bool)) or value is None:
        return value
    return str(value)


def run_query(
    backend: LogsBackend,
    workspace_id: str,
    query: str,
    start_utc: str,
    end_utc: str,
    max_rows: int = guard.MAX_ROWS,
) -> QueryResult:
    """Check the query and the window, run it, and return rows with the query that was run.

    Raises QueryRefused when the query or window breaks a rule.
    """
    cleaned = guard.check_query(query)
    start, end = guard.parse_time(start_utc), guard.parse_time(end_utc)
    guard.check_window(start, end)
    limit = max(1, min(int(max_rows), guard.MAX_ROWS))
    bounded = f"{cleaned}\n| take {limit + 1}"
    columns, rows = backend.run(workspace_id, bounded, start, end, guard.TIME_LIMIT_SECONDS)
    plain_rows = [[_plain(cell) for cell in row] for row in rows]
    truncated = len(plain_rows) > limit
    plain_rows = plain_rows[:limit]
    result = QueryResult(
        query=cleaned,
        start=start.strftime("%Y-%m-%dT%H:%M:%SZ"),
        end=end.strftime("%Y-%m-%dT%H:%M:%SZ"),
        columns=columns,
        rows=plain_rows,
        row_count=len(plain_rows),
        truncated=truncated,
    )
    # Keep what goes to the model small. Cut rows until the text fits.
    while len(result.as_json()) > MAX_RESULT_CHARS and result.rows:
        result.rows = result.rows[: max(1, len(result.rows) // 2)] if len(result.rows) > 1 else []
        result.row_count = len(result.rows)
        result.truncated = True
    return result


class AzureLogsBackend:
    """Runs a query on a Log Analytics workspace with the signed-in identity."""

    def __init__(self, credential: Any | None = None) -> None:
        from azure.identity import DefaultAzureCredential
        from azure.monitor.query import LogsQueryClient

        self._client = LogsQueryClient(credential or DefaultAzureCredential())

    def run(self, workspace_id, query, start, end, timeout_seconds):
        from azure.monitor.query import LogsQueryStatus

        response = self._client.query_workspace(
            workspace_id,
            query,
            timespan=(start, end),
            server_timeout=timeout_seconds,
        )
        if response.status == LogsQueryStatus.SUCCESS:
            table = response.tables[0] if response.tables else None
        else:
            table = response.partial_data[0] if response.partial_data else None
        if table is None:
            return [], []
        return list(table.columns), [list(row) for row in table.rows]
