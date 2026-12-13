import httpx
import pytest

from cli import __main__ as cli


class Token:
    token = "fake-token-value"


@pytest.fixture(autouse=True)
def env(monkeypatch):
    monkeypatch.setenv("SRE_API_URL", "https://api.example.test")
    monkeypatch.setenv("SRE_API_AUDIENCE", "api://aud-1")
    monkeypatch.setattr(cli.AzureCliCredential, "get_token", lambda self, scope: Token)


def reply(monkeypatch, status, payload):
    seen = {}

    def fake(method, url, **kwargs):
        seen.update(method=method, url=url, **kwargs)
        return httpx.Response(status, json=payload)

    monkeypatch.setattr(cli.httpx, "request", fake)
    return seen


def test_ask_sends_the_question_with_token_and_trace_header(monkeypatch, capsys):
    doc = {
        "id": "i1",
        "status": "done",
        "question": "q",
        "trace_id": "t",
        "result": {
            "problem_found": False,
            "summary": "all fine",
            "findings": [],
            "gaps": [],
            "seconds": 3.0,
            "input_tokens": 10,
            "output_tokens": 5,
        },
    }
    seen = reply(monkeypatch, 201, doc)
    monkeypatch.setattr("sys.argv", ["sre", "ask", "Why slow?", "--minutes", "15"])
    cli.main()
    assert seen["method"] == "POST" and seen["url"].endswith("/investigations")
    assert seen["json"] == {"question": "Why slow?", "minutes": 15}
    assert seen["headers"]["authorization"] == "Bearer fake-token-value"
    assert seen["headers"]["traceparent"].startswith("00-")
    out = capsys.readouterr().out
    assert "all fine" in out and "fake-token-value" not in out


def test_api_errors_are_one_short_line_and_exit_1(monkeypatch, capsys):
    reply(monkeypatch, 429, {"detail": "Daily limit of 30 questions reached."})
    monkeypatch.setattr("sys.argv", ["sre", "list"])
    with pytest.raises(SystemExit) as stop:
        cli.main()
    assert stop.value.code == 1
    err = capsys.readouterr().err
    assert err.strip() == "The API said 429: Daily limit of 30 questions reached."


def test_not_signed_in_says_how_to_fix_it(monkeypatch, capsys):
    def boom(self, scope):
        raise RuntimeError("no az")

    monkeypatch.setattr(cli.AzureCliCredential, "get_token", boom)
    monkeypatch.setattr("sys.argv", ["sre", "list"])
    with pytest.raises(SystemExit):
        cli.main()
    assert "az login" in capsys.readouterr().err


def test_missing_settings_are_named(monkeypatch, capsys):
    monkeypatch.delenv("SRE_API_URL")
    monkeypatch.setattr("sys.argv", ["sre", "list"])
    with pytest.raises(SystemExit):
        cli.main()
    assert "SRE_API_URL" in capsys.readouterr().err


def test_list_prints_one_row_per_investigation(monkeypatch, capsys):
    reply(
        monkeypatch,
        200,
        [
            {
                "id": "i1",
                "created": "2026-12-13T01:00:00Z",
                "status": "done",
                "question": "Why slow?",
            }
        ],
    )
    monkeypatch.setattr("sys.argv", ["sre", "list"])
    cli.main()
    assert "i1" in capsys.readouterr().out
