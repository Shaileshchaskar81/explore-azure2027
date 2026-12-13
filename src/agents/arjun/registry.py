"""The specialists Arjun can ask, behind one small interface (AD-3)."""

from typing import Any, Protocol

from agents.contract import SpecialistResult, Task
from agents.sanjaya import investigate as sanjaya_investigate
from tools.telemetry.tool import LogsBackend

# Named in the plan but not built yet. Arjun is told, so it can say what it could not check.
NOT_AVAILABLE = {
    "vyasa": "runbooks and past incident reports (phase P2)",
    "bheem": "incident response and paging (phase P3)",
    "vishwakarma": "cloud resources, health and recent changes (phase P3)",
    "dhruv": "service objectives and error budgets (phase P5)",
    "kavach": "security posture (phase P5)",
    "kuber": "cost (phase P5)",
}


class Specialist(Protocol):
    name: str
    description: str

    async def investigate(self, task: Task) -> SpecialistResult: ...


class SanjayaSpecialist:
    name = "sanjaya"
    description = (
        "Observability. Runs read-only log queries on the app's requests, dependencies, traces, "
        "exceptions and container logs, and returns findings that cite the exact queries."
    )

    def __init__(self, client: Any, backend: LogsBackend, workspace_id: str) -> None:
        self.client, self.backend, self.workspace_id = client, backend, workspace_id

    async def investigate(self, task: Task) -> SpecialistResult:
        return await sanjaya_investigate(
            task, client=self.client, backend=self.backend, workspace_id=self.workspace_id
        )
