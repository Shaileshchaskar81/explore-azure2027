"""One trace per investigation (architecture AD-6, story 2.1).

The investigation opens one root span. Every later span (Arjun's run, each specialist, each tool
call, and the model calls when the framework's instrumentation is on) is a child of it, so they
all carry the same trace ID. The platform trace ID is that OpenTelemetry trace ID.
"""

import os
from collections.abc import Iterator
from contextlib import contextmanager
from typing import Any

from opentelemetry import trace
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor, SimpleSpanProcessor, SpanExporter

TRACER_NAME = "sre-platform"
SERVICE_NAME = "sre-platform-agents"  # shows as the role name in Application Insights
CONNECTION_STRING_VARIABLE = "APPLICATIONINSIGHTS_CONNECTION_STRING"

_provider: TracerProvider | None = None


def setup_tracing(exporter: SpanExporter | None = None, *, set_global: bool = False) -> bool:
    """Install a tracer provider. Returns True when spans will be exported somewhere.

    Pass an exporter in tests. Otherwise the Application Insights connection string is read from
    the environment; it is never stored in the repo. Without either, spans are still created, so
    the trace ID exists, but they go nowhere.
    """
    global _provider
    provider = TracerProvider(resource=Resource.create({"service.name": SERVICE_NAME}))
    exported = False
    if exporter is not None:
        provider.add_span_processor(SimpleSpanProcessor(exporter))
        exported = True
    elif os.environ.get(CONNECTION_STRING_VARIABLE):
        from azure.monitor.opentelemetry.exporter import AzureMonitorTraceExporter

        provider.add_span_processor(BatchSpanProcessor(AzureMonitorTraceExporter()))
        exported = True
    _provider = provider
    if set_global:
        trace.set_tracer_provider(provider)
    return exported


def flush() -> None:
    """Send any waiting spans before the program ends."""
    if _provider is not None:
        _provider.force_flush()


def get_tracer() -> trace.Tracer:
    if _provider is None:
        setup_tracing()  # no exporter, but spans get real trace IDs
    assert _provider is not None
    return _provider.get_tracer(TRACER_NAME)


def trace_id_of(span: trace.Span) -> str:
    return format(span.get_span_context().trace_id, "032x")


@contextmanager
def span(name: str, attributes: dict[str, Any] | None = None, *, context=None) -> Iterator:
    """Open a child span of whatever span is current (or of the given context)."""
    with get_tracer().start_as_current_span(
        name, context=context, attributes=attributes or {}, record_exception=False
    ) as current:
        yield current
