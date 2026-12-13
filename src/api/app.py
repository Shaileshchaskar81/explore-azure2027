"""The platform API: the one way in (AD-1). Sign in with Entra, ask, read back, with an audit trail."""

import asyncio
import logging
import re
import uuid
from collections.abc import Awaitable, Callable
from datetime import UTC, datetime, timedelta

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse
from opentelemetry import context as otel_context
from opentelemetry import trace

from agents.arjun.contract import ArjunResult
from agents.sanjaya.agent import default_window
from api.auth import AuthError, TokenChecker
from api.settings import Settings
from api.store import Store
from api.view import public, result_view

log = logging.getLogger("api")

# (question, start, end) -> Arjun's result. Production wires the real agents; tests pass a fake.
Runner = Callable[[str, str, str], Awaitable[ArjunResult]]

RUN_TIMEOUT_SECONDS = 150  # Arjun stops itself at 120 s; this is only the backstop
TRACEPARENT = re.compile(r"^00-([0-9a-f]{32})-([0-9a-f]{16})-[0-9a-f]{2}$")


def _now() -> datetime:
    return datetime.now(UTC)


def _stamp(moment: datetime) -> str:
    return moment.strftime("%Y-%m-%dT%H:%M:%SZ")


def _parent_context(header: str | None):
    """Join the caller's trace when it sends a valid traceparent header (editor chat, P2)."""
    match = TRACEPARENT.match(header or "")
    if not match or set(match.group(1)) == {"0"} or set(match.group(2)) == {"0"}:
        return None
    parent = trace.SpanContext(
        trace_id=int(match.group(1), 16),
        span_id=int(match.group(2), 16),
        is_remote=True,
        trace_flags=trace.TraceFlags(trace.TraceFlags.SAMPLED),
    )
    return trace.set_span_in_context(trace.NonRecordingSpan(parent))


def _read_window(body: dict, settings: Settings) -> tuple[str, str]:
    minutes = body.get("minutes", settings.default_window_minutes)
    if isinstance(minutes, bool) or not isinstance(minutes, int):
        raise HTTPException(422, "minutes must be a whole number")
    if not 1 <= minutes <= settings.max_window_minutes:
        raise HTTPException(422, f"minutes must be between 1 and {settings.max_window_minutes}")
    end = _now()
    if body.get("end"):
        try:
            end = datetime.fromisoformat(str(body["end"]))
        except ValueError:
            raise HTTPException(422, "end must look like 2026-12-13T01:30:02Z") from None
        if end.tzinfo is None:
            end = end.replace(tzinfo=UTC)
        if end > _now() + timedelta(minutes=5):
            raise HTTPException(422, "end cannot be in the future")
    return default_window(minutes, end)


def create_app(settings: Settings, checker: TokenChecker, store: Store, runner: Runner) -> FastAPI:
    app = FastAPI(title="SRE platform API", docs_url=None, redoc_url=None, openapi_url=None)
    busy = asyncio.Lock()  # one investigation at a time (story 5.1, limits)

    @app.middleware("http")
    async def audit(request: Request, call_next):
        request.state.caller = "anonymous"
        request.state.investigation_id = "none"
        request.state.reason = ""
        request.state.detail = {}  # trace ID, tokens, outcome and stop reason, once known
        response = await call_next(request)
        if request.url.path == "/healthz":
            return response  # the platform's own probe: no caller, no data, one every 10 seconds
        detail = request.state.detail
        record = {
            "id": str(uuid.uuid4()),
            "type": "audit",
            "investigationId": request.state.investigation_id,  # partition key (ADR 0011)
            "time": _stamp(_now()),
            "method": request.method,
            "path": request.url.path,  # never the query string, the body or the token
            "status": response.status_code,
            "caller": request.state.caller,
            "reason": request.state.reason,
            "outcome": detail.get("outcome", "ok" if response.status_code < 400 else "refused"),
            "trace_id": detail.get("trace_id", ""),
            "tokens": detail.get("tokens", 0),
            "stopped_reason": detail.get("stopped_reason", ""),
        }
        try:
            store.add_audit(record)
        except Exception:
            log.exception("audit write failed")
        return response

    def caller_of(request: Request) -> str:
        header = request.headers.get("authorization", "")
        scheme, _, token = header.partition(" ")
        if scheme.lower() != "bearer" or not token:
            request.state.reason = "no_token"
            raise HTTPException(401, "Sign in first: send a bearer token.")
        try:
            oid = checker.check(token)
        except AuthError:
            request.state.reason = "bad_token"
            raise HTTPException(401, "That token is not valid for this API.") from None
        request.state.caller = oid
        if oid not in settings.allowed_oids:
            request.state.reason = "not_allowed"
            raise HTTPException(403, "This account is not allowed to use the API.")
        return oid

    @app.get("/healthz")
    async def healthz():
        return {"ok": True}

    @app.post("/investigations", status_code=201)
    async def create(request: Request):
        oid = caller_of(request)
        try:
            body = await request.json()
        except ValueError:
            body = None
        if not isinstance(body, dict):
            raise HTTPException(422, "Send a JSON object with a question.")
        question = str(body.get("question", "")).strip()
        if not question:
            raise HTTPException(422, "question is required")
        if len(question) > settings.max_question_chars:
            raise HTTPException(
                422, f"question must be at most {settings.max_question_chars} characters"
            )
        start, end = _read_window(body, settings)
        since = _stamp(_now() - timedelta(hours=24))
        if store.count_since(oid, since) >= settings.daily_limit:
            request.state.reason = "daily_limit"
            raise HTTPException(429, f"Daily limit of {settings.daily_limit} questions reached.")
        if busy.locked():
            request.state.reason = "busy"
            raise HTTPException(429, "Another investigation is running. Try again shortly.")

        investigation_id = str(uuid.uuid4())
        request.state.investigation_id = investigation_id
        doc = {
            "id": investigation_id,
            "investigationId": investigation_id,
            "type": "investigation",
            "owner": oid,
            "created": _stamp(_now()),
            "ttl": settings.retention_seconds,
            "question": question,
            "window": {"start": start, "end": end},
            "status": "running",
        }
        token = None
        parent = _parent_context(request.headers.get("traceparent"))
        if parent is not None:
            token = otel_context.attach(parent)
        try:
            async with busy:
                result = await asyncio.wait_for(runner(question, start, end), RUN_TIMEOUT_SECONDS)
            doc.update(status="done", result=result_view(result), trace_id=result.trace_id)
            request.state.detail = {
                "outcome": "done",
                "trace_id": result.trace_id,
                "tokens": result.input_tokens + result.output_tokens,
                "stopped_reason": result.stopped_reason,
            }
        except Exception as problem:  # noqa: BLE001 - keep the failure, never the details
            log.error("investigation failed: %s", type(problem).__name__)
            request.state.reason = "run_failed"
            request.state.detail = {"outcome": "failed"}
            doc.update(status="failed", error="The investigation could not finish.")
        finally:
            if token is not None:
                otel_context.detach(token)
        store.add_investigation(doc)
        status = 201 if doc["status"] == "done" else 502
        return JSONResponse(public(doc), status_code=status)

    @app.get("/investigations/{investigation_id}")
    async def show(investigation_id: str, request: Request):
        oid = caller_of(request)
        request.state.investigation_id = investigation_id
        doc = store.get_investigation(investigation_id)
        if not doc or doc.get("owner") != oid:
            raise HTTPException(404, "No such investigation.")
        return public(doc)

    @app.get("/investigations")
    async def list_mine(request: Request):
        oid = caller_of(request)
        rows = store.list_investigations(oid, 20)
        return [
            {
                k: v
                for k, v in public(d).items()
                if k in ("id", "created", "question", "status", "trace_id")
            }
            for d in rows
        ]

    return app
