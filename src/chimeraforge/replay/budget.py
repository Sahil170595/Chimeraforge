"""Rank speculative depths by exact measured cost per expected emitted token."""

from __future__ import annotations

from fractions import Fraction
from typing import Any

from ._input import Trace, fail, fields, integer, load, name, population, receipt
from .acceptance import replay_acceptance


def _costs(raw: Any) -> dict[int, tuple[int, int]]:
    costs = {}
    for row in population(raw, "costs"):
        fields(row, {"depth", "draft_ns", "verify_ns", "scratch_bytes"}, "cost")
        depth = integer(row["depth"], "depth")
        if depth in costs:
            fail("duplicate depth")
        draft = integer(row["draft_ns"], "draft_ns")
        if bool(depth) != bool(draft):
            fail("draft_ns must be zero only at depth zero")
        verify = integer(row["verify_ns"], "verify_ns", minimum=1)
        costs[depth] = draft + verify, integer(row["scratch_bytes"], "scratch_bytes")
    if len(costs) < 2 or set(costs) != set(range(len(costs))):
        fail("costs must span consecutive depths from zero through at least one")
    return costs


def replay_draft_budget(trace: Trace) -> dict[str, Any]:
    """Score supplied depths on one common cohort, including target-only decoding."""
    data = load(
        trace,
        {
            "target",
            "draft",
            "target_bytes",
            "draft_bytes",
            "available_bytes",
            "acceptance",
            "costs",
        },
    )
    target = name(data["target"], "target")
    draft = name(data["draft"], "draft")
    resident = integer(data["target_bytes"], "target_bytes", minimum=1)
    extra = integer(data["draft_bytes"], "draft_bytes", minimum=1)
    available = integer(data["available_bytes"], "available_bytes")
    costs = _costs(data["costs"])
    observation = fields(data["acceptance"], {"source", "records"}, "acceptance")
    stats = replay_acceptance(observation)
    target_source = "caller"
    if stats["source"] == "vllm/0.11.2":
        # Acceptance validated a single model and engine across every metric.
        alias = observation["records"][0]["metrics"][0]["labels"]["model_name"]
        if target != alias:
            fail("target must match the vLLM model_name label")
        target_source = "vllm_model_name"
    positions = stats["positions"]
    samples = stats["drafts"]
    if len(positions) < max(costs) or positions[max(costs) - 1]["proposed"] != samples:
        fail("every draft must cover every tested depth")
    emitted = samples
    curve = []
    best: tuple[Fraction, int] | None = None
    for depth in range(len(costs)):
        cycle, scratch = costs[depth]
        required = resident + scratch
        if depth:
            required += extra
            emitted += positions[depth - 1]["accepted"]
        unit = Fraction(cycle * samples, emitted)
        fits = required <= available
        rank = (unit, depth)
        if fits and (best is None or rank < best):
            best = rank
        curve.append(
            {
                "depth": depth,
                "required_bytes": required,
                "feasible": fits,
                "cycle_ns": cycle,
                "emitted_tokens": emitted,
                "expected_tokens": emitted / samples,
                "ns_per_token": float(unit),
                "speedup_vs_target": float(Fraction(costs[0][0], 1) / unit),
            }
        )
    return {
        **receipt("draft-budget", data),
        "target": target,
        "target_label_source": target_source,
        "draft": draft,
        "draft_label_source": "caller",
        "drafts": samples,
        "acceptance_sha256": stats["input_sha256"],
        "curve": curve,
        "best_depth": None if best is None else best[1],
    }
