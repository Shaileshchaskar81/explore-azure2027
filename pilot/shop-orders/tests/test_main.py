from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health():
    assert client.get("/healthz").json() == {"status": "ok"}


def test_known_order():
    body = client.get("/orders/1001").json()
    assert body["id"] == 1001
    assert body["total"] > 0


def test_unknown_order_is_404():
    assert client.get("/orders/5").status_code == 404
