"""Reference-counted live KV pages, separate from persistent cache residency."""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass, field
from typing import Any, Iterator

from ._input import (
    MAX_TOKENS,
    Trace,
    Scope,
    fail,
    fields,
    integer,
    load,
    name,
    population,
    receipt,
    scope,
    tokens,
)


class PrefixIndex:
    """Intern each full page by exact parent and block, avoiding cumulative prefix copies."""

    def __init__(self, width: int):
        self.width = width
        self._ids: dict[tuple[Scope | int, tuple[int, ...]], int] = {}

    def blocks(
        self, identity: Scope, values: list[int], parent: int | None = None
    ) -> Iterator[int]:
        for start in range(0, len(values) - self.width + 1, self.width):
            key = (
                identity if parent is None else parent,
                tuple(values[start : start + self.width]),
            )
            parent = self._ids.setdefault(key, len(self._ids))
            yield parent


@dataclass
class _Request:
    identity: Scope
    blocks: list[int] = field(default_factory=list)
    tail: list[int] = field(default_factory=list)

    @property
    def pages(self) -> int:
        return len(self.blocks) + bool(self.tail)


class LivePages:
    """Account for full prefix pages once and partially written pages per active request."""

    def __init__(self, width: int):
        self.index = PrefixIndex(width)
        self._refs: Counter[int] = Counter()
        self._active: dict[str, _Request] = {}
        self._tails = 0
        self._tail_tokens = 0
        self.private_pages = 0

    @property
    def unused_tokens(self) -> int:
        return self._tails * self.index.width - self._tail_tokens

    @property
    def pages(self) -> int:
        return len(self._refs) + self._tails

    def start(self, request: str, identity: Scope, values: list[int]) -> None:
        self._active[request] = _Request(identity)
        self.append(request, values)

    def append(self, request: str, values: list[int]) -> None:
        current = self._active[request]
        self.private_pages -= current.pages
        self._tails -= bool(current.tail)
        self._tail_tokens -= len(current.tail)
        current.tail.extend(values)
        parent = current.blocks[-1] if current.blocks else None
        for key in self.index.blocks(current.identity, current.tail, parent):
            current.blocks.append(key)
            self._refs[key] += 1
        complete = len(current.tail) // self.index.width
        if complete:
            del current.tail[: complete * self.index.width]
        self.private_pages += current.pages
        self._tails += bool(current.tail)
        self._tail_tokens += len(current.tail)

    def release(self, request: str) -> None:
        current = self._active.pop(request)
        self.private_pages -= current.pages
        self._tails -= bool(current.tail)
        self._tail_tokens -= len(current.tail)
        for key in current.blocks:
            self._refs[key] -= 1
            if not self._refs[key]:
                del self._refs[key]


@dataclass(frozen=True)
class PageEvent:
    at_ms: int
    op: str
    request: str
    identity: Scope
    values: list[int]


def page_events(data: dict[str, Any]) -> Iterator[PageEvent]:
    """Check event order and lifetimes independently of simulation admission policy."""
    previous = 0
    remaining = MAX_TOKENS
    active: dict[str, Scope] = {}
    common = {"at_ms", "id", "op"}
    for i, row in enumerate(population(data["events"])):
        label = f"event {i}"
        op = row.get("op") if type(row) is dict else None
        if op == "start":
            fields(row, common | {"namespace", "model", "adapter", "tokens"}, label)
        elif op == "append":
            fields(row, common | {"tokens"}, label)
        elif op == "release":
            fields(row, common, label)
        else:
            fail(f"{label} op must be start, append or release")
        at_ms = integer(row["at_ms"], f"{label} at_ms", minimum=previous)
        previous = at_ms
        request = name(row["id"], f"{label} id")
        if op == "start":
            if request in active:
                fail(f"{label} starts an active request")
            active[request] = scope(row, label)
        elif request not in active:
            fail(f"{label} references an inactive request")
        identity = active[request]
        if op == "release":
            del active[request]
            values = []
        else:
            values = tokens(row, label, remaining)
            remaining -= len(values)
        yield PageEvent(at_ms, op, request, identity, values)


def replay_prefix_pages(trace: Trace) -> dict[str, Any]:
    """Calculate live KV pages after every operation, with no idle-page retention."""
    data = load(trace, {"page_tokens", "bytes_per_token", "events"})
    width = integer(data["page_tokens"], "page_tokens", minimum=1)
    page_bytes = width * integer(data["bytes_per_token"], "bytes_per_token", minimum=1)
    live = LivePages(width)
    timeline = []
    peak = private_peak = peak_event = 0
    for i, event in enumerate(page_events(data)):
        if event.op == "start":
            live.start(event.request, event.identity, event.values)
        elif event.op == "append":
            live.append(event.request, event.values)
        else:
            live.release(event.request)
        if live.pages > peak:
            peak, peak_event = live.pages, i
        private_peak = max(private_peak, live.private_pages)
        timeline.append(
            {
                "id": event.request,
                "at_ms": event.at_ms,
                "op": event.op,
                "pages": live.pages,
                "saved_pages": live.private_pages - live.pages,
                "bytes": live.pages * page_bytes,
            }
        )
    return {
        **receipt("prefix-pages", data),
        "page_bytes": page_bytes,
        "peak_pages": peak,
        "peak_bytes": peak * page_bytes,
        "peak_event": peak_event,
        "peak_private_bytes": private_peak * page_bytes,
        "final_pages": live.pages,
        "timeline": timeline,
    }
