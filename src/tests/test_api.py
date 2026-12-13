import asyncio
import time

import httpx
import jwt
import pytest
from cryptography.hazmat.primitives.asymmetric import rsa
from fastapi.testclient import TestClient
from opentelemetry import trace

from agents.arjun.contract import ArjunResult
from api.app import create_app
from api.auth import AuthError, EntraTokenChecker
from api.settings import Settings
from api.store import InMemoryStore

ME = "11111111-1111-1111-1111-111111111111"
OTHER = "22222222-2222-2222-2222-222222222222"
STRANGER = "33333333-3333-3333-3333-333333333333"
TENANT = "aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaaa"
AUDIENCE = "bbbbbbbb-bbbb-bbbb-bbbb-bbbbbbbbbbbb"
BAD = "forged-token-abc"
SECRET_QUESTION = "why is checkout slow? secret-marker-xyz"


class FakeChecker:
    """Token text is the caller's object ID, or the BAD marker."""

    def check(self, token: str) -> str:
        if token == BAD:
            raise AuthError("bad")
        return token


def result(trace_id="0" * 31 + "1") -> ArjunResult:
    return ArjunResult(trace_id=trace_id, problem_found=True, summary="orders is slow")


def make(runner=None, **overrides):
    settings = Settings(
        tenant_id=TENANT, audience=AUDIENCE, allowed_oids=frozenset({ME, OTHER}), **overrides
    )
    store = InMemoryStore()

    async def default_runner(question, start, end):
        return result()

    app = create_app(settings, FakeChecker(), store, runner or default_runner)
    return app, store


def post(client, token=ME, **body):
    body.setdefault("question", "Why is checkout slow?")
    headers = {"authorization": f"Bearer {token}"} if token else {}
    return client.post("/investigations", json=body, headers=headers)


def test_health_needs_no_sign_in():
    app, _ = make()
    assert TestClient(app).get("/healthz").json() == {"ok": True}


def test_no_token_and_bad_token_are_401_and_a_stranger_is_403():
    app, _ = make()
    c = TestClient(app)
    assert post(c, token=None).status_code == 401
    assert post(c, token=BAD).status_code == 401
    assert post(c, token=STRANGER).status_code == 403
    assert c.get("/investigations").status_code == 401


def test_ask_then_read_back_the_same_investigation():
    app, store = make()
    c = TestClient(app)
    made = post(c, question="Why is checkout slow?").json()
    assert made["status"] == "done" and made["result"]["summary"] == "orders is slow"
    assert "owner" not in made and "ttl" not in made
    got = c.get(f"/investigations/{made['id']}", headers={"authorization": f"Bearer {ME}"})
    assert got.status_code == 200 and got.json()["question"] == "Why is checkout slow?"
    listed = c.get("/investigations", headers={"authorization": f"Bearer {ME}"}).json()
    assert [row["id"] for row in listed] == [made["id"]]
    assert store.investigations[made["id"]]["ttl"] == 90 * 24 * 3600


def test_someone_elses_investigation_is_not_found():
    app, _ = make()
    c = TestClient(app)
    made = post(c, token=ME).json()
    other = c.get(f"/investigations/{made['id']}", headers={"authorization": f"Bearer {OTHER}"})
    assert other.status_code == 404


@pytest.mark.parametrize(
    "body",
    [
        {"question": ""},
        {"question": "x" * 501},
        {"question": "ok", "minutes": 1441},
        {"question": "ok", "minutes": 0},
        {"question": "ok", "minutes": "30"},
        {"question": "ok", "end": "not-a-date"},
        {"question": "ok", "end": "2099-01-01T00:00:00Z"},
    ],
)
def test_bad_questions_and_windows_are_refused(body):
    app, store = make()
    assert post(TestClient(app), **body).status_code == 422
    assert not store.investigations


def test_daily_limit_stops_the_next_question():
    app, _ = make(daily_limit=2)
    c = TestClient(app)
    assert post(c).status_code == 201 and post(c).status_code == 201
    assert post(c).status_code == 429


def test_only_one_investigation_runs_at_a_time():
    release = asyncio.Event
    started = {}

    async def scenario():
        gate = release()

        async def slow(question, start, end):
            started["yes"] = True
            await gate.wait()
            return result()

        app, _ = make(slow)
        transport = httpx.ASGITransport(app=app)
        async with httpx.AsyncClient(transport=transport, base_url="http://t") as c:
            headers = {"authorization": f"Bearer {ME}"}
            first = asyncio.create_task(
                c.post("/investigations", json={"question": "a"}, headers=headers)
            )
            while "yes" not in started:
                await asyncio.sleep(0.01)
            second = await c.post("/investigations", json={"question": "b"}, headers=headers)
            gate.set()
            return second.status_code, (await first).status_code

    assert asyncio.run(scenario()) == (429, 201)


def test_a_failing_run_is_stored_as_failed_and_leaks_nothing():
    async def broken(question, start, end):
        raise RuntimeError("secret internal detail")

    app, store = make(broken)
    response = post(TestClient(app))
    assert response.status_code == 502
    assert "secret internal detail" not in response.text
    assert next(iter(store.investigations.values()))["status"] == "failed"


def test_every_request_is_audited_without_secrets():
    app, store = make(daily_limit=1)
    c = TestClient(app)
    post(c, token=None, question=SECRET_QUESTION)
    post(c, token=BAD, question=SECRET_QUESTION)
    post(c, token=STRANGER, question=SECRET_QUESTION)
    made = post(c, question=SECRET_QUESTION).json()
    post(c, question=SECRET_QUESTION)  # over the daily limit
    c.get(f"/investigations/{made['id']}", headers={"authorization": f"Bearer {ME}"})
    codes = [(a["status"], a["reason"]) for a in store.audit]
    assert codes == [
        (401, "no_token"),
        (401, "bad_token"),
        (403, "not_allowed"),
        (201, ""),
        (429, "daily_limit"),
        (200, ""),
    ]
    assert store.audit[3]["investigationId"] == made["id"]
    assert store.audit[0]["investigationId"] == "none"
    text = str(store.audit)
    assert "secret-marker-xyz" not in text and "Bearer" not in text and BAD not in text


def test_audit_has_no_way_to_change_or_delete_records():
    for name in dir(InMemoryStore):
        assert not (name.endswith("_audit") and name != "add_audit"), name
    assert not any(n.startswith(("update_", "delete_", "remove_")) for n in dir(InMemoryStore))


def test_a_valid_traceparent_joins_the_callers_trace():
    seen = {}

    async def runner(question, start, end):
        seen["trace"] = format(trace.get_current_span().get_span_context().trace_id, "032x")
        return result()

    app, _ = make(runner)
    caller_trace = "4bf92f3577b34da6a3ce929d0e0e4736"
    header = {
        "authorization": f"Bearer {ME}",
        "traceparent": f"00-{caller_trace}-00f067aa0ba902b7-01",
    }
    TestClient(app).post("/investigations", json={"question": "x"}, headers=header)
    assert seen["trace"] == caller_trace
    seen.clear()
    header["traceparent"] = "garbage"
    TestClient(app).post("/investigations", json={"question": "x"}, headers=header)
    assert seen["trace"] != caller_trace


# --- the token check, with a key made here, so no network and no Entra ---

KEY = rsa.generate_private_key(public_exponent=65537, key_size=2048)


def checker():
    c = EntraTokenChecker(TENANT, f"api://{AUDIENCE}")

    class Signing:
        key = KEY.public_key()

    c._jwks.get_signing_key_from_jwt = lambda token: Signing  # no download
    return c


def token(**claims):
    base = {
        "iss": f"https://sts.windows.net/{TENANT}/",
        "aud": AUDIENCE,
        "tid": TENANT,
        "oid": ME,
        "exp": int(time.time()) + 600,
    }
    base.update(claims)
    return jwt.encode({k: v for k, v in base.items() if v is not None}, KEY, algorithm="RS256")


def test_entra_token_accepts_both_issuers_and_both_audience_spellings():
    c = checker()
    assert c.check(token()) == ME
    assert c.check(token(iss=f"https://login.microsoftonline.com/{TENANT}/v2.0")) == ME
    assert c.check(token(aud=f"api://{AUDIENCE}")) == ME


@pytest.mark.parametrize(
    "claims",
    [
        {"exp": int(time.time()) - 3600},
        {"aud": "someone-else"},
        {"iss": "https://sts.windows.net/other-tenant/"},
        {"tid": "other-tenant"},
        {"oid": None},
    ],
)
def test_entra_token_refuses_wrong_expired_or_foreign_tokens(claims):
    with pytest.raises(AuthError):
        checker().check(token(**claims))


def test_entra_token_refuses_a_token_signed_with_another_key():
    other = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    forged = jwt.encode(
        {
            "iss": f"https://sts.windows.net/{TENANT}/",
            "aud": AUDIENCE,
            "tid": TENANT,
            "oid": ME,
            "exp": int(time.time()) + 600,
        },
        other,
        algorithm="RS256",
    )
    with pytest.raises(AuthError):
        checker().check(forged)


def test_audit_records_trace_tokens_outcome_and_stop_reason():
    async def runner(question, start, end):
        return ArjunResult(
            trace_id="f" * 32,
            problem_found=False,
            summary="s",
            input_tokens=700,
            output_tokens=300,
            stopped_reason="token_limit",
        )

    app, store = make(runner)
    c = TestClient(app)
    post(c)
    post(c, token=STRANGER)
    done, refused = store.audit
    assert (done["outcome"], done["trace_id"], done["tokens"], done["stopped_reason"]) == (
        "done",
        "f" * 32,
        1000,
        "token_limit",
    )
    assert (refused["outcome"], refused["trace_id"], refused["tokens"]) == ("refused", "", 0)


def test_audit_marks_a_failed_run_as_failed():
    async def broken(question, start, end):
        raise RuntimeError("boom")

    app, store = make(broken)
    post(TestClient(app))
    assert store.audit[0]["outcome"] == "failed" and store.audit[0]["status"] == 502


def test_the_health_probe_is_not_audited_but_everything_else_is():
    app, store = make()
    c = TestClient(app)
    for _ in range(3):
        c.get("/healthz")
    assert store.audit == []
    c.get("/investigations")
    assert len(store.audit) == 1 and store.audit[0]["status"] == 401
