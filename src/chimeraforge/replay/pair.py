"""Qualify two local finite-context language models by greedy speculative decoding."""

from __future__ import annotations

from dataclasses import dataclass
from platform import machine, python_version
from time import perf_counter_ns
from typing import Any

from chimeraforge.planner.replay import digest

from ._input import (
    MAX_TOKENS,
    Trace,
    fail,
    fields,
    integer,
    load,
    name,
    population,
    receipt,
    tokens,
)
from .acceptance import replay_acceptance

# Bound CPU and memory independently of whether a checkpoint emits EOS.
MAX_CONTEXT = 64
MAX_VOCAB = 256
MAX_HIDDEN = 128
MAX_WEIGHT = 1_000_000
MAX_DRAFT = 32
MAX_OUTPUT = 512
MAX_REPEATS = 50
MAX_EVALUATIONS = 250_000
MAX_HIDDEN_WORK = 100_000_000


def _size(value: Any, label: str, limit: int) -> int:
    if type(value) is not list or not 1 <= len(value) <= limit:
        fail(f"{label} must contain 1 to {limit} entries")
    return len(value)


def _bounded(value: Any, label: str, limit: int) -> int:
    n = integer(value, label, minimum=1)
    if n > limit:
        fail(f"{label} must not exceed {limit}")
    return n


def _weights(values: Any, shape: tuple[int, ...], label: str) -> None:
    if type(values) is not list or len(values) != shape[0]:
        fail(f"invalid {label} tensor dimensions")
    if len(shape) > 1:
        for row in values:
            _weights(row, shape[1:], label)
    elif any(type(x) not in (int, float) or not -MAX_WEIGHT <= x <= MAX_WEIGHT for x in values):
        fail(f"invalid {label} weight")


class _Model:
    """One hidden tanh layer over concatenated one-hot context tokens."""

    def __init__(self, checkpoint: Any, np: Any):
        fields(checkpoint, {"model", "sha256"}, "checkpoint")
        model = fields(
            checkpoint["model"],
            {"format", "tokenizer", "input", "bias", "output", "output_bias"},
            "model",
        )
        if model["format"] != "tiny-mlp/v1":
            fail("expected tiny-mlp/v1 checkpoint")
        tokenizer = fields(model["tokenizer"], {"tokens", "bos_id", "eos_id"}, "tokenizer")
        vocab = _size(tokenizer["tokens"], "tokens", MAX_VOCAB)
        if vocab < 3 or len({name(t, "token") for t in tokenizer["tokens"]}) != vocab:
            fail("tokenizer requires at least three distinct token labels")
        self.bos = integer(tokenizer["bos_id"], "bos_id")
        self.eos = integer(tokenizer["eos_id"], "eos_id")
        if self.bos == self.eos or max(self.bos, self.eos) >= vocab:
            fail("invalid tokenizer special token IDs")
        self.tokenizer = tokenizer
        self.vocab = vocab
        self.context = _size(model["input"], "input", MAX_CONTEXT)
        hidden = _size(model["bias"], "bias", MAX_HIDDEN)
        _weights(model["input"], (self.context, vocab, hidden), "input")
        _weights(model["bias"], (hidden,), "bias")
        _weights(model["output"], (hidden, vocab), "output")
        _weights(model["output_bias"], (vocab,), "output_bias")
        self.sha256 = digest(model)
        if self.sha256 != checkpoint["sha256"]:
            fail("checkpoint SHA-256 mismatch")
        self.np = np
        self.input = np.asarray(model["input"], dtype=np.float64)
        self.bias = np.asarray(model["bias"], dtype=np.float64)
        self.output = np.asarray(model["output"], dtype=np.float64)
        self.output_bias = np.asarray(model["output_bias"], dtype=np.float64)
        self.tensor_bytes = sum(
            a.nbytes for a in (self.input, self.bias, self.output, self.output_bias)
        )
        self.work = (self.context + vocab) * hidden
        self.positions = np.arange(self.context)

    def predict(self, history: list[int], proposal: list[int]) -> list[int]:
        """Compute all causal next-token decisions for a proposed block at once."""
        np = self.np
        suffix = history[-self.context :]
        values = [self.bos] * (self.context - len(suffix)) + suffix + proposal
        windows = np.lib.stride_tricks.sliding_window_view(values, self.context)
        hidden = np.tanh(self.input[self.positions, windows].sum(axis=1) + self.bias)
        # Use the same reduction order for single and batched verification.
        scores = np.einsum("bh,hv->bv", hidden, self.output, optimize=False) + self.output_bias
        scores[:, self.bos] = -np.inf
        result: list[int] = scores.argmax(axis=1).tolist()
        return result


@dataclass
class _Generation:
    output: list[int]
    steps: list[dict[str, int]]


def _target_only(target: _Model, prompt: list[int], limit: int) -> _Generation:
    history = prompt.copy()
    for _ in range(limit):
        token = target.predict(history, [])[0]
        history.append(token)
        if token == target.eos:
            break
    return _Generation(history[len(prompt) :], [])


def _generate(
    target: _Model, draft: _Model, prompt: list[int], limit: int, depth: int
) -> _Generation:
    history = prompt.copy()
    output: list[int] = []
    steps = []
    while len(output) < limit:
        proposal: list[int] = []
        for _ in range(min(depth, limit - len(output))):
            token = draft.predict(history + proposal, [])[0]
            proposal.append(token)
            if token == draft.eos:
                break
        predictions = target.predict(history, proposal)
        accepted = 0
        for token, expected in zip(proposal, predictions):
            if token != expected:
                break
            accepted += 1
        steps.append({"proposed": len(proposal), "accepted": accepted})
        emitted = proposal[:accepted]
        if (not emitted or emitted[-1] != target.eos) and len(output) + accepted < limit:
            # The next target token corrects the first mismatch or gives a bonus.
            emitted.append(predictions[accepted])
        history.extend(emitted)
        output.extend(emitted)
        if emitted[-1] == target.eos:
            break
    return _Generation(output, steps)


def _distribution(samples: list[int]) -> dict[str, Any]:
    ordered = sorted(samples)
    if ordered[0] <= 0:
        fail("timer did not advance during model execution")
    return {
        "samples_ns": samples,
        "p50_ns": ordered[(len(samples) - 1) // 2],
        "p95_ns": ordered[(95 * len(samples) - 1) // 100],
    }


def _benchmark(
    target: _Model,
    draft: _Model,
    prompts: dict[str, list[int]],
    depth: int,
    limit: int,
    repeats: int,
) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    def run(k: int) -> list[_Generation]:
        if not k:
            return [_target_only(target, t, limit) for t in prompts.values()]
        return [_generate(target, draft, t, limit, k) for t in prompts.values()]

    control, assisted = run(0), run(depth)
    elapsed: dict[int, list[int]] = {0: [], depth: []}
    for i in range(repeats):
        for k in (0, depth) if i % 2 == 0 else (depth, 0):
            start = perf_counter_ns()
            result = run(k)
            elapsed[k].append(perf_counter_ns() - start)
            if result != (assisted if k else control):
                fail("non-deterministic greedy output")
            del result
    baseline = _distribution(elapsed[0])
    speculative = _distribution(elapsed[depth])
    rows = [
        {
            "id": key,
            "target_tokens": a.output,
            "speculative_tokens": b.output,
            "steps": b.steps,
            "greedy_agreement": a.output == b.output,
        }
        for key, a, b in zip(prompts, control, assisted)
    ]
    return rows, {
        "target": baseline,
        "speculative": speculative,
        "speedup": baseline["p50_ns"] / speculative["p50_ns"],
    }


def replay_pair(trace: Trace) -> dict[str, Any]:
    """Measure a pinned CPU pair and compare every token with target-only greedy decoding."""
    try:
        import numpy as np
    except ImportError as exc:
        from ._input import ReplayError

        raise ReplayError("install chimeraforge[weightspace] to run the CPU benchmark") from exc
    data = load(trace, {"target", "draft", "prompts", "depth", "max_new_tokens", "repeats"})
    target = _Model(data["target"], np)
    draft = _Model(data["draft"], np)
    if target.tokenizer != draft.tokenizer:
        fail("tokenizers differ in token order, labels or special token IDs")
    depth = _bounded(data["depth"], "depth", MAX_DRAFT)
    limit = _bounded(data["max_new_tokens"], "max_new_tokens", MAX_OUTPUT)
    repeats = _bounded(data["repeats"], "repeats", MAX_REPEATS)
    requests = population(data["prompts"], "prompts")
    cycles = (repeats + 1) * len(requests) * limit
    width = min(depth, limit)
    work = cycles * ((width + 2) * target.work + width * draft.work)
    if cycles * (2 * width + 2) > MAX_EVALUATIONS or work > MAX_HIDDEN_WORK:
        fail("requested benchmark work exceeds the CPU limit")
    prompts: dict[str, list[int]] = {}
    remaining = MAX_TOKENS
    for row in requests:
        fields(row, {"id", "tokens"}, "prompt")
        key = name(row["id"], "prompt id")
        if key in prompts:
            fail("duplicate prompt id")
        values = tokens(row, "prompt", remaining)
        remaining -= len(values)
        if any(t >= target.vocab or t in (target.bos, target.eos) for t in values):
            fail("prompt must contain only ordinary vocabulary IDs")
        prompts[key] = values[-max(target.context, draft.context) :]
    rows, timing = _benchmark(target, draft, prompts, depth, limit, repeats)
    steps = [step for row in rows for step in row["steps"]]
    acceptance = replay_acceptance({"source": "steps/v1", "records": steps})
    return {
        **receipt("pair", data),
        "target_sha256": target.sha256,
        "draft_sha256": draft.sha256,
        "tokenizer_sha256": digest(target.tokenizer),
        "depth": depth,
        "target_tensor_bytes": target.tensor_bytes,
        "draft_tensor_bytes": draft.tensor_bytes,
        "runtime": {
            "device": "cpu",
            "python": python_version(),
            "numpy": np.__version__,
            "machine": machine(),
        },
        "prompts": rows,
        "greedy_agreement": all(row["greedy_agreement"] for row in rows),
        "proposed": acceptance["proposed"],
        "accepted": acceptance["accepted"],
        "acceptance": acceptance,
        "timing": timing,
    }
