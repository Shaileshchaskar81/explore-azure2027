"""Where investigations and the audit trail live (AD-7, ADR 0011).

The audit store has one way in, `add_audit`. There is no update and no delete, and the Cosmos
role given to the API (Terraform) only allows the same two things: create and read.
"""

import threading
from typing import Any, Protocol


class Store(Protocol):
    def add_investigation(self, doc: dict) -> None: ...
    def get_investigation(self, investigation_id: str) -> dict | None: ...
    def list_investigations(self, owner: str, limit: int) -> list[dict]: ...
    def count_since(self, owner: str, since_iso: str) -> int: ...
    def add_audit(self, record: dict) -> None: ...


class InMemoryStore:
    """For tests and for running the API on a laptop without Azure."""

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self.investigations: dict[str, dict] = {}
        self.audit: list[dict] = []

    def add_investigation(self, doc: dict) -> None:
        with self._lock:
            self.investigations[doc["id"]] = dict(doc)

    def get_investigation(self, investigation_id: str) -> dict | None:
        with self._lock:
            doc = self.investigations.get(investigation_id)
            return dict(doc) if doc else None

    def list_investigations(self, owner: str, limit: int) -> list[dict]:
        with self._lock:
            mine = [d for d in self.investigations.values() if d["owner"] == owner]
        return sorted(mine, key=lambda d: d["created"], reverse=True)[:limit]

    def count_since(self, owner: str, since_iso: str) -> int:
        with self._lock:
            return sum(
                1
                for d in self.investigations.values()
                if d["owner"] == owner and d["created"] >= since_iso
            )

    def add_audit(self, record: dict) -> None:
        with self._lock:
            self.audit.append(dict(record))


class CosmosStore:
    """Cosmos DB with the managed identity. No account keys exist (AD-8)."""

    def __init__(self, endpoint: str, database: str, credential: Any) -> None:
        from azure.cosmos import CosmosClient

        db = CosmosClient(endpoint, credential=credential).get_database_client(database)
        self._inv = db.get_container_client("investigations")
        self._audit = db.get_container_client("audit")

    def add_investigation(self, doc: dict) -> None:
        self._inv.create_item(doc)

    def get_investigation(self, investigation_id: str) -> dict | None:
        from azure.cosmos.exceptions import CosmosResourceNotFoundError

        try:
            return self._inv.read_item(item=investigation_id, partition_key=investigation_id)
        except CosmosResourceNotFoundError:
            return None

    def list_investigations(self, owner: str, limit: int) -> list[dict]:
        query = (
            "SELECT * FROM c WHERE c.type = 'investigation' AND c.owner = @o "
            "ORDER BY c.created DESC OFFSET 0 LIMIT @n"
        )
        params = [{"name": "@o", "value": owner}, {"name": "@n", "value": limit}]
        return list(
            self._inv.query_items(query, parameters=params, enable_cross_partition_query=True)
        )

    def count_since(self, owner: str, since_iso: str) -> int:
        query = (
            "SELECT VALUE COUNT(1) FROM c WHERE c.type = 'investigation' "
            "AND c.owner = @o AND c.created >= @s"
        )
        params = [{"name": "@o", "value": owner}, {"name": "@s", "value": since_iso}]
        rows = list(
            self._inv.query_items(query, parameters=params, enable_cross_partition_query=True)
        )
        return int(rows[0]) if rows else 0

    def add_audit(self, record: dict) -> None:
        self._audit.create_item(record)
