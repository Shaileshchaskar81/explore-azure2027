"""Build the model client and the log backend from environment settings (no keys, AD-8)."""

import os

from azure.identity import DefaultAzureCredential

from tools.telemetry.tool import AzureLogsBackend

DEFAULT_API_VERSION = "2025-04-01-preview"


def settings() -> dict[str, str]:
    missing = [
        name
        for name in ("SANJAYA_AI_ENDPOINT", "SANJAYA_MODEL", "SANJAYA_WORKSPACE_ID")
        if not os.environ.get(name)
    ]
    if missing:
        raise SystemExit("Set these environment variables first: " + ", ".join(missing))
    return {
        "endpoint": os.environ["SANJAYA_AI_ENDPOINT"],
        "model": os.environ["SANJAYA_MODEL"],
        "workspace_id": os.environ["SANJAYA_WORKSPACE_ID"],
        "api_version": os.environ.get("SANJAYA_API_VERSION", DEFAULT_API_VERSION),
    }


def make_client(cfg: dict[str, str]):
    from agent_framework_openai import OpenAIChatCompletionClient

    return OpenAIChatCompletionClient(
        model=cfg["model"],
        credential=DefaultAzureCredential(),
        azure_endpoint=cfg["endpoint"],
        api_version=cfg["api_version"],
    )


def make_backend() -> AzureLogsBackend:
    return AzureLogsBackend()
