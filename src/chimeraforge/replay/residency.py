"""Compare cold adapter reads across byte LRU and explicit pin sets."""

from __future__ import annotations

from collections import OrderedDict
from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING, Any

from ._input import Trace, fail, fields, integer, load, name, population, receipt

if TYPE_CHECKING:
    from chimeraforge.weightspace import AdapterAdmission

# Bound both computation and the eviction histories embedded in a report.
MAX_POLICY_RUNS = 256
MAX_ACCESSES = 250_000


def stored_adapter(
    store: str | Path, manifest_sha256: str, admission: AdapterAdmission, *, transfer_ns: int | None
) -> dict[str, Any]:
    """Bind a verified adapter's tensor and cold object sizes to one stored variant."""
    from chimeraforge.weightspace import store_inventory

    if transfer_ns is not None:
        integer(transfer_ns, "transfer_ns")
    inventory = store_inventory(store)
    variant = next(
        (v for v in inventory["variants"] if v["manifest_sha256"] == manifest_sha256), None
    )
    if variant is None:
        fail("unknown stored variant")
    cold = {admission.adapter_sha256, admission.config_sha256}
    if not (cold | {admission.base_sha256}).issubset(variant["objects"]):
        fail("variant lacks the admitted base, adapter or configuration objects")
    return {
        "id": manifest_sha256,
        "model": admission.base_sha256,
        "tensor_bytes": admission.tensor_bytes,
        "cold_transfer_bytes": sum(
            obj["size_bytes"] for obj in inventory["objects"] if obj["sha256"] in cold
        ),
        "transfer_ns": transfer_ns,
    }


@dataclass(frozen=True)
class _Variant:
    model: str
    size: int
    read_bytes: int
    transfer_ns: int | None


def _catalog(data: dict[str, Any]) -> dict[str, _Variant]:
    stage = integer(data["staging_bytes"], "staging_bytes", minimum=1)
    catalog = {}
    for row in population(data["variants"], "variants"):
        fields(
            row, {"id", "model", "tensor_bytes", "cold_transfer_bytes", "transfer_ns"}, "variant"
        )
        key = name(row["id"], "variant id")
        if key in catalog:
            fail("duplicate variant id")
        size = integer(row["tensor_bytes"], "tensor_bytes", minimum=1)
        if size > stage:
            fail("staging_bytes must fit every adapter's tensor_bytes")
        ns = row["transfer_ns"]
        catalog[key] = _Variant(
            name(row["model"], "model"),
            size,
            integer(row["cold_transfer_bytes"], "cold_transfer_bytes", minimum=1),
            None if ns is None else integer(ns, "transfer_ns"),
        )
    return catalog


def _simulate(
    catalog: dict[str, _Variant], requests: list[tuple[str, str]], budget: int, pins: list[str]
) -> dict[str, Any]:
    pinned = set(pins)
    reserved = sum(catalog[key].size for key in pins)
    summary: dict[str, Any] = {
        "pins": pins,
        "pinned_bytes": reserved,
        "feasible": reserved <= budget,
    }
    if reserved > budget:
        return summary
    space = budget - reserved
    resident: OrderedDict[str, None] = OrderedDict()
    evictions = []
    misses = dict.fromkeys((tenant for tenant, _ in requests), 0)
    used = bypasses = 0
    loads = list(pins)
    for tenant, key in requests:
        if key in pinned:
            continue
        if key in resident:
            resident.move_to_end(key)
            continue
        misses[tenant] += 1
        loads.append(key)
        size = catalog[key].size
        if size > space:
            bypasses += 1
            continue
        while used + size > space:
            victim, _ = resident.popitem(last=False)
            used -= catalog[victim].size
            evictions.append(victim)
        resident[key] = None
        used += size

    unpriced = sum(catalog[key].transfer_ns is None for key in loads)
    known = sum(catalog[key].transfer_ns or 0 for key in loads)
    return {
        **summary,
        "loads": len(loads),
        "read_bytes": sum(catalog[key].read_bytes for key in loads),
        "eviction_order": evictions,
        "bypasses": bypasses,
        "tenant_misses": misses,
        "unpriced_loads": unpriced,
        "known_transfer_ns": known,
        "transfer_ns": None if unpriced else known,
    }


def replay_residency(trace: Trace) -> dict[str, Any]:
    """Find the tested pin set with the fewest cold read bytes at each budget."""
    data = load(trace, {"budgets_bytes", "staging_bytes", "pin_sets", "variants", "requests"})
    catalog = _catalog(data)
    sizes = population(data["budgets_bytes"], "budgets_bytes")
    budgets = {integer(size, "budget") for size in sizes}
    if len(budgets) != len(sizes):
        fail("budgets must be unique")
    requests = []
    switches = 0
    previous = None
    for row in population(data["requests"], "requests"):
        fields(row, {"tenant", "variant"}, "request")
        key = name(row["variant"], "variant")
        if key not in catalog:
            fail("unknown requested variant")
        model = catalog[key].model
        switches += previous is not None and previous != model
        previous = model
        requests.append((name(row["tenant"], "tenant"), key))

    raw = data["pin_sets"]
    if type(raw) is not list or (len(raw) + 1) * len(budgets) > MAX_POLICY_RUNS:
        fail(f"pin_sets must be a list with at most {MAX_POLICY_RUNS} total policy runs")
    policies: list[list[str]] = [[]]
    accesses = len(budgets) * (len(raw) + 1) * len(requests)
    for group in raw:
        names = population(group, "pin set")
        accesses += len(budgets) * len(names)
        if accesses > MAX_ACCESSES:
            fail(f"at most {MAX_ACCESSES} simulated accesses")
        pins = sorted(name(item, "pin") for item in names)
        if any(key not in catalog for key in pins):
            fail("unknown pin")
        if len(set(pins)) != len(pins) or pins in policies:
            fail("duplicate pin or pin set")
        policies.append(pins)
    if accesses > MAX_ACCESSES:
        fail(f"at most {MAX_ACCESSES} simulated accesses")

    rows = []
    for budget in sorted(budgets):
        results = [_simulate(catalog, requests, budget, pins) for pins in policies]
        best = min(
            (p for p in results if p["feasible"]),
            key=lambda p: (p["read_bytes"], p["loads"], len(p["pins"]), p["pins"]),
        )
        rows.append({"budget_bytes": budget, "policies": results, "best_pins": best["pins"]})
    return {**receipt("residency", data), "model_switches": switches, "budgets": rows}
