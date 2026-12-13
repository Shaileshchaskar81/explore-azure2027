import json
from types import SimpleNamespace

import pytest
import yaml

import faults

NOW = 1_000_000.0


class FakeAz:
    """Pretends to be the az command. Keeps each app's settings in memory."""

    def __init__(self, web=None, orders=None):
        self.env = {"ca-shop-web-dev": dict(web or {}), "ca-shop-orders-dev": dict(orders or {})}
        self.updates = []

    def __call__(self, cmd, **kwargs):
        args = cmd[1:]
        app = args[args.index("-n") + 1]
        if args[1] == "show":
            items = [{"name": k, "value": v} for k, v in self.env[app].items()]
            return SimpleNamespace(returncode=0, stdout=json.dumps(items), stderr="")
        self.updates.append((app, args))
        return SimpleNamespace(returncode=0, stdout="{}", stderr="")


@pytest.fixture(autouse=True)
def az_exists(monkeypatch):
    monkeypatch.setattr(faults.shutil, "which", lambda name: "az")


def test_on_sets_the_fault_on_the_right_app_with_an_expiry():
    fake = FakeAz()
    until = faults.switch_on("bad-deployment", 10, "rg-sre-dev", fake, NOW)
    assert until == int(NOW + 600)
    app, args = fake.updates[0]
    assert app == "ca-shop-web-dev"
    assert "FAULT=bad-deployment" in args and f"FAULT_UNTIL={until}" in args


def test_refuses_unknown_fault_other_group_and_long_expiry():
    fake = FakeAz()
    for call in (
        lambda: faults.switch_on("nonsense", 10, "rg-sre-dev", fake, NOW),
        lambda: faults.switch_on("error-spike", 10, "rg-other", fake, NOW),
        lambda: faults.switch_on("error-spike", 121, "rg-sre-dev", fake, NOW),
        lambda: faults.switch_on("error-spike", 0, "rg-sre-dev", fake, NOW),
    ):
        with pytest.raises(faults.FaultError):
            call()
    assert fake.updates == []


def test_refuses_a_second_fault_while_one_is_on():
    fake = FakeAz(orders={"FAULT": "error-spike", "FAULT_UNTIL": str(int(NOW + 600))})
    with pytest.raises(faults.FaultError, match="already on"):
        faults.switch_on("bad-deployment", 10, "rg-sre-dev", fake, NOW)


def test_an_expired_fault_does_not_block_a_new_one():
    fake = FakeAz(orders={"FAULT": "error-spike", "FAULT_UNTIL": str(int(NOW - 5))})
    faults.switch_on("bad-deployment", 10, "rg-sre-dev", fake, NOW)
    assert len(fake.updates) == 1


def test_off_clears_only_the_apps_that_have_settings():
    fake = FakeAz(
        orders={"FAULT": "crash-loop", "FAULT_UNTIL": "99999999999"}, web={"FAULT": "none"}
    )
    assert faults.switch_off("rg-sre-dev", fake) == ["shop-orders"]
    assert "--remove-env-vars" in fake.updates[0][1]


def test_main_prints_status_and_returns_an_error_code_for_bad_input(capsys):
    fake = FakeAz()
    assert faults.main(["status"], run=fake, now=NOW) == 0
    assert "shop-web: none" in capsys.readouterr().out
    assert faults.main(["on", "nonsense"], run=fake, now=NOW) == 1
    assert "Unknown fault" in capsys.readouterr().err


def test_the_answer_key_matches_the_command():
    with open("faults/faults.yaml", encoding="utf-8") as handle:
        key = yaml.safe_load(handle)["faults"]
    assert {item["id"]: item["service"] for item in key} == faults.FAULTS
    for item in key:
        for field in ("users_see", "root_cause", "evidence"):
            assert item[field], f"{item['id']} has no {field}"
        assert item["grading"]["signal_any"], f"{item['id']} has no grading signals"
