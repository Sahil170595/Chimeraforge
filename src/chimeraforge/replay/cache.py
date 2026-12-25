"""Page-capacity sweep with exact, scope-aware offline LRU replay."""

from __future__ import annotations

from collections import OrderedDict
from typing import Any

from ._input import (
    MAX_TOKENS,
    Trace,
    fail,
    fields,
    integer,
    load,
    population,
    receipt,
    scope,
    tokens,
)
from .pages import PrefixIndex

# Each candidate replays every complete page once.
MAX_CAPACITIES = 64


def _run(requests: list[list[int]], capacity: int) -> tuple[int, int, int]:
    if not capacity:
        return 0, 0, 0
    resident: OrderedDict[int, None] = OrderedDict()
    hits = evictions = full = 0
    for pages in requests:
        # A cached suffix beyond the first miss cannot supply a contiguous prefix.
        for page in pages:
            if page not in resident:
                break
            hits += 1
        else:
            full += bool(pages)
        for page in pages:
            if page in resident:
                resident.move_to_end(page)
            else:
                if len(resident) == capacity:
                    resident.popitem(last=False)
                    evictions += 1
                resident[page] = None
    return hits, evictions, full


def replay_prefix_cache(trace: Trace) -> dict[str, Any]:
    """Find the smallest tested LRU capacity minimizing recomputed prompt tokens."""
    data = load(
        trace,
        {
            "policy",
            "page_tokens",
            "bytes_per_token",
            "capacities_pages",
            "recompute_ns_per_token",
            "requests",
        },
    )
    if data["policy"] != "lru":
        fail("policy must be lru")
    width = integer(data["page_tokens"], "page_tokens", minimum=1)
    page_bytes = width * integer(data["bytes_per_token"], "bytes_per_token", minimum=1)
    sizes = population(data["capacities_pages"], "capacities_pages")
    if len(sizes) > MAX_CAPACITIES:
        fail(f"at most {MAX_CAPACITIES} capacities are allowed")
    capacities = {integer(size, "capacity") for size in sizes}
    if len(capacities) != len(sizes):
        fail("capacities must be unique")
    cost = data["recompute_ns_per_token"]
    if cost is not None:
        cost = integer(cost, "recompute_ns_per_token")

    index = PrefixIndex(width)
    total = eligible = 0
    requests = []
    for i, row in enumerate(population(data["requests"], "requests")):
        label = f"request {i}"
        fields(row, {"tokens", "namespace", "model", "adapter"}, label)
        values = tokens(row, label, MAX_TOKENS - total)
        total += len(values)
        eligible += len(values) // width
        requests.append(list(index.blocks(scope(row, label), values)))

    curve: list[dict[str, Any]] = []
    for capacity in sorted(capacities):
        hits, evictions, full = _run(requests, capacity)
        reused = hits * width
        recomputed = total - reused
        curve.append(
            {
                "capacity_pages": capacity,
                "capacity_bytes": capacity * page_bytes,
                "hit_pages": hits,
                "full_prefix_hits": full,
                "token_hit_rate": reused / total,
                "page_hit_rate": hits / eligible if eligible else None,
                "evictions": evictions,
                "recomputed_tokens": recomputed,
                "recompute_ns": recomputed * cost if cost is not None else None,
            }
        )
    best = min(curve, key=lambda row: row["recomputed_tokens"])
    return {
        **receipt("prefix-cache", data),
        "policy": data["policy"],
        "input_tokens": total,
        "eligible_pages": eligible,
        "curve": curve,
        "best_capacity_pages": best["capacity_pages"],
    }
