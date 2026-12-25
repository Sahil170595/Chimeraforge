"""Prefix survival from individual drafts or versioned vLLM Prometheus counters."""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from typing import Any

from ._input import Trace, fail, fields, integer, load, name, population, receipt

# Bound the result vector independently of trace length.
MAX_DEPTH = 1024
# Prometheus exposes floating counters. Beyond this value consecutive integers alias.
MAX_COUNTER = 2**53 - 1
_PREFIX = "vllm:spec_decode_num_"
_DRAFTS = _PREFIX + "drafts"
_TOKENS = _PREFIX + "draft_tokens"
_ACCEPTED = _PREFIX + "accepted_tokens"
_PER_POSITION = _PREFIX + "accepted_tokens_per_pos"
Key = tuple[str, int | None]


@dataclass(frozen=True)
class _Snapshot:
    at: int
    identity: tuple[str, str]
    totals: dict[Key, int]
    epochs: dict[Key, int | float]
    depth: int


def _sample_key(metric: dict[str, Any]) -> tuple[Key, str, tuple[str, str]]:
    base, _, suffix = name(metric["name"], "counter name").rpartition("_")
    if base not in {_DRAFTS, _TOKENS, _ACCEPTED, _PER_POSITION} or suffix not in {
        "created",
        "total",
    }:
        fail("unknown counter in vLLM 0.11.2 observations")
    expected = {"model_name", "engine"}
    if base == _PER_POSITION:
        expected.add("position")
    labels = fields(metric["labels"], expected, "counter labels")
    identity = name(labels["model_name"], "model_name"), name(labels["engine"], "engine")
    pos = None
    if base == _PER_POSITION:
        token = name(labels["position"], "position")
        if (
            not token.isascii()
            or not token.isdecimal()
            or str(int(token)) != token
            or int(token) >= MAX_DEPTH
        ):
            fail("invalid zero-based draft position")
        pos = int(token)
    return (base, pos), suffix, identity


def _snapshot(record: dict[str, Any]) -> _Snapshot:
    fields(record, {"at_ms", "metrics"}, "snapshot")
    at = integer(record["at_ms"], "at_ms")
    totals: dict[Key, int] = {}
    epochs: dict[Key, int | float] = {}
    identities = set()
    for metric in population(record["metrics"], "metrics"):
        fields(metric, {"name", "labels", "value"}, "counter")
        key, suffix, identity = _sample_key(metric)
        identities.add(identity)
        value = metric["value"]
        if type(value) not in (int, float) or not 0 <= value <= MAX_COUNTER:
            fail("counter values must be finite, nonnegative and within exact integer range")
        if suffix == "total":
            if key in totals or int(value) != value:
                fail("duplicate or nonintegral counter")
            totals[key] = int(value)
        else:
            if key in epochs or value <= 0 or value * 1000 >= at + 1:
                fail("duplicate or invalid counter creation time")
            epochs[key] = value
    depth = len(totals) - 3
    keys: set[Key] = {(_DRAFTS, None), (_TOKENS, None), (_ACCEPTED, None)}
    keys.update((_PER_POSITION, p) for p in range(depth))
    if len(identities) != 1 or depth < 1 or keys != set(totals) or keys != set(epochs):
        fail("expected all counters and creation times for one model, engine and contiguous depth")
    return _Snapshot(at, identities.pop(), totals, epochs, depth)


def _validate(totals: dict[Key, int], depth: int) -> tuple[int, int, list[int]]:
    drafts = totals[_DRAFTS, None]
    proposed = totals[_TOKENS, None]
    accepted = totals[_ACCEPTED, None]
    positions = [totals[_PER_POSITION, i] for i in range(depth)]
    if any(a < b for a, b in zip([drafts, *positions], positions)) or sum(positions) != accepted:
        fail("accepted counts must sum to the total and decrease weakly by position")
    # A zero-acceptance draft still had to propose at least one token.
    if not drafts - positions[0] + accepted <= proposed <= drafts * depth:
        fail("impossible draft token counts")
    return drafts, proposed, positions


def _vllm(records: list[Any]) -> tuple[int, list[int], list[int]]:
    if len(records) != 2:
        fail("two consecutive vLLM snapshots required")
    start, end = map(_snapshot, records)
    if start.at >= end.at or start.identity != end.identity:
        fail("expected ordered snapshots of the same model and engine")
    if start.epochs != end.epochs:
        fail("counter reset or changed positions")
    delta = {key: value - start.totals[key] for key, value in end.totals.items()}
    if min(delta.values()) < 0:
        fail("counter reset detected")
    _validate(start.totals, start.depth)
    _validate(end.totals, end.depth)
    drafts, proposed, positions = _validate(delta, start.depth)
    if not drafts or proposed != drafts * start.depth:
        fail("window must contain full-depth drafts, otherwise supply raw steps")
    return drafts, [drafts] * start.depth, positions


def _steps(records: list[Any]) -> tuple[int, list[int], list[int]]:
    lengths: Counter[int] = Counter()
    matches: Counter[int] = Counter()
    for row in records:
        fields(row, {"proposed", "accepted"}, "step")
        proposed = integer(row["proposed"], "proposed", minimum=1)
        accepted = integer(row["accepted"], "accepted")
        if not accepted <= proposed <= MAX_DEPTH:
            fail(f"expected accepted <= proposed <= {MAX_DEPTH}")
        lengths[proposed] += 1
        matches[accepted] += 1
    depth = max(lengths)

    def survival(counts: Counter[int]) -> list[int]:
        vector = [0] * depth
        total = 0
        for i in range(depth, 0, -1):
            total += counts[i]
            vector[i - 1] = total
        return vector

    return len(records), survival(lengths), survival(matches)


def replay_acceptance(trace: Trace) -> dict[str, Any]:
    """Count accepted prefixes among drafts actually reaching each proposed position."""
    data = load(trace, {"source", "records"})
    records = population(data["records"], "records")
    if data["source"] == "steps/v1":
        drafts, proposed, accepted = _steps(records)
    elif data["source"] == "vllm/0.11.2":
        drafts, proposed, accepted = _vllm(records)
    else:
        fail("source must be steps/v1 or vllm/0.11.2")
    return {
        **receipt("acceptance", data),
        "source": data["source"],
        "drafts": drafts,
        "proposed": sum(proposed),
        "accepted": sum(accepted),
        "positions": [
            {"position": i, "proposed": n, "accepted": k, "survival": k / n}
            for i, (n, k) in enumerate(zip(proposed, accepted), 1)
        ],
    }
