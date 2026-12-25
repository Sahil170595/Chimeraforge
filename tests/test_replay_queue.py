"""Cross-check FCFS event transitions against a millisecond reference."""

import json
from pathlib import Path
import random

import pytest

from chimeraforge.replay import ReplayError, replay_queue

EXAMPLE = Path(__file__).resolve().parents[1] / "examples/replay/queue.json"


def _example():
    return json.loads(EXAMPLE.read_bytes())


def test_two_workers_queued_cancel_busy_cancel_and_idle_period():
    result = replay_queue(EXAMPLE)
    assert result["completed"] == 5 and result["rejected"] == 1 and result["cancelled"] == 2
    assert result["peak_waiting"] == 2
    assert [(row["at_ms"], row["id"], row["event"]) for row in result["timeline"]] == [
        (0, "A", "start"),
        (0, "B", "start"),
        (0, "E", "reject"),
        (2, "C", "cancel"),
        (3, "B", "finish"),
        (3, "D", "start"),
        (5, "A", "finish"),
        (5, "F", "start"),
        (6, "F", "cancel"),
        (6, "G", "start"),
        (7, "D", "finish"),
        (8, "G", "finish"),
        (12, "H", "start"),
        (15, "H", "finish"),
    ]
    rows = result["requests"]
    assert [row["wait_ms"] for row in rows] == [0, 0, 2, 3, None, 3, 3, 0]
    assert [row["latency_ms"] for row in rows] == [5, 3, None, 7, None, None, 5, 3]
    assert rows[2]["start_ms"] is None and rows[5]["finish_ms"] is None
    assert rows[5]["end_ms"] == 6


def test_equal_time_finish_wins_and_cancel_precedes_dispatch():
    data = _example()
    a = data["requests"][0]
    data.update(
        workers=1,
        requests=[
            dict(a, cancel_ms=5),
            dict(a, id="B", cancel_ms=5),
            dict(a, id="C"),
            dict(a, id="D", arrival_ms=5, cancel_ms=5),
            dict(a, id="E", arrival_ms=5),
        ],
    )
    rows = replay_queue(data)["requests"]
    assert [row["start_ms"] for row in rows] == [0, None, 5, None, 10]
    assert [row["status"] for row in rows] == [
        "completed",
        "cancelled",
        "completed",
        "cancelled",
        "completed",
    ]


def test_no_queue_and_sparse_clock():
    data = _example()
    data.update(workers=1, max_waiting=0)
    data["requests"][-1]["arrival_ms"] = 10**15
    report = replay_queue(data)
    assert report["peak_waiting"] == 0 and report["rejected"] == 6
    assert report["requests"][-1]["finish_ms"] == 10**15 + 3


def _reference(data):
    rows = data["requests"]
    busy, waiting, starts, outcomes = {}, [], {}, {}

    def dispatch(index):
        starts[index] = tick
        busy[index] = tick + rows[index]["service_ms"]

    def finish(index, status):
        outcomes[index] = (status, starts.get(index), tick)

    for tick in range(max(r["arrival_ms"] for r in rows) + sum(r["service_ms"] for r in rows) + 1):
        for i in list(busy):
            if busy[i] == tick:
                del busy[i]
                finish(i, "completed")
            elif rows[i]["cancel_ms"] == tick:
                del busy[i]
                finish(i, "cancelled")
        for i in list(waiting):
            if rows[i]["cancel_ms"] == tick:
                waiting.remove(i)
                finish(i, "cancelled")
        while waiting and len(busy) < data["workers"]:
            dispatch(waiting.pop(0))
        for i, row in enumerate(rows):
            if row["arrival_ms"] != tick:
                continue
            if row["cancel_ms"] == tick:
                finish(i, "cancelled")
            elif len(busy) < data["workers"]:
                dispatch(i)
            elif len(waiting) < data["max_waiting"]:
                waiting.append(i)
            else:
                finish(i, "rejected")
        if len(outcomes) == len(rows):
            break
    return [outcomes[i] for i in range(len(rows))]


def test_every_start_and_terminal_time_against_independent_reference():
    rng = random.Random(930)
    for _ in range(60):
        requests = []
        for i in range(45):
            arrival = rng.randrange(40)
            requests.append(
                dict(
                    id=str(i),
                    arrival_ms=arrival,
                    service_ms=rng.randint(1, 9),
                    cancel_ms=None if rng.random() < 0.45 else arrival + rng.randrange(13),
                )
            )
        data = dict(
            workers=rng.randint(1, 6),
            max_waiting=rng.randrange(7),
            requests=sorted(requests, key=lambda r: r["arrival_ms"]),
        )
        actual = replay_queue(data)["requests"]
        assert [(r["status"], r["start_ms"], r["end_ms"]) for r in actual] == _reference(data)


@pytest.mark.parametrize(
    "field,bad",
    [
        ("workers", True),
        ("workers", 0),
        ("max_waiting", -1),
        ("requests", []),
        ("extra", False),
        ("requests", _example()["requests"][::-1]),
        ("requests", _example()["requests"][:1] * 2),
    ],
)
def test_invalid_config(field, bad):
    with pytest.raises(ReplayError):
        replay_queue({**_example(), field: bad})


@pytest.mark.parametrize(
    "field,bad",
    [("service_ms", 0), ("arrival_ms", 1.5), ("cancel_ms", False), ("cancel_ms", 7), ("id", "")],
)
def test_invalid_row(field, bad):
    data = _example()
    data["requests"][-1][field] = bad
    with pytest.raises(ReplayError):
        replay_queue(data)
