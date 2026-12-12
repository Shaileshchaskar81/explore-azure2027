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
