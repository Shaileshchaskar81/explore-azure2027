from tests.fakes import FakeBackend
from tools.telemetry import guard
from tools.telemetry.guard import MAX_ROWS
from tools.telemetry.tool import run_query

START, END = "2026-12-13T01:28:36Z", "2026-12-13T01:30:02Z"


def test_rows_are_capped_and_marked_truncated():
    backend = FakeBackend(lambda q: [["a", float(i)] for i in range(500)])
    result = run_query(backend, "ws", "AppRequests | take 500", START, END)
    assert result.row_count == MAX_ROWS
    assert result.truncated is True


def test_small_result_is_not_truncated():
    result = run_query(FakeBackend(), "ws", "AppRequests | take 1", START, END)
    assert result.truncated is False
    assert result.row_count == 1


def test_refused_query_never_reaches_the_service():
    backend = FakeBackend()
    try:
        run_query(backend, "ws", "union AppRequests", START, END)
    except guard.QueryRefused:
        pass
    assert backend.calls == []
