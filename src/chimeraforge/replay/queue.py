"""Discrete-event first-come, first-served baseline with finite waiting space."""

from __future__ import annotations

from collections import Counter, OrderedDict
from dataclasses import dataclass
import heapq
from typing import Any, Iterator

from ._input import Trace, fail, fields, integer, load, name, population, receipt


@dataclass
class _Request:
    key: str
    arrival: int
    service: int
    cancel: int | None
    start: int | None = None
    end: int | None = None
    status: str = "pending"

    def report(self) -> dict[str, Any]:
        waited_until = self.start if self.start is not None else self.end
        finish = self.end if self.status == "completed" else None
        return {
            "id": self.key,
            "status": self.status,
            "arrival_ms": self.arrival,
            "start_ms": self.start,
            "end_ms": self.end,
            "finish_ms": finish,
            "wait_ms": None
            if self.status == "rejected" or waited_until is None
            else waited_until - self.arrival,
            "latency_ms": None if finish is None else finish - self.arrival,
        }


def service_samples(
    data: dict[str, Any], extra: set[str]
) -> Iterator[tuple[str, int, int, dict[str, Any]]]:
    """Check shared arrival order, request identity and service samples."""
    seen: set[str] = set()
    previous = 0
    for i, row in enumerate(population(data["requests"], "requests")):
        label = f"request {i}"
        fields(row, {"id", "arrival_ms", "service_ms"} | extra, label)
        key = name(row["id"], f"{label} id")
        if key in seen:
            fail(f"{label} duplicates a request id")
        seen.add(key)
        at = integer(row["arrival_ms"], f"{label} arrival_ms", minimum=previous)
        previous = at
        service = integer(row["service_ms"], f"{label} service_ms", minimum=1)
        yield key, at, service, row


def _arrivals(data: dict[str, Any]) -> Iterator[_Request]:
    for i, (key, at, service, row) in enumerate(service_samples(data, {"cancel_ms"})):
        cancel = row["cancel_ms"]
        yield _Request(
            key,
            at,
            service,
            None if cancel is None else integer(cancel, f"request {i} cancel_ms", minimum=at),
        )


class _Queue:
    def __init__(self, workers: int, capacity: int):
        self.workers = workers
        self.capacity = capacity
        self.busy = self.peak_waiting = 0
        self.waiting: OrderedDict[int, None] = OrderedDict()
        # Finish sorts before cancellation, then trace order breaks remaining ties.
        self.departures: list[tuple[int, bool, int]] = []
        self.timeline: list[dict[str, Any]] = []
        self.requests: list[_Request] = []

    def _start(self, i: int, at: int) -> None:
        request = self.requests[i]
        request.start = at
        self.busy += 1
        self.timeline.append({"id": request.key, "at_ms": at, "event": "start"})
        heapq.heappush(self.departures, (at + request.service, False, i))

    def _end(self, i: int, at: int, status: str, event: str) -> None:
        request = self.requests[i]
        request.end = at
        request.status = status
        self.timeline.append({"id": request.key, "at_ms": at, "event": event})

    def advance(self, through: int | None) -> None:
        while self.departures and (through is None or self.departures[0][0] <= through):
            now = self.departures[0][0]
            while self.departures and self.departures[0][0] == now:
                _, cancel, i = heapq.heappop(self.departures)
                request = self.requests[i]
                if request.end is not None:
                    continue  # Stale cancellation after completion, or vice versa.
                if request.start is None:
                    del self.waiting[i]
                else:
                    self.busy -= 1
                if cancel:
                    self._end(i, now, "cancelled", "cancel")
                else:
                    self._end(i, now, "completed", "finish")
            while self.waiting and self.busy < self.workers:
                i, _ = self.waiting.popitem(last=False)
                self._start(i, now)

    def arrive(self, request: _Request) -> None:
        at = request.arrival
        self.advance(at)
        i = len(self.requests)
        self.requests.append(request)
        if request.cancel == at:
            self._end(i, at, "cancelled", "cancel")
            return
        if self.busy < self.workers:
            self._start(i, at)
        elif len(self.waiting) < self.capacity:
            self.waiting[i] = None
            self.peak_waiting = max(self.peak_waiting, len(self.waiting))
        else:
            self._end(i, at, "rejected", "reject")
            return
        if request.cancel is not None:
            heapq.heappush(self.departures, (request.cancel, True, i))


def replay_queue(trace: Trace) -> dict[str, Any]:
    """Run a deterministic FCFS trace with the supplied service samples."""
    data = load(trace, {"workers", "max_waiting", "requests"})
    workers = integer(data["workers"], "workers", minimum=1)
    queue = _Queue(workers, integer(data["max_waiting"], "max_waiting"))
    for request in _arrivals(data):
        queue.arrive(request)
    queue.advance(None)
    counts = Counter(request.status for request in queue.requests)
    return {
        **receipt("queue", data),
        "workers": workers,
        "completed": counts["completed"],
        "cancelled": counts["cancelled"],
        "rejected": counts["rejected"],
        "peak_waiting": queue.peak_waiting,
        "requests": [request.report() for request in queue.requests],
        "timeline": queue.timeline,
    }
