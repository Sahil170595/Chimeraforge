"""Cold reads, prefetch and LRU eviction are separate from resident tensor bytes."""

import json
from pathlib import Path
import random

import pytest

from chimeraforge.replay import ReplayError, replay_residency

EXAMPLE = Path(__file__).resolve().parents[1] / "examples/replay/residency.json"


def _example():
    return json.loads(EXAMPLE.read_bytes())


def test_hot_is_worth_pinning_only_at_the_smaller_budget():
    report = replay_residency(EXAMPLE)
    small, large = report["budgets"]
    assert report["model_switches"] == 4
    assert [small["best_pins"], large["best_pins"]] == [["hot"], []]
    lru, hot, burst, both = small["policies"]
    assert lru["pins"] == [] and lru["loads"] == 5 and lru["read_bytes"] == 44
    assert lru["eviction_order"] == ["hot", "burst", "hot", "burst"]
    assert (
        lru["known_transfer_ns"] == 15 and lru["unpriced_loads"] == 2 and lru["transfer_ns"] is None
    )
    assert hot["loads"] == 4 and hot["read_bytes"] == 31
    assert hot["bypasses"] == 3 and not hot["eviction_order"]
    assert hot["tenant_misses"] == {"a": 2, "b": 1}
    assert burst["loads"] == 7 and burst["read_bytes"] == 67
    assert both["feasible"] is False and both["pinned_bytes"] == 8
    for policy in large["policies"]:
        assert policy["loads"] == 2 and policy["read_bytes"] == 17
        assert policy["transfer_ns"] is None


def test_preload_is_never_free_and_known_times_sum():
    data = _example()
    data["variants"][1]["transfer_ns"] = 11
    data["requests"] = data["requests"][:2]
    lru, hot, burst, _ = replay_residency(data)["budgets"][0]["policies"]
    assert lru["transfer_ns"] == hot["transfer_ns"] == 5
    assert burst["transfer_ns"] == 21 and burst["read_bytes"] == 27
    assert hot["tenant_misses"] == {"a": 0, "b": 0}


def test_byte_lru_against_simple_reference():
    rng = random.Random(524)
    data = _example()
    sizes = {"a": 1, "b": 4, "c": 2, "d": 3}
    data["variants"] = [
        dict(data["variants"][0], id=name, tensor_bytes=size, cold_transfer_bytes=size + 1)
        for name, size in sizes.items()
    ]
    data["pin_sets"] = [["a"], ["c", "a"]]
    data["budgets_bytes"] = [0, 3, 5, 9, 10]
    ids = [rng.choice(list(sizes)) for _ in range(250)]
    data["requests"] = [dict(tenant="first", variant=name) for name in ids]
    for budget in replay_residency(data)["budgets"]:
        for policy in budget["policies"]:
            pins = policy["pins"]
            space = budget["budget_bytes"] - sum(sizes[p] for p in pins)
            if space < 0:
                assert not policy["feasible"]
                continue
            evictions, loads, queue = [], list(pins), []
            for variant in ids:
                if variant in pins:
                    continue
                if variant in queue:
                    queue.remove(variant)
                else:
                    loads.append(variant)
                if sizes[variant] <= space:
                    queue.append(variant)
                    while sum(sizes[v] for v in queue) > space:
                        evictions.append(queue.pop(0))
            assert policy["eviction_order"] == evictions
            assert policy["read_bytes"] == sum(sizes[v] + 1 for v in loads)
            assert policy["loads"] == len(loads)
            assert policy["transfer_ns"] == len(loads) * 5


@pytest.mark.parametrize(
    "field,bad",
    [
        ("pin_sets", [["missing"]]),
        ("pin_sets", [["burst", "hot"], ["hot", "burst"]]),
        ("pin_sets", [["hot", "hot"]]),
        ("pin_sets", [[]]),
        ("budgets_bytes", [4, 4]),
        ("budgets_bytes", [False]),
        ("staging_bytes", 3),
        ("variants", _example()["variants"] * 2),
        ("requests", [{"tenant": "a", "variant": "unknown"}]),
    ],
)
def test_invalid_inputs(field, bad):
    with pytest.raises(ReplayError):
        replay_residency({**_example(), field: bad})


def test_bad_transfer_is_not_unknown():
    data = _example()
    data["variants"][0]["transfer_ns"] = -1
    with pytest.raises(ReplayError):
        replay_residency(data)
