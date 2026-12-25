"""Joint admission against fixed KV pages and reusable LoRA slots."""

from __future__ import annotations

from collections import Counter
from typing import Any

from ._input import Scope, Trace, fail, fields, integer, load, name, population, receipt
from .pages import LivePages, page_events

# Bound the linear scan for a free slot even when every arrival is a miss.
MAX_SLOT_PROBES = 16_000_000


class _Slots:
    def __init__(self, data: dict[str, Any]):
        self._specs: dict[tuple[str, str], tuple[int, int]] = {}
        for row in population(data["adapters"], "adapters"):
            fields(row, {"model", "adapter", "rank", "tensor_bytes"}, "adapter")
            key = name(row["model"], "model"), name(row["adapter"], "adapter")
            if key in self._specs:
                fail("duplicate adapter for this model")
            self._specs[key] = (
                integer(row["rank"], "rank", minimum=1),
                integer(row["tensor_bytes"], "tensor_bytes", minimum=1),
            )
        slots = []
        for index, row in enumerate(population(data["adapter_slots"], "adapter_slots")):
            fields(row, {"max_rank", "bytes"}, "slot")
            slots.append(
                (
                    integer(row["bytes"], "bytes", minimum=1),
                    integer(row["max_rank"], "max_rank", minimum=1),
                    index,
                )
            )
        self._order = sorted(slots)
        self._sizes = [size for size, _, _ in slots]
        self._probes = 0
        self._assigned: dict[tuple[str, str], int] = {}
        self._refs: Counter[int] = Counter()
        self.free = sum(self._sizes)
        self.waste = 0

    def acquire(self, identity: Scope) -> tuple[int | None, str | None]:
        _, model, adapter = identity
        if adapter is None:
            return None, None
        key = model, adapter
        if key not in self._specs:
            fail("request uses an undeclared model and adapter pair")
        if key in self._assigned:
            index = self._assigned[key]
            self._refs[index] += 1
            return index, None
        rank, size = self._specs[key]
        if self.free < size:
            return None, "adapter_capacity"
        for capacity, limit, index in self._order:
            self._probes += 1
            if self._probes > MAX_SLOT_PROBES:
                fail(f"trace exceeds {MAX_SLOT_PROBES} slot probes")
            if self._refs[index] or capacity < size or limit < rank:
                continue
            self._assigned[key] = index
            self._refs[index] = 1
            self.free -= capacity
            self.waste += capacity - size
            return index, None
        return None, "adapter_fragmentation"

    def release(self, identity: Scope) -> None:
        _, model, adapter = identity
        if adapter is None:
            return
        key = model, adapter
        index = self._assigned[key]
        self._refs[index] -= 1
        if not self._refs[index]:
            del self._assigned[key]
            self.free += self._sizes[index]
            self.waste -= self._sizes[index] - self._specs[key][1]


def replay_pools(trace: Trace) -> dict[str, Any]:
    """Replay atomic admission, aborting a request if its KV growth no longer fits."""
    data = load(
        trace,
        {
            "page_tokens",
            "bytes_per_token",
            "kv_pages",
            "slot_policy",
            "adapter_slots",
            "adapters",
            "events",
        },
    )
    if data["slot_policy"] != "best_fit":
        fail("slot_policy must be best_fit")
    width = integer(data["page_tokens"], "page_tokens", minimum=1)
    unit = integer(data["bytes_per_token"], "bytes_per_token", minimum=1)
    limit = integer(data["kv_pages"], "kv_pages", minimum=1)
    live = LivePages(width)
    slots = _Slots(data)
    reserved = width * unit * limit + slots.free
    assignments: dict[str, int | None] = {}
    timeline = []
    admitted = rejected = aborted = peak = 0
    for event in page_events(data):
        request = event.request
        slot = assignments.get(request)
        reason = None
        if event.op == "start":
            slot, reason = slots.acquire(event.identity)
            if reason is None:
                live.start(request, event.identity, event.values)
                if live.pages > limit:
                    live.release(request)
                    slots.release(event.identity)
                    reason, slot = "kv_capacity", None
            if reason is None:
                status = "accepted"
                admitted += 1
                assignments[request] = slot
            else:
                rejected += 1
                status = "rejected"
        elif request not in assignments:
            status = "skipped"
        elif event.op == "release":
            live.release(request)
            slots.release(event.identity)
            del assignments[request]
            status = "released"
        else:
            live.append(request, event.values)
            status = "accepted"
            if live.pages > limit:
                live.release(request)
                slots.release(event.identity)
                del assignments[request]
                aborted += 1
                reason, status = "kv_capacity", "aborted"
        peak = max(peak, live.pages)
        timeline.append(
            {
                "id": request,
                "op": event.op,
                "at_ms": event.at_ms,
                "slot": slot,
                "status": status,
                "reason": reason,
                "kv_pages": live.pages,
                "kv_waste_bytes": live.unused_tokens * unit,
                "adapter_waste_bytes": slots.waste,
                "free_adapter_bytes": slots.free,
            }
        )
    return {
        **receipt("pools", data),
        "reserved_bytes": reserved,
        "peak_kv_pages": peak,
        "admitted": admitted,
        "rejected": rejected,
        "aborted": aborted,
        "timeline": timeline,
    }
