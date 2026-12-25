"""Check prefix caching against a list of complete token prefixes."""

import json
from pathlib import Path
import random

import pytest

from chimeraforge.replay import ReplayError, replay_prefix_cache

EXAMPLE = Path(__file__).resolve().parents[1] / "examples/replay/prefix-cache.json"


def _example():
    return json.loads(EXAMPLE.read_bytes())


def _naive(requests, width, capacity):
    cache = []
    hits = evictions = served = 0
    for row in requests:
        keys = [
            (row["model"], row["adapter"], row["namespace"], row["tokens"][:end])
            for end in range(width, len(row["tokens"]) + 1, width)
        ]
        for key in keys:
            if key not in cache:
                break
            hits += 1
        else:
            served += bool(keys)
        for key in keys:
            if not capacity:
                continue
            if key in cache:
                cache.remove(key)
            elif len(cache) == capacity:
                cache.pop(0)
                evictions += 1
            cache.append(key)
    return hits, evictions, served


def test_cold_eviction_exact_fit_and_plateau():
    report = replay_prefix_cache(EXAMPLE)
    assert report["input_tokens"] == 19 and report["eligible_pages"] == 8
    assert report["best_capacity_pages"] == 3
    assert [row["hit_pages"] for row in report["curve"]] == [0, 0, 4, 5, 5]
    assert [row["recomputed_tokens"] for row in report["curve"]] == [19, 19, 11, 9, 9]
    assert [row["evictions"] for row in report["curve"]] == [0, 7, 2, 0, 0]
    for row in report["curve"]:
        assert row["recompute_ns"] == 7 * row["recomputed_tokens"]
        assert row["capacity_bytes"] == 32 * row["capacity_pages"]
        assert row["token_hit_rate"] == row["hit_pages"] * 2 / 19
        assert row["page_hit_rate"] == row["hit_pages"] / 8


def test_expired_parent_invalidates_resident_suffix():
    data = _example()
    data.update(capacities_pages=[2, 1], requests=data["requests"][:2])
    report = replay_prefix_cache(data)
    assert [row["hit_pages"] for row in report["curve"]] == [0, 2]
    assert [row["full_prefix_hits"] for row in report["curve"]] == [0, 1]


def test_only_partial_pages_and_unpriced_work():
    data = _example()
    data.update(page_tokens=6, recompute_ns_per_token=None)
    report = replay_prefix_cache(data)
    assert report["best_capacity_pages"] == 0
    for row in report["curve"]:
        assert row["page_hit_rate"] is None and row["recompute_ns"] is None
        assert row["recomputed_tokens"] == 19 and not row["full_prefix_hits"]


def test_against_naive_lru():
    rng = random.Random(9413)
    requests = [
        {
            "model": rng.choice(["a", "b"]),
            "namespace": rng.choice(["shared", "private"]),
            "adapter": rng.choice(["a", None]),
            "tokens": [rng.randrange(2) for _ in range(rng.randint(1, 10))],
        }
        for _ in range(450)
    ]
    for width in range(1, 5):
        data = _example()
        capacities = [0, 2, 5, 10, 50]
        data.update(page_tokens=width, requests=requests, capacities_pages=capacities)
        report = replay_prefix_cache(data)
        for size, row in zip(capacities, report["curve"]):
            assert (row["hit_pages"], row["evictions"], row["full_prefix_hits"]) == _naive(
                requests, width, size
            )


@pytest.mark.parametrize(
    "key,bad",
    [
        ("requests", []),
        ("policy", "lfu"),
        ("capacities_pages", []),
        ("capacities_pages", [True]),
        ("capacities_pages", [1, 1]),
        ("capacities_pages", list(range(65))),
        ("capacities_pages", [-1]),
        ("recompute_ns_per_token", -1),
        ("recompute_ns_per_token", 0.5),
        ("page_tokens", False),
        ("bytes_per_token", 0),
        ("other", None),
    ],
)
def test_invalid_trace(key, bad):
    with pytest.raises(ReplayError):
        replay_prefix_cache({**_example(), key: bad})
