"""Enumerate cost per emitted token, with no drafting as an actual competitor."""

from fractions import Fraction
import json
from pathlib import Path

import pytest

from chimeraforge.replay import ReplayError, replay_draft_budget

EXAMPLE = Path(__file__).parents[1] / "examples/replay/draft-budget.json"


def _example():
    return json.loads(EXAMPLE.read_bytes())


def test_enumerate_each_candidate_without_using_reported_survival():
    result = replay_draft_budget(EXAMPLE)
    assert result["best_depth"] == 2
    for depth, entry in enumerate(result["curve"]):
        total = sum(1 + min(depth, k) for k in [4, 2, 2, 1, 0])
        elapsed = [100, 115, 140, 175, 210][depth] * 5
        assert entry["depth"] == depth
        assert entry["required_bytes"] == [816, 944, 952, 968, 984][depth]
        assert entry["emitted_tokens"] == total
        assert entry["expected_tokens"] == total / 5
        assert entry["ns_per_token"] == float(Fraction(elapsed, total))


def test_perfect_acceptance_and_first_token_only():
    data = _example()
    for k, expected in [(4, 4), (1, 1), (0, 0)]:
        for row in data["acceptance"]["records"]:
            row["accepted"] = k
        assert replay_draft_budget(data)["best_depth"] == expected


def test_slow_draft():
    data = _example()
    for row in data["costs"][1:]:
        row["draft_ns"] *= 100
    assert replay_draft_budget(data)["best_depth"] == 0


@pytest.mark.parametrize(
    "available,expected", [(815, None), (816, 0), (920, 0), (944, 1), (952, 2)]
)
def test_required_residency_and_working_space(available, expected):
    report = replay_draft_budget({**_example(), "available_bytes": available})
    assert report["best_depth"] == expected
    assert all(row["feasible"] == (row["required_bytes"] <= available) for row in report["curve"])


def test_tie_and_one_nanosecond_advantage_beyond_double_precision():
    data = _example()
    data["costs"] = data["costs"][:2]
    data["acceptance"]["records"] = [dict(proposed=1, accepted=1)]
    data["costs"][0]["verify_ns"] = 2**60
    data["costs"][1].update(draft_ns=2**60, verify_ns=2**60)
    assert replay_draft_budget(data)["best_depth"] == 0
    data["costs"][1]["verify_ns"] -= 1
    report = replay_draft_budget(data)
    assert report["curve"][0]["ns_per_token"] == report["curve"][1]["ns_per_token"]
    assert report["best_depth"] == 1


def test_native_counter_window_equals_raw_steps():
    data = _example()
    native = json.loads((EXAMPLE.parent / "acceptance.json").read_bytes())
    data["costs"].reverse()
    data["acceptance"] = native
    with pytest.raises(ReplayError, match="model_name"):
        replay_draft_budget(data)
    data["target"] = "synthetic-draft"
    result = replay_draft_budget(data)
    assert result["curve"] == replay_draft_budget(EXAMPLE)["curve"]
    assert result["target_label_source"] == "vllm_model_name"
    assert replay_draft_budget(EXAMPLE)["target_label_source"] == "caller"


def test_unmatched_cohorts_cannot_be_extrapolated():
    data = _example()
    data["acceptance"]["records"][-1]["proposed"] = 2
    with pytest.raises(ReplayError, match="every"):
        replay_draft_budget(data)
    data["costs"] = data["costs"][:3]
    assert replay_draft_budget(data)["best_depth"] == 2


@pytest.mark.parametrize(
    "field,value",
    [
        ("depth", 0),
        ("depth", 6),
        ("draft_ns", 0),
        ("verify_ns", False),
        ("scratch_bytes", -1),
    ],
)
def test_invalid_cost(field, value):
    data = _example()
    data["costs"][1][field] = value
    with pytest.raises(ReplayError):
        replay_draft_budget(data)


@pytest.mark.parametrize(
    "field,value",
    [
        ("target", ""),
        ("costs", []),
        ("draft_bytes", 0),
        ("acceptance", "path"),
        ("available_bytes", False),
        ("costs", _example()["costs"][1:]),
        ("costs", _example()["costs"][:1]),
    ],
)
def test_invalid_config(field, value):
    with pytest.raises(ReplayError):
        replay_draft_budget({**_example(), field: value})
