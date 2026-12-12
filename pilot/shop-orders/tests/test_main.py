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


# ---- faults (story 1.5)
import time

import pytest

from app import main as orders


@pytest.fixture
def fault(monkeypatch):
    def turn_on(name, seconds=60):
        monkeypatch.setenv("FAULT", name)
        monkeypatch.setenv("FAULT_UNTIL", str(time.time() + seconds))

    monkeypatch.setenv("FAULT", "none")
    return turn_on


def test_no_fault_means_no_delay_and_no_errors(fault, monkeypatch):
    slept = []
    monkeypatch.setattr(orders, "sleep", slept.append)
    monkeypatch.setattr(orders, "chance", lambda: 0.0)
    assert client.get("/orders/1001").status_code == 200
    assert slept == []


def test_slow_dependency_waits(fault, monkeypatch):
    slept = []
    monkeypatch.setattr(orders, "sleep", slept.append)
    fault("slow-dependency")
    assert client.get("/orders/1001").status_code == 200
    assert slept == [orders.SLOW_SECONDS]


def test_error_spike_fails_about_half(fault, monkeypatch):
    fault("error-spike")
    monkeypatch.setattr(orders, "chance", lambda: 0.1)
    assert client.get("/orders/1001").status_code == 500
    monkeypatch.setattr(orders, "chance", lambda: 0.9)
    assert client.get("/orders/1001").status_code == 200


def test_crash_check_exits_only_while_the_fault_is_on(fault):
    calls = []
    orders.crash_check(calls.append)
    assert calls == []
    fault("crash-loop")
    orders.crash_check(calls.append)
    assert calls == [1]


def test_leak_grows_then_clears_when_the_fault_ends(fault, monkeypatch):
    monkeypatch.setattr(orders, "LEAK_CHUNK_BYTES", 1024)
    orders.leaked.clear()
    fault("memory-pressure")
    assert orders.leak_step() is True
    assert orders.leak_step() is True
    assert len(orders.leaked) == 2
    monkeypatch.setenv("FAULT", "none")
    assert orders.leak_step() is False
    assert orders.leaked == []


def test_start_faults_does_nothing_without_a_fault(fault):
    orders.leaked.clear()
    orders.start_faults()
    assert orders.leaked == []
