import requests
from fastapi.testclient import TestClient

from app import main

client = TestClient(main.app)


class FakeReply:
    def raise_for_status(self):
        pass

    def json(self):
        return {"id": 1001}


def test_health():
    assert client.get("/healthz").json() == {"status": "ok"}


def test_checkout_ok(monkeypatch):
    monkeypatch.setattr(main.requests, "get", lambda *a, **k: FakeReply())
    body = client.get("/checkout").json()
    assert body == {"status": "ok", "order": {"id": 1001}}


def test_checkout_when_orders_is_down(monkeypatch):
    def broken(*a, **k):
        raise requests.ConnectionError("down")

    monkeypatch.setattr(main.requests, "get", broken)
    assert client.get("/checkout").status_code == 502


# ---- faults (story 1.5)
import time


def test_checkout_uses_the_normal_path_with_no_fault(monkeypatch):
    seen = []
    monkeypatch.setenv("FAULT", "none")
    monkeypatch.setattr(main.requests, "get", lambda url, **k: seen.append(url) or FakeReply())
    client.get("/checkout")
    assert seen[0].endswith("/orders/1001")


def test_bad_deployment_uses_the_wrong_path(monkeypatch):
    seen = []
    monkeypatch.setenv("FAULT", "bad-deployment")
    monkeypatch.setenv("FAULT_UNTIL", str(time.time() + 60))
    monkeypatch.setattr(main.requests, "get", lambda url, **k: seen.append(url) or FakeReply())
    client.get("/checkout")
    assert seen[0].endswith("/order/1001")
