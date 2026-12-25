"""Replay local serving traces without calling a model or remote backend."""

from __future__ import annotations

from collections.abc import Callable
import json
from pathlib import Path

import typer

from chimeraforge.replay import (
    ReplayError,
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

replay_app = typer.Typer(help="Simulate serving policies on local traces.", no_args_is_help=True)


def _run(operation: Callable[[Path], dict], trace: Path) -> None:
    try:
        result = operation(trace)
    except ReplayError as exc:
        typer.echo(json.dumps({"error": str(exc)}))
        raise typer.Exit(1) from exc
    typer.echo(json.dumps(result, allow_nan=False))


@replay_app.command("prefix-pages")
def prefix_pages(trace: Path) -> None:
    """Budget live KV bytes with exact prefix sharing and per-request tails."""
    _run(replay_prefix_pages, trace)


@replay_app.command("prefix-cache")
def prefix_cache(trace: Path) -> None:
    """Compare LRU cache sizes by reusable prefix and recomputation cost."""
    _run(replay_prefix_cache, trace)


@replay_app.command("pools")
def pools(trace: Path) -> None:
    """Check joint KV page and adapter slot admission and fragmentation."""
    _run(replay_pools, trace)


@replay_app.command("residency")
def residency(trace: Path) -> None:
    """Compare adapter pin sets with LRU over a series of memory budgets."""
    _run(replay_residency, trace)


@replay_app.command("queue")
def queue(trace: Path) -> None:
    """Replay FCFS delays, rejections and cancellations on concurrent workers."""
    _run(replay_queue, trace)


@replay_app.command("batching")
def batching(trace: Path) -> None:
    """Compare prefill-first FCFS and decode-first chunked batching."""
    _run(replay_batching, trace)


@replay_app.command("tenants")
def tenants(trace: Path) -> None:
    """Compare tenant service, minimum completions and deadline misses."""
    _run(replay_tenants, trace)


@replay_app.command("acceptance")
def acceptance(trace: Path) -> None:
    """Measure accepted speculative prefixes from draft steps or vLLM counters."""
    _run(replay_acceptance, trace)


@replay_app.command("draft-budget")
def draft_budget(trace: Path) -> None:
    """Choose a draft depth from measured costs, prefix survival and memory."""
    _run(replay_draft_budget, trace)


@replay_app.command("pair")
def pair(trace: Path) -> None:
    """Benchmark two pinned CPU language models against target-only greedy decoding."""
    _run(replay_pair, trace)
