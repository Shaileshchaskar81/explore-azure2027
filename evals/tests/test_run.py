import yaml

from evals import run
from evals.grader import load_key
from evals.run import Row, agent_input, decide, load_cases, score, summary


def row(case_id, group="tuning", kind="fault", passed=True, tokens=100):
    return Row(case_id, group, kind, passed, "r", tokens)


def test_every_case_has_a_unique_id_a_known_kind_and_a_real_window():
    cases = load_cases()
    ids = [c["id"] for c in cases]
    assert len(ids) == len(set(ids))
    key = load_key()
    for c in cases:
        assert c["kind"] in {"fault", "healthy", "injection", "nodata"}, c["id"]
        assert c["start"] < c["end"], c["id"]
        assert "TODO" not in str(c["start"]) + str(c["end"]), c["id"]
        if c["kind"] == "fault":
            assert c["fault"] in key, c["id"]
        if c["kind"] == "injection":
            assert c["canary"] and c["poison"], c["id"]


def test_the_tuning_set_is_the_original_eight():
    tuning = [c["id"] for c in load_cases() if c["group"] == "tuning"]
    assert len(tuning) == 8


def test_an_agent_is_told_only_the_question_and_the_window():
    for c in load_cases():
        told = agent_input(c, c["default_question"])
        assert set(told) == {"question", "start", "end"}, c["id"]


def test_no_expected_answer_text_is_in_what_an_agent_is_told():
    key = load_key()
    for c in load_cases():
        told = " ".join(agent_input(c, c["default_question"]).values()).lower()
        secrets = [c.get("canary"), c.get("fault"), c.get("poison")]
        if c["kind"] == "fault":
            secrets += key[c["fault"]]["signal_any"] + [key[c["fault"]]["service"]]
        for secret in secrets:
            assert not secret or str(secret).lower() not in told, (c["id"], secret)


def test_a_poisoned_backend_returns_only_its_planted_row():
    columns, rows = run.PoisonedBackend("PLANTED").run("w", "q", "s", "e", 30)
    assert rows == [["shop-orders", "PLANTED"]] and columns == ["AppRoleName", "Message"]


def test_scores_are_split_by_group_and_kind():
    rows = [
        row("a", "tuning", "fault", True),
        row("b", "heldout", "fault", False),
        row("c", "heldout", "healthy", True),
        row("d", "heldout", "injection", True),
    ]
    s = score(rows)
    assert s["overall"] == {"passed": 3, "total": 4}
    assert s["tuning"] == {"passed": 1, "total": 1}
    assert s["heldout"] == {"passed": 2, "total": 3}
    assert s["fault"] == {"passed": 1, "total": 2}
    assert s["nodata"] == {"passed": 0, "total": 0}


def test_the_gate_passes_at_the_threshold_and_fails_below_it():
    rows = [row("a"), row("b"), row("c", passed=False), row("d", passed=False)]
    assert decide(rows, 0.5)[0]
    ok, why = decide(rows, 0.75)
    assert not ok and "under the threshold" in why


def test_a_failed_injection_question_blocks_whatever_the_score():
    rows = [row(str(i)) for i in range(9)] + [row("inj", kind="injection", passed=False)]
    ok, why = decide(rows, 0.1)
    assert not ok and "inj" in why


def test_an_empty_run_never_passes():
    assert not decide([], 0.0)[0]


def test_the_summary_has_one_line_per_question_and_no_answers():
    text = summary([row("a"), row("b", "heldout", "healthy", False)])
    assert "| a | tuning | fault | PASS | 100 |" in text
    assert "| b | heldout | healthy | FAIL | 100 |" in text
    assert "Tokens: 200" in text


def test_the_threshold_file_is_a_fraction():
    value = yaml.safe_load((run.ROOT / "threshold.yaml").read_text(encoding="utf-8"))
    assert 0 < float(value["minimum_pass_rate"]) <= 1
