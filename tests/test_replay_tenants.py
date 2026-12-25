"""Independently check bounded tenant schedules with integer virtual times."""

import json
from math import lcm
from pathlib import Path
import random

import pytest

from chimeraforge.replay import ReplayError, replay_queue, replay_tenants

EXAMPLE = Path(__file__).parents[1] / "examples/replay/tenants.json"


def test_shared_arrival_validation_keeps_queue_diagnostics_indexed():
    row = dict(id="private identifier", arrival_ms=4, service_ms=2, cancel_ms=3)
    with pytest.raises(ReplayError, match="request 0 cancel_ms"):
        replay_queue(dict(workers=1, max_waiting=0, requests=[row]))


def _example():
    return json.loads(EXAMPLE.read_bytes())


def test_saturation_and_zero_service_are_visible():
    result = replay_tenants(EXAMPLE)
    fifo = result["fifo"]
    fair = result["weighted_fair"]
    assert fifo["dispatch_order"] == ["a1", "a2", "a3", "a4"]
    assert fair["dispatch_order"] == ["b1", "b2", "a1", "b3"]
    assert [r["completed"] for r in fifo["tenants"]] == [4, 0, 0]
    assert [r["completed"] for r in fair["tenants"]] == [1, 3, 0]
    assert [r["deadline_misses"] for r in fifo["tenants"]] == [0, 3, 1]
    assert [r["deadline_misses"] for r in fair["tenants"]] == [0, 0, 1]
    assert [r["minimum_met"] for r in fair["tenants"]] == [True, True, False]
    assert [r["service_ms"] for r in fair["tenants"]] == [3, 9, 0]
    assert fair["requests"][1]["deadline_missed"] is None


def test_partial_work_and_unrequested_tenant():
    data = _example()
    data["until_ms"] = 2
    data["tenants"].append(dict(id="idle", weight=1, min_completed=0))
    report = replay_tenants(data)["weighted_fair"]
    assert [r["service_ms"] for r in report["tenants"]] == [0, 2, 0, 0]
    assert report["tenants"][-1]["minimum_met"]
    assert all(r["finish_ms"] is None for r in report["requests"])


def _ticks(data, weighted):
    requests = data["requests"]
    weights = {r["id"]: r["weight"] for r in data["tenants"]}
    unit = lcm(*weights.values())
    virtual = 0
    tags = dict.fromkeys(weights, 0)
    pending = []
    starts = {}
    finishes = {}
    for now in range(data["until_ms"]):
        for i, r in enumerate(requests):
            if r["arrival_ms"] == now:
                t = r["tenant"]
                tags[t] = max(tags[t], virtual) + r["service_ms"] * unit // weights[t]
                pending.append((tags[t] if weighted else 0, i))
        pending.sort(reverse=True)
        free = data["workers"] - sum(t > now for t in finishes.values())
        for _ in range(min(len(pending), free)):
            virtual, i = pending.pop()
            starts[i] = now
            finishes[i] = now + requests[i]["service_ms"]
    expected = []
    for i, r in enumerate(requests):
        end = finishes.get(i, data["until_ms"] + 1)
        completed = end <= data["until_ms"]
        missed = (
            end > r["deadline_ms"] if completed or r["deadline_ms"] <= data["until_ms"] else None
        )
        expected.append((starts.get(i), end if completed else None, missed))
    return expected


def test_ties_late_tenants_and_busy_workers():
    rng = random.Random(190)
    for _ in range(35):
        data = _example()
        data.update(workers=rng.randint(1, 4), until_ms=65, requests=[])
        for i, at in enumerate(sorted(rng.randrange(60) for _ in range(45))):
            data["requests"].append(
                dict(
                    id=str(i),
                    tenant=rng.choice(["A", "A", "B", "C"]),
                    arrival_ms=at,
                    service_ms=rng.randint(1, 10),
                    deadline_ms=at + rng.randint(0, 30),
                )
            )
        result = replay_tenants(data)
        for key in ["fifo", "weighted_fair"]:
            assert [
                (r["start_ms"], r["finish_ms"], r["deadline_missed"])
                for r in result[key]["requests"]
            ] == _ticks(data, key == "weighted_fair")


@pytest.mark.parametrize(
    "key,bad",
    [
        ("workers", False),
        ("until_ms", 0),
        ("tenants", _example()["tenants"] * 2),
        ("requests", _example()["requests"] * 2),
        ("requests", []),
    ],
)
def test_reject_config(key, bad):
    with pytest.raises(ReplayError):
        replay_tenants({**_example(), key: bad})


@pytest.mark.parametrize("key,bad", [("weight", 0), ("weight", 1025), ("min_completed", False)])
def test_reject_tenant(key, bad):
    data = _example()
    data["tenants"][0][key] = bad
    with pytest.raises(ReplayError):
        replay_tenants(data)


@pytest.mark.parametrize(
    "key,bad", [("tenant", "unknown"), ("arrival_ms", 12), ("deadline_ms", -1), ("service_ms", 0)]
)
def test_reject_request(key, bad):
    data = _example()
    data["requests"][-1][key] = bad
    with pytest.raises(ReplayError):
        replay_tenants(data)
