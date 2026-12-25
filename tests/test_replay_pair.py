"""Exercise actual CPU checkpoints and compare logits with a scalar greedy decoder."""

import hashlib
import json
import math
from pathlib import Path
import random

import pytest

from chimeraforge.replay import ReplayError, replay_pair

pytest.importorskip("numpy")

EXAMPLE = Path(__file__).parents[1] / "examples/replay/pair.json"
GOLDEN = [[7, 10, 1], [8, 10, 1], [8, 10, 1], [9, 10, 1], [5, 8, 10, 1], [6, 9, 10, 1]]


def _example():
    return json.loads(EXAMPLE.read_bytes())


def _pin(checkpoint):
    raw = json.dumps(checkpoint["model"], sort_keys=True, separators=(",", ":")).encode()
    checkpoint["sha256"] = hashlib.sha256(raw).hexdigest()


def _greedy(model, history):
    bos = model["tokenizer"]["bos_id"]
    context = len(model["input"])
    window = ([bos] * context + history)[-context:]
    states = [
        math.tanh(b + sum(model["input"][i][token][h] for i, token in enumerate(window)))
        for h, b in enumerate(model["bias"])
    ]
    scores = [
        b + sum(model["output"][h][i] * value for h, value in enumerate(states))
        for i, b in enumerate(model["output_bias"])
    ]
    return max((i for i in range(len(scores)) if i != bos), key=scores.__getitem__)


def _oracle(trace):
    target = trace["target"]["model"]
    draft = trace["draft"]["model"]
    stop = target["tokenizer"]["eos_id"]
    for prompt in trace["prompts"]:
        history = prompt["tokens"]
        gold = []
        for _ in range(trace["max_new_tokens"]):
            gold.append(_greedy(target, history + gold))
            if gold[-1] == stop:
                break
        offset = 0
        steps = []
        while offset < len(gold):
            proposal = []
            for _ in range(min(trace["depth"], trace["max_new_tokens"] - offset)):
                proposal.append(_greedy(draft, history + gold[:offset] + proposal))
                if proposal[-1] == stop:
                    break
            n = 0
            for a, b in zip(proposal, gold[offset:]):
                if a != b:
                    break
                n += 1
            steps.append({"proposed": len(proposal), "accepted": n})
            offset += n + 1
        yield gold, steps


def test_pinned_weights_and_greedy_goldens():
    report = replay_pair(EXAMPLE)
    assert (
        report["target_sha256"]
        == "ceed7e92f1e7d3762b45f01eeb8675c4da4fe36a561691f6a568f76f4457b415"
    )
    assert (
        report["draft_sha256"] == "99c3a3de117de46488ef7c2cd9d68fbc2610e372f380b3dbfe4e2c1e08461d02"
    )
    assert report["greedy_agreement"]
    assert [r["target_tokens"] for r in report["prompts"]] == GOLDEN
    assert 0 < report["accepted"] < report["proposed"]
    assert report["acceptance"]["accepted"] == report["accepted"]
    for mode in ["target", "speculative"]:
        times = report["timing"][mode]
        assert len(times["samples_ns"]) == 7 and min(times["samples_ns"]) > 0
        assert times["p50_ns"] == sorted(times["samples_ns"])[3]
        assert times["p95_ns"] == max(times["samples_ns"])


def test_custom_checkpoints_depth_limits_and_stops_against_scalar_reference():
    rng = random.Random(14)
    for depth in [1, 2, 4, 8]:
        for count in [1, 3, 9]:
            data = _example()
            data.update(depth=depth, max_new_tokens=count, repeats=1)
            for key in ["target", "draft"]:
                checkpoint = data[key]
                checkpoint["model"]["output_bias"] = [rng.uniform(-4, 4) for _ in range(11)]
                _pin(checkpoint)
            report = replay_pair(data)
            for row, (gold, steps) in zip(report["prompts"], _oracle(data)):
                assert row["target_tokens"] == row["speculative_tokens"] == gold
                assert row["steps"] == steps


def test_tied_logits_exclude_bos_and_stop_at_accepted_eos():
    data = _example()
    for key in ["target", "draft"]:
        model = data[key]["model"]
        model["output_bias"] = [0] * 11
        model["output"] = [[0] * 11 for _ in model["bias"]]
        _pin(data[key])
    report = replay_pair(data)
    assert all(row["speculative_tokens"] == [1] for row in report["prompts"])
    assert report["proposed"] == report["accepted"] == 6


def test_reports_a_real_slowdown_without_clamping(monkeypatch):
    data = _example()
    data["repeats"] = 2
    clock = iter([0, 10, 20, 60, 70, 110, 120, 130])
    monkeypatch.setattr("chimeraforge.replay.pair.perf_counter_ns", lambda: next(clock))
    result = replay_pair(data)
    assert result["timing"]["speedup"] == 0.25


@pytest.mark.parametrize(
    "mutation",
    ["sha", "vocab", "special", "duplicate", "shape", "bool", "finite", "unknown", "too_large"],
)
def test_bad_checkpoints(mutation):
    data = _example()
    model = data["draft"]["model"]
    tok = model["tokenizer"]
    if mutation == "sha":
        data["draft"]["sha256"] = "0" * 64
    elif mutation == "vocab":
        tok["tokens"][-1] = ";"
    elif mutation == "special":
        tok.update(bos_id=1, eos_id=0)
    elif mutation == "duplicate":
        tok["tokens"][-1] = tok["tokens"][-2]
    elif mutation == "shape":
        model["input"][0].pop()
    elif mutation == "bool":
        model["bias"][0] = True
    elif mutation == "finite":
        model["bias"][0] = float("nan")
    elif mutation == "unknown":
        model["extra"] = []
    else:
        model["output_bias"][0] = 10**8
    if mutation != "sha":
        _pin(data["draft"])
    with pytest.raises(ReplayError):
        replay_pair(data)


@pytest.mark.parametrize(
    "key,value",
    [
        ("depth", 0),
        ("depth", 33),
        ("repeats", True),
        ("repeats", 51),
        ("max_new_tokens", 0),
        ("max_new_tokens", 513),
        ("prompts", []),
    ],
)
def test_unbounded_work_or_invalid_options(key, value):
    with pytest.raises(ReplayError):
        replay_pair({**_example(), key: value})


@pytest.mark.parametrize("tokens", [[0], [1], [True], [], [-1], [11]])
def test_unsafe_prompt_tokens(tokens):
    data = _example()
    data["prompts"][0]["tokens"] = tokens
    with pytest.raises(ReplayError):
        replay_pair(data)


def test_aggregate_work_limit():
    data = _example()
    data.update(max_new_tokens=512, depth=32, repeats=50)
    with pytest.raises(ReplayError, match="work"):
        replay_pair(data)
