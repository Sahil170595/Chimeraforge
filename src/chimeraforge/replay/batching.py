"""Continuous batching from exact, user-supplied iteration service times."""

from __future__ import annotations

from collections import deque
from dataclasses import dataclass
from typing import Any

from ._input import MAX_EVENTS, Trace, fail, fields, integer, load, name, population, receipt


@dataclass(frozen=True)
class _Prompt:
    key: str
    arrival: int
    prompt: int
    output: int


def _requests(data: dict[str, Any]) -> list[_Prompt]:
    seen: set[str] = set()
    requests = []
    previous = work = 0
    for i, row in enumerate(population(data["requests"], "requests")):
        fields(row, {"id", "arrival_ms", "prompt_tokens", "output_tokens"}, f"request {i}")
        key = name(row["id"], "id")
        if key in seen:
            fail("duplicate request id")
        seen.add(key)
        previous = integer(row["arrival_ms"], "arrival_ms", minimum=previous)
        prompt = integer(row["prompt_tokens"], "prompt_tokens", minimum=1)
        output = integer(row["output_tokens"], "output_tokens", minimum=1)
        # One token may occupy a whole step. Bound both policies' histories.
        work += prompt + output - 1
        if work > MAX_EVENTS:
            fail(f"at most {MAX_EVENTS} prefill and decode tokens per policy")
        requests.append(_Prompt(key, previous, prompt, output))
    return requests


def _curve(data: dict[str, Any], budget: int) -> dict[tuple[int, int], int]:
    curve = {}
    for row in population(data["service_curve"], "service_curve"):
        fields(row, {"prefill_tokens", "decode_tokens", "duration_ms"}, "service sample")
        key = (
            integer(row["prefill_tokens"], "prefill_tokens"),
            integer(row["decode_tokens"], "decode_tokens"),
        )
        if key in curve or not 1 <= sum(key) <= budget:
            fail("service shapes must be unique and use 1 to token_budget tokens")
        curve[key] = integer(row["duration_ms"], "duration_ms", minimum=1)
    return curve


def _simulate(
    requests: list[_Prompt], curve: dict[tuple[int, int], int], budget: int, chunk: int | None
) -> dict[str, Any]:
    left = [r.prompt for r in requests]
    outputs = [r.output for r in requests]
    first: dict[int, int] = {}
    finish: dict[int, int] = {}
    prompts: deque[int] = deque()
    decoding: deque[int] = deque()
    steps = []
    now = index = 0
    while index < len(requests) or prompts or decoding:
        if not prompts and not decoding:
            now = max(now, requests[index].arrival)
        while index < len(requests) and requests[index].arrival <= now:
            prompts.append(index)
            index += 1

        # Select from the two queues at the boundary, before emitting any outputs.
        decodes = min(budget, len(decoding)) if chunk is not None else 0
        capacity = budget - decodes
        prefill = []
        for _ in range(len(prompts)):
            if not capacity:
                break
            i = prompts.popleft()
            count = min(capacity, left[i], chunk if chunk is not None else budget)
            left[i] -= count
            capacity -= count
            prefill.append((i, count))
            if left[i]:
                if chunk is None:
                    prompts.appendleft(i)
                else:
                    prompts.append(i)
        work = budget - decodes - capacity
        if chunk is None:
            decodes = min(capacity, len(decoding))
        if (work, decodes) not in curve:
            fail(f"missing service sample for prefill_tokens={work}, decode_tokens={decodes}")
        end = now + curve[work, decodes]
        decode = []
        for _ in range(decodes):
            i = decoding.popleft()
            decode.append({"id": requests[i].key, "phase": "decode", "tokens": 1})
            outputs[i] -= 1
            if outputs[i]:
                decoding.append(i)
            else:
                finish[i] = end
        prompt = []
        for i, count in prefill:
            prompt.append({"id": requests[i].key, "phase": "prefill", "tokens": count})
            if not left[i]:
                first[i] = end
                outputs[i] -= 1
                if outputs[i]:
                    decoding.append(i)
                else:
                    finish[i] = end
        steps.append(
            {
                "start_ms": now,
                "end_ms": end,
                "prefill_tokens": work,
                "decode_tokens": decodes,
                "allocations": prompt + decode if chunk is None else decode + prompt,
            }
        )
        now = end
    return {
        "steps": steps,
        "requests": [
            {
                "id": r.key,
                "ttft_ms": first[i] - r.arrival,
                "finish_ms": finish[i],
                "latency_ms": finish[i] - r.arrival,
            }
            for i, r in enumerate(requests)
        ],
    }


def replay_batching(trace: Trace) -> dict[str, Any]:
    """Compare prefill-first FCFS and decode-first chunking on one ordered trace.

    Arrivals tied on time enter in input order after prior rotations. FCFS
    gives every waiting prompt priority over all decodes, even older ones.
    Finishing a prompt emits its first token at the end of the iteration.
    """
    data = load(trace, {"requests", "token_budget", "chunk_tokens", "service_curve"})
    budget = integer(data["token_budget"], "token_budget", minimum=1)
    chunk = integer(data["chunk_tokens"], "chunk_tokens", minimum=1)
    if chunk > budget:
        fail("chunk_tokens exceeds token_budget")
    requests = _requests(data)
    curve = _curve(data, budget)
    return {
        **receipt("batching", data),
        "fcfs": _simulate(requests, curve, budget, None),
        "chunked_prefill": _simulate(requests, curve, budget, chunk),
    }
