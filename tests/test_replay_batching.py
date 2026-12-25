"""Cross-check continuous batching with an independent per-token scheduler."""

import json
from pathlib import Path
import random

import pytest

from chimeraforge.replay import ReplayError, replay_batching

EXAMPLE = Path(__file__).parents[1] / "examples/replay/batching.json"


def _example():
    return json.loads(EXAMPLE.read_bytes())


def test_ttft_includes_arrivals_during_an_iteration():
    result = replay_batching(EXAMPLE)
    assert [row["ttft_ms"] for row in result["fcfs"]["requests"]] == [18, 18, 17]
    assert [row["ttft_ms"] for row in result["chunked_prefill"]["requests"]] == [20, 9, 16]
    assert [row["finish_ms"] for row in result["chunked_prefill"]["requests"]] == [24, 17, 17]
    assert result["fcfs"]["steps"][1]["decode_tokens"] == 0


def _reference(data, chunked):
    # Each request is ranked by the last boundary at which it joined a phase.
    rows = data["requests"]
    left = [row["prompt_tokens"] for row in rows]
    out = [row["output_tokens"] for row in rows]
    arrivals = [row["arrival_ms"] for row in rows]
    rank = [(at, 1, i) for i, at in enumerate(arrivals)]
    first, finish, steps = {}, {}, []
    now = 0
    while any(out):
        now = max(now, min(arrivals[i] for i, count in enumerate(out) if count))
        selected = [i for i, count in enumerate(out) if count and arrivals[i] <= now]
        selected.sort(key=lambda i: (bool(left[i]) == chunked, rank[i]))
        p = d = 0
        allocation = []
        for i in selected:
            if p + d == data["token_budget"]:
                break
            n = 0
            if left[i]:
                while (
                    left[i]
                    and p + d < data["token_budget"]
                    and (not chunked or n < data["chunk_tokens"])
                ):
                    n += 1
                    p += 1
                    left[i] -= 1
                allocation.append((i, "prefill", n))
            else:
                d += 1
                allocation.append((i, "decode", 1))
        now += 1 + 2 * p + d
        for j, (i, phase, _) in enumerate(allocation):
            if not left[i]:
                first.setdefault(i, now - arrivals[i])
                out[i] -= 1
                if not out[i]:
                    finish[i] = now
                rank[i] = (now, int(phase == "prefill"), j)
            elif chunked:
                rank[i] = (now, 0, j)
        # New arrivals are behind prompts already rotated back before this boundary.
        for i, at in enumerate(arrivals):
            if at > now - (1 + 2 * p + d) and at <= now:
                rank[i] = (now, 1, i)
        steps.append((now, p, d, allocation))
    return steps, [(first[i], finish[i]) for i in range(len(rows))]


def test_mixed_lengths_and_nonuniform_arrivals():
    rng = random.Random(412)
    for _ in range(55):
        budget = rng.randint(1, 6)
        data = {
            "token_budget": budget,
            "chunk_tokens": rng.randint(1, budget),
            "service_curve": [
                dict(prefill_tokens=p, decode_tokens=d, duration_ms=1 + 2 * p + d)
                for p in range(budget + 1)
                for d in range(budget + 1 - p)
                if p + d
            ],
            "requests": [
                dict(
                    id=str(i),
                    arrival_ms=at,
                    prompt_tokens=rng.randint(1, 12),
                    output_tokens=rng.randint(1, 9),
                )
                for i, at in enumerate(sorted(rng.randrange(120) for _ in range(18)))
            ],
        }
        result = replay_batching(data)
        for policy in ["fcfs", "chunked_prefill"]:
            inputs = result[policy]
            expected, times = _reference(data, policy == "chunked_prefill")
            assert [
                (
                    r["end_ms"],
                    r["prefill_tokens"],
                    r["decode_tokens"],
                    [(int(a["id"]), a["phase"], a["tokens"]) for a in r["allocations"]],
                )
                for r in inputs["steps"]
            ] == expected
            assert [(r["ttft_ms"], r["finish_ms"]) for r in inputs["requests"]] == times


@pytest.mark.parametrize(
    "key,bad",
    [
        ("service_curve", _example()["service_curve"][:-1]),
        ("service_curve", _example()["service_curve"] * 2),
        ("service_curve", [dict(prefill_tokens=0, decode_tokens=0, duration_ms=2)]),
        ("token_budget", True),
        ("chunk_tokens", 0),
        ("chunk_tokens", 5),
        ("requests", _example()["requests"][:1] * 2),
        ("requests", _example()["requests"][::-1]),
    ],
)
def test_invalid_trace_or_unmeasured_shape(key, bad):
    with pytest.raises(ReplayError):
        replay_batching({**_example(), key: bad})


def test_work_limit_precedes_simulation():
    data = _example()
    data["requests"][0]["output_tokens"] = 2**63 - 1
    with pytest.raises(ReplayError, match="100000"):
        replay_batching(data)


def test_new_prompt_can_delay_an_older_decode_only_under_prefill_priority():
    data = _example()
    data.update(token_budget=1, chunk_tokens=1, service_curve=data["service_curve"][2::2])
    data["requests"] = [
        dict(id="a", arrival_ms=0, prompt_tokens=1, output_tokens=2),
        dict(id="b", arrival_ms=1, prompt_tokens=1, output_tokens=1),
    ]
    result = replay_batching(data)
    assert [row["finish_ms"] for row in result["fcfs"]["requests"]] == [8, 6]
    assert [row["finish_ms"] for row in result["chunked_prefill"]["requests"]] == [5, 8]
