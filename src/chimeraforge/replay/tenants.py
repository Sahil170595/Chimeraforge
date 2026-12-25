"""Compare nonpreemptive weighted virtual finish admission and FIFO."""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from fractions import Fraction
import heapq
from typing import Any

from ._input import Trace, fail, fields, integer, load, name, population, receipt
from .queue import service_samples

# The LCM of possible weights bounds the size of exact finish denominators.
MAX_WEIGHT = 1024


@dataclass(frozen=True)
class _Job:
    key: str
    at: int
    service: int
    tenant: str
    deadline: int


def _schedule(
    jobs: list[_Job], weights: dict[str, int], workers: int, horizon: int, weighted: bool
) -> dict[int, int]:
    tags = dict.fromkeys(weights, Fraction(0))
    clock = Fraction(0)
    running: list[int] = []
    waiting: list[tuple[Fraction, int]] = []
    starts = {}
    i = 0
    while i < len(jobs) or waiting:
        arrival = jobs[i].at if i < len(jobs) else horizon
        now = min(arrival, running[0] if running else horizon)
        if now >= horizon:
            break
        while running and running[0] == now:
            heapq.heappop(running)
        while i < len(jobs) and jobs[i].at == now:
            job = jobs[i]
            tag = Fraction(0)
            if weighted:
                last = max(tags[job.tenant], clock)
                tag = last + Fraction(job.service, weights[job.tenant])
                tags[job.tenant] = tag
            heapq.heappush(waiting, (tag, i))
            i += 1
        while waiting and len(running) < workers:
            clock, index = heapq.heappop(waiting)
            starts[index] = now
            heapq.heappush(running, now + jobs[index].service)
    return starts


def _report(
    jobs: list[_Job], starts: dict[int, int], minimums: dict[str, int], horizon: int
) -> dict[str, Any]:
    service: Counter[str] = Counter()
    completed: Counter[str] = Counter()
    misses: Counter[str] = Counter()
    pending: Counter[str] = Counter()
    requests = []
    for i, job in enumerate(jobs):
        start = starts.get(i)
        finish = None
        if start is not None:
            service[job.tenant] += min(horizon - start, job.service)
            if start + job.service <= horizon:
                finish = start + job.service
                completed[job.tenant] += 1
        missed = (
            finish > job.deadline
            if finish is not None
            else True
            if job.deadline <= horizon
            else None
        )
        if missed is None:
            pending[job.tenant] += 1
        elif missed:
            misses[job.tenant] += 1
        requests.append(
            {
                "id": job.key,
                "tenant": job.tenant,
                "start_ms": start,
                "finish_ms": finish,
                "deadline_missed": missed,
            }
        )
    tenants = [
        {
            "id": tenant,
            "completed": completed[tenant],
            "service_ms": service[tenant],
            "deadline_misses": misses[tenant],
            "pending_deadlines": pending[tenant],
            "minimum_met": completed[tenant] >= minimum,
            "shortfall": max(0, minimum - completed[tenant]),
        }
        for tenant, minimum in minimums.items()
    ]
    return {
        "dispatch_order": [jobs[i].key for i in starts],
        "requests": requests,
        "tenants": tenants,
    }


def replay_tenants(trace: Trace) -> dict[str, Any]:
    """Compare FIFO and weighted admission up to an inclusive completion horizon."""
    data = load(trace, {"workers", "until_ms", "tenants", "requests"})
    workers = integer(data["workers"], "workers", minimum=1)
    horizon = integer(data["until_ms"], "until_ms", minimum=1)
    weights = {}
    minimums = {}
    for row in population(data["tenants"], "tenants"):
        fields(row, {"id", "weight", "min_completed"}, "tenant")
        tenant = name(row["id"], "tenant id")
        if tenant in weights:
            fail("duplicate tenant id")
        weight = integer(row["weight"], "weight", minimum=1)
        if weight > MAX_WEIGHT:
            fail(f"weight must not exceed {MAX_WEIGHT}")
        weights[tenant] = weight
        minimums[tenant] = integer(row["min_completed"], "min_completed")
    jobs = []
    for key, at, service, row in service_samples(data, {"tenant", "deadline_ms"}):
        tenant = name(row["tenant"], "tenant")
        if tenant not in weights:
            fail("undeclared tenant")
        if at >= horizon:
            fail("arrival must precede until_ms")
        deadline = integer(row["deadline_ms"], "deadline_ms", minimum=at)
        jobs.append(_Job(key, at, service, tenant, deadline))
    return {
        **receipt("tenants", data),
        "fifo": _report(jobs, _schedule(jobs, weights, workers, horizon, False), minimums, horizon),
        "weighted_fair": _report(
            jobs, _schedule(jobs, weights, workers, horizon, True), minimums, horizon
        ),
    }
