"""Send traces, metrics and logs to Application Insights when it is configured."""

import os


def setup_telemetry() -> bool:
    """Turn telemetry on only if a connection string is set. Returns whether it is on."""
    if not os.environ.get("APPLICATIONINSIGHTS_CONNECTION_STRING"):
        return False
    from azure.monitor.opentelemetry import configure_azure_monitor

    configure_azure_monitor()
    return True
