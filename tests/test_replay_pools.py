"""Compare mixed-rank pool admission with an allocator rebuilding occupancy."""

import json
from pathlib import Path
import random

import pytest

from chimeraforge.replay import ReplayError, replay_pools

EXAMPLE = Path(__file__).resolve().parents[1] / "examples/replay/pools.json"


def _example():
    return json.loads(EXAMPLE.read_bytes())


def test_exact_fit_and_external_fragmentation():
    result = replay_pools(EXAMPLE)
    assert result["reserved_bytes"] == 3 * 32 + 256
    assert result["admitted"] == 3 and result["rejected"] == 1 and result["aborted"] == 1
    events = result["timeline"]
    assert [row["kv_pages"] for row in events] == [2, 2, 2, 3, 3, 3, 1, 2, 0, 0]
    assert events[0]["slot"] == 0 and events[0]["adapter_waste_bytes"] == 0
    assert events[1]["id"] == "B" and events[1]["reason"] == "adapter_fragmentation"
    assert events[1]["free_adapter_bytes"] == 128
    assert events[3]["slot"] == 1 and events[4]["slot"] == 1
    assert events[5]["status"] == "aborted" and events[5]["reason"] == "kv_capacity"
    assert events[6]["adapter_waste_bytes"] == 32 and events[6]["free_adapter_bytes"] == 192
    assert events[7]["kv_waste_bytes"] == 16
    assert events[-1]["free_adapter_bytes"] == 256 and events[-1]["status"] == "skipped"


def test_rank_and_capacity_are_separate_from_bytes():
    data = _example()
    data["adapter_slots"] = [{"max_rank": 4, "bytes": 128}]
    rows = replay_pools(data)["timeline"]
    assert rows[0]["reason"] == "adapter_fragmentation"
    data["adapter_slots"][0]["bytes"] = 127
    assert replay_pools(data)["timeline"][0]["reason"] == "adapter_capacity"


def test_atomic_start_rollback_and_id_reuse():
    data = _example()
    a = data["events"][0]
    data["events"] = [dict(a, tokens=[1] * 7), {"op": "release", "at_ms": 0, "id": "A"}, a]
    rows = replay_pools(data)["timeline"]
    assert rows[0]["reason"] == "kv_capacity" and rows[0]["free_adapter_bytes"] == 256
    assert rows[1]["status"] == "skipped" and rows[2]["status"] == "accepted"


def test_slow_reference():
    rng = random.Random(292)
    data = _example()
    pool = data["adapter_slots"]
    adapters = {row["adapter"]: row for row in data["adapters"]}
    events, expected = [], []
    active = {}
    for i in range(350):
        if active and rng.random() < 0.34:
            key = rng.choice(list(active))
            del active[key]
            events.append({"op": "release", "at_ms": i, "id": key})
            reason = None
        else:
            adapter = rng.choice([*adapters, None])
            tokens = [rng.randrange(2) for _ in range(rng.randint(1, 4))]
            event = dict(data["events"][0], id=str(i), at_ms=i, tokens=tokens, adapter=adapter)
            events.append(event)
            assigned = {row["adapter"]: idx for row, idx in active.values()}
            reason = slot = None
            if adapter is not None:
                if adapter in assigned:
                    slot = assigned[adapter]
                else:
                    spec = adapters[adapter]
                    free = [
                        (s["bytes"], s["max_rank"], j)
                        for j, s in enumerate(pool)
                        if j not in assigned.values()
                    ]
                    choices = [
                        s for s in free if s[0] >= spec["tensor_bytes"] and s[1] >= spec["rank"]
                    ]
                    if choices:
                        slot = min(choices)[2]
                    else:
                        reason = (
                            "adapter_capacity"
                            if sum(s[0] for s in free) < spec["tensor_bytes"]
                            else "adapter_fragmentation"
                        )
            if not reason:
                active[str(i)] = event, slot
                if _pages(active) > data["kv_pages"]:
                    del active[str(i)]
                    reason = "kv_capacity"
        used = {idx for _, idx in active.values() if idx is not None}
        expected.append(
            (reason, _pages(active), sum(s["bytes"] for j, s in enumerate(pool) if j not in used))
        )
    data["events"] = events
    rows = replay_pools(data)["timeline"]
    assert [(row["reason"], row["kv_pages"], row["free_adapter_bytes"]) for row in rows] == expected


def _pages(active):
    prefixes = set()
    tails = 0
    for event, _ in active.values():
        tokens = event["tokens"]
        for end in range(2, len(tokens) + 1, 2):
            prefixes.add((event["adapter"], tuple(tokens[:end])))
        tails += len(tokens) % 2
    return len(prefixes) + tails


@pytest.mark.parametrize(
    "field,bad",
    [
        ("adapter_slots", []),
        ("slot_policy", "first_fit"),
        ("kv_pages", True),
        ("adapters", _example()["adapters"][:-1]),
        ("adapters", _example()["adapters"] * 2),
        ("adapter_slots", [{"bytes": 128, "max_rank": 0}]),
    ],
)
def test_bad_input(field, bad):
    with pytest.raises(ReplayError):
        replay_pools({**_example(), field: bad})
