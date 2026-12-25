"""Run the documented simulation examples through the installed wheel."""

import json
from pathlib import Path
import subprocess
import sys

from chimeraforge.replay import (
    replay_pair,
    replay_draft_budget,
    replay_acceptance,
    replay_tenants,
    replay_batching,
    replay_pools,
    replay_prefix_cache,
    replay_prefix_pages,
    replay_queue,
    replay_residency,
)

EXAMPLES = Path(__file__).resolve().parents[1] / "examples/replay"


def run(command: str) -> dict:
    example = EXAMPLES / f"{command}.json"
    output = subprocess.check_output(
        [sys.executable, "-I", "-m", "chimeraforge", "replay", command, str(example)],
        cwd=EXAMPLES,
        timeout=60,
    )
    result: dict = json.loads(output)
    assert result["kind"] == command
    return result


def main() -> None:
    pages = run("prefix-pages")
    assert pages == replay_prefix_pages(EXAMPLES / "prefix-pages.json")
    assert [row["pages"] for row in pages["timeline"]] == [2, 3, 3, 2, 4, 4, 3, 0]
    assert pages["peak_bytes"] == 128 and pages["peak_private_bytes"] == 224

    cache = run("prefix-cache")
    assert cache == replay_prefix_cache(EXAMPLES / "prefix-cache.json")
    assert cache["best_capacity_pages"] == 3
    assert [row["recomputed_tokens"] for row in cache["curve"]] == [19, 19, 11, 9, 9]

    pools = run("pools")
    assert pools == replay_pools(EXAMPLES / "pools.json")
    assert pools["reserved_bytes"] == 352
    assert pools["timeline"][1]["reason"] == "adapter_fragmentation"
    assert pools["timeline"][5]["status"] == "aborted"
    assert pools["timeline"][-1]["kv_pages"] == 0

    residency = run("residency")
    assert residency == replay_residency(EXAMPLES / "residency.json")
    assert [row["best_pins"] for row in residency["budgets"]] == [["hot"], []]
    assert residency["budgets"][0]["policies"][1]["read_bytes"] == 31
    assert residency["budgets"][0]["policies"][1]["transfer_ns"] is None

    queue = run("queue")
    assert queue == replay_queue(EXAMPLES / "queue.json")
    assert queue["completed"] == 5 and queue["rejected"] == 1 and queue["cancelled"] == 2
    assert queue["requests"][3]["latency_ms"] == 7
    assert queue["timeline"][-1] == {"event": "finish", "at_ms": 15, "id": "H"}

    batching = run("batching")
    assert batching == replay_batching(EXAMPLES / "batching.json")
    assert [r["ttft_ms"] for r in batching["fcfs"]["requests"]] == [18, 18, 17]
    assert [r["ttft_ms"] for r in batching["chunked_prefill"]["requests"]] == [20, 9, 16]

    tenants = run("tenants")
    assert tenants == replay_tenants(EXAMPLES / "tenants.json")
    assert tenants["weighted_fair"]["dispatch_order"] == ["b1", "b2", "a1", "b3"]
    assert [r["deadline_misses"] for r in tenants["fifo"]["tenants"]] == [0, 3, 1]

    acceptance = run("acceptance")
    assert acceptance == replay_acceptance(EXAMPLES / "acceptance.json")
    steps = replay_acceptance(EXAMPLES.parent / "speculation/steps.json")
    assert acceptance["positions"] == steps["positions"]
    assert [r["accepted"] for r in acceptance["positions"]] == [4, 3, 1, 1]

    budget = run("draft-budget")
    assert budget == replay_draft_budget(EXAMPLES / "draft-budget.json")
    assert budget["best_depth"] == 2
    assert [r["emitted_tokens"] for r in budget["curve"]] == [5, 9, 12, 13, 14]

    pair = run("pair")
    sdk = replay_pair(EXAMPLES / "pair.json")
    for report in (pair, sdk):
        timing = report.pop("timing")
        assert len(timing["target"]["samples_ns"]) == len(timing["speculative"]["samples_ns"]) == 7
        assert timing["speedup"] == timing["target"]["p50_ns"] / timing["speculative"]["p50_ns"]
    assert pair == sdk and pair["greedy_agreement"]
    assert (pair["accepted"], pair["proposed"]) == (14, 19)
    assert [r["target_tokens"] for r in pair["prompts"]] == [
        [7, 10, 1],
        [8, 10, 1],
        [8, 10, 1],
        [9, 10, 1],
        [5, 8, 10, 1],
        [6, 9, 10, 1],
    ]


if __name__ == "__main__":
    main()
