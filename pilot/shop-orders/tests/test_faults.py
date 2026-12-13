from app import faults


def test_none_by_default(monkeypatch):
    monkeypatch.delenv("FAULT", raising=False)
    assert faults.active() == "none"


def test_on_while_the_expiry_is_in_the_future(monkeypatch):
    monkeypatch.setenv("FAULT", "slow-dependency")
    monkeypatch.setenv("FAULT_UNTIL", "2000")
    assert faults.active(now=1000) == "slow-dependency"


def test_off_after_the_expiry(monkeypatch):
    monkeypatch.setenv("FAULT", "slow-dependency")
    monkeypatch.setenv("FAULT_UNTIL", "2000")
    assert faults.active(now=2000) == "none"


def test_off_without_an_expiry_or_with_a_bad_one(monkeypatch):
    monkeypatch.setenv("FAULT", "error-spike")
    monkeypatch.delenv("FAULT_UNTIL", raising=False)
    assert faults.active() == "none"
    monkeypatch.setenv("FAULT_UNTIL", "soon")
    assert faults.active() == "none"
