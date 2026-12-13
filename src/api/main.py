"""Start the API: `uvicorn api.main:app`. Everything it needs comes from the environment."""

import logging
import os

from azure.identity import DefaultAzureCredential

from agents.arjun import investigate
from agents.arjun.registry import SanjayaSpecialist
from agents.sanjaya.client import make_backend, make_client
from agents.sanjaya.client import settings as agent_settings
from api.app import create_app
from api.auth import EntraTokenChecker
from api.settings import from_env
from api.store import CosmosStore, InMemoryStore
from observability.tracing import flush, setup_tracing

logging.basicConfig(level=logging.INFO, format="%(message)s")
for noisy in ("azure", "httpx", "openai", "agent_framework", "opentelemetry"):
    logging.getLogger(noisy).setLevel(logging.WARNING)


def build():
    cfg = from_env()
    setup_tracing(set_global=True)
    try:
        from agent_framework.observability import enable_instrumentation

        enable_instrumentation()
    except Exception:  # noqa: BLE001 - model-call spans are a bonus
        logging.getLogger("api").warning("Model-call spans are off")
    agents = agent_settings()
    client = make_client(agents)
    specialists = [SanjayaSpecialist(client, make_backend(), agents["workspace_id"])]

    async def runner(question: str, start: str, end: str):
        try:
            return await investigate(question, start, end, client=client, specialists=specialists)
        finally:
            flush()

    endpoint = os.environ.get("SRE_COSMOS_ENDPOINT")
    if endpoint:
        store = CosmosStore(
            endpoint, os.environ.get("SRE_COSMOS_DATABASE", "sre"), DefaultAzureCredential()
        )
    else:  # laptop run without Azure storage
        store = InMemoryStore()
    return create_app(cfg, EntraTokenChecker(cfg.tenant_id, cfg.audience), store, runner)


app = build()
