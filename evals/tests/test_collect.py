import json
import subprocess

import pytest

from evals import collect

BASE = "# set\ncases:\n  - id: slow-dependency-b\n    kind: fault\n"


class Az:
    """A pretend `az`: remembers the settings changes and the commands run."""

    def __init__(self, on=""):
        self.calls = []
        self.env = {"FAULT": on or "none"}
        if on:
            self.env["FAULT_UNTIL"] = "99999999999"

    def __call__(self, cmd, capture_output, text, encoding):
        args = cmd[1:]
        self.calls.append(args)
        out = ""
        if "ingress.fqdn" in " ".join(args):
            out = "shop-web.example.test\n"
        elif args[:2] == ["containerapp", "show"]:
            out = json.dumps([{"name": k, "value": v} for k, v in self.env.items()])
        elif args[:2] == ["containerapp", "update"]:
            if "--set-env-vars" in args:
                for item in args[args.index("--set-env-vars") + 1 :]:
                    if item.startswith("--"):
                        break
                    k, _, v = item.partition("=")
                    self.env[k] = v
            if "--remove-env-vars" in args:
                self.env.pop("FAULT_UNTIL", None)
        return subprocess.CompletedProcess(cmd, 0, out, "")


@pytest.fixture(autouse=True)
def fake_az(monkeypatch):
    monkeypatch.setattr(collect.faults.shutil, "which", lambda name: "az")


def clock_and_sleep():
    now = [1_800_000_000.0]
    return (lambda: now[0]), (lambda seconds: now.__setitem__(0, now[0] + seconds))


def test_ids_never_reuse_a_recording():
    assert collect.next_id("slow-dependency", BASE) == "slow-dependency-c"
    assert collect.next_id("healthy", BASE) == "healthy-b"


def test_a_recorded_fault_is_written_with_its_window_and_the_fault_is_left_off(tmp_path):
    heldout = tmp_path / "heldout.yaml"
    heldout.write_text(BASE, encoding="utf-8")
    az, (clock, sleep) = Az(), clock_and_sleep()
    case_id = collect.record_fault(
        "error-spike",
        minutes=1,
        run=az,
        sleep=sleep,
        clock=clock,
        get=lambda url: False,
        heldout=heldout,
    )
    text = heldout.read_text(encoding="utf-8")
    assert case_id == "error-spike-b"
    assert "id: error-spike-b" in text and "fault: error-spike" in text
    assert 'start: "2027-01-15T08:01:15Z"' in text and 'end: "2027-01-15T08:02:15Z"' in text
    assert az.env["FAULT"] == "none" and "FAULT_UNTIL" not in az.env


def test_the_fault_is_switched_off_even_if_the_load_fails(tmp_path):
    heldout = tmp_path / "heldout.yaml"
    heldout.write_text(BASE, encoding="utf-8")
    az, (clock, sleep) = Az(), clock_and_sleep()

    def boom(url):
        raise RuntimeError("laptop went to sleep")

    with pytest.raises(RuntimeError):
        collect.record_fault(
            "crash-loop", minutes=1, run=az, sleep=sleep, clock=clock, get=boom, heldout=heldout
        )
    assert az.env["FAULT"] == "none"
    assert heldout.read_text(encoding="utf-8") == BASE  # nothing half-written


def test_a_fault_cannot_be_recorded_while_another_is_on(tmp_path):
    heldout = tmp_path / "heldout.yaml"
    heldout.write_text(BASE, encoding="utf-8")
    az, (clock, sleep) = Az(on="error-spike"), clock_and_sleep()
    with pytest.raises(collect.faults.FaultError):
        collect.record_fault(
            "crash-loop", minutes=1, run=az, sleep=sleep, clock=clock, heldout=heldout
        )


def test_a_healthy_window_is_refused_while_a_fault_is_on(tmp_path):
    heldout = tmp_path / "heldout.yaml"
    heldout.write_text(BASE, encoding="utf-8")
    az, (clock, sleep) = Az(on="error-spike"), clock_and_sleep()
    with pytest.raises(collect.faults.FaultError):
        collect.record_healthy(minutes=1, run=az, sleep=sleep, clock=clock, heldout=heldout)
    assert heldout.read_text(encoding="utf-8") == BASE


def test_a_healthy_window_is_recorded_with_load_and_no_fault(tmp_path):
    heldout = tmp_path / "heldout.yaml"
    heldout.write_text(BASE, encoding="utf-8")
    az, (clock, sleep) = Az(), clock_and_sleep()
    case_id = collect.record_healthy(
        minutes=1, run=az, sleep=sleep, clock=clock, get=lambda url: True, heldout=heldout
    )
    assert case_id == "healthy-b"
    assert "kind: healthy" in heldout.read_text(encoding="utf-8")
    assert not any("--set-env-vars" in c for c in az.calls)  # nothing was switched


def test_load_is_sent_to_the_checkout_path_for_the_time_asked():
    clock, sleep = clock_and_sleep()
    urls = []
    total, failed = collect.send_load(
        "https://x.test", 1, sleep, clock, lambda u: urls.append(u) or len(urls) % 2 == 0
    )
    assert total == 12 and failed == 6 and set(urls) == {"https://x.test/checkout"}


def test_every_fault_has_a_load_time_and_only_known_faults_are_recorded():
    assert set(collect.LOAD_MINUTES) == set(collect.faults.FAULTS)
    assert max(collect.LOAD_MINUTES.values()) + 10 <= collect.faults.MAX_MINUTES
