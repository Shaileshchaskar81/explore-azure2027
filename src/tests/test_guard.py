import pytest

from tools.telemetry import guard

GOOD = [
    "AppRequests | summarize count() by AppRoleName",
    "AppDependencies | where DurationMs > 1000 | take 10",
    "AppRequests | join (AppDependencies | take 5) on OperationId",
    "ContainerAppSystemLogs_CL | where Reason_s == 'ContainerTerminated'",
    "AppTraces | where Message has 'union' | take 5",  # a word inside quotes is only text
]
BAD = [
    "Secrets | take 1",
    "union AppRequests, AppTraces",
    "AppRequests; AppTraces",
    "let x = 1; AppRequests",
    "AppRequests | join (Secrets | take 1) on OperationId",
    "AppRequests | union AppTraces",
    "AppRequests | evaluate bag_unpack(Properties)",
    "AppRequests | invoke foo()",
    "externaldata(x:string) ['https://example.com/a.csv']",
    "AppRequests | where 1 == 1 | search 'x'",
    "workspace('other').AppRequests",
    "AppRequests | join (workspace('other').AppRequests) on OperationId",
    ".show tables",
    "",
    "AppRequests | take 1 " + "x" * 3000,
]


@pytest.mark.parametrize("query", GOOD)
def test_allowed_queries_pass(query):
    guard.check_query(query)


@pytest.mark.parametrize("query", BAD)
def test_dangerous_queries_are_refused(query):
    with pytest.raises(guard.QueryRefused):
        guard.check_query(query)


def test_window_over_24_hours_is_refused():
    with pytest.raises(guard.QueryRefused):
        guard.check_window(
            guard.parse_time("2026-12-12T00:00:00Z"), guard.parse_time("2026-12-13T00:00:01Z")
        )


def test_window_must_run_forwards():
    with pytest.raises(guard.QueryRefused):
        guard.check_window(
            guard.parse_time("2026-12-13T02:00:00Z"), guard.parse_time("2026-12-13T01:00:00Z")
        )


def test_window_of_24_hours_is_allowed():
    guard.check_window(
        guard.parse_time("2026-12-12T00:00:00Z"), guard.parse_time("2026-12-13T00:00:00Z")
    )
