"""Capacity planning for one immutable materialized representation on a single device."""

from __future__ import annotations

import hashlib
import json
from math import prod
from pathlib import Path

from .footprint import _auxiliaries
from .manifest import (
    CHUNK_BYTES,
    DTYPE_BYTES,
    MAX_MANIFEST_BYTES,
    ManifestError,
    VerifiedBundle,
    _count,
    _load_json,
    _member,
    _object,
    verify_bundle,
)

PLAN_SCHEMA = "weightspace-plan/v1"


def _canonical(value: object) -> bytes:
    return json.dumps(
        value, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False
    ).encode()


def _inspect_weights(path: Path, bundle: VerifiedBundle) -> tuple[str, int]:
    """Stream the full SafeTensors inventory, checking bytes and contiguous offsets."""
    declared = {item.name: item for item in bundle.tensors}
    if not declared:
        raise ManifestError("materialized weights require a nonempty tensor inventory")
    try:
        with path.open("rb") as stream:
            prefix = stream.read(8)
            length = int.from_bytes(prefix, "little")
            if len(prefix) != 8 or not 0 < length <= MAX_MANIFEST_BYTES:
                raise ManifestError("invalid or oversized SafeTensors header")
            header = stream.read(length)
            if len(header) != length:
                raise ManifestError("truncated SafeTensors header")
            inventory = _object(_load_json(header), "SafeTensors header")
            metadata = inventory.pop("__metadata__", {})
            if not isinstance(metadata, dict) or not all(
                isinstance(v, str) for v in metadata.values()
            ):
                raise ManifestError("invalid SafeTensors metadata")
            if inventory.keys() != declared.keys():
                raise ManifestError("materialized tensor names differ from manifest")
            spans = []
            for name, expected in declared.items():
                entry = _object(inventory[name], name)
                offsets = entry.get("data_offsets")
                shape = entry.get("shape")
                if (
                    entry.get("dtype") != expected.dtype
                    or not isinstance(shape, list)
                    or any(type(n) is not int for n in shape)
                    or tuple(shape) != expected.shape
                    or not isinstance(offsets, list)
                    or len(offsets) != 2
                    or any(type(n) is not int or n < 0 for n in offsets)
                    or offsets[1] - offsets[0] != DTYPE_BYTES[expected.dtype] * prod(expected.shape)
                ):
                    raise ManifestError(f"materialized tensor geometry differs: {name}")
                spans.append((*offsets, name))
            whole = hashlib.sha256(prefix + header)
            cursor = 0
            for start, end, name in sorted(spans):
                if start != cursor:
                    raise ManifestError("invalid SafeTensors offsets")
                tensor = hashlib.sha256()
                while cursor < end:
                    chunk = stream.read(min(end - cursor, CHUNK_BYTES))
                    if not chunk:
                        raise ManifestError("truncated materialized tensor")
                    tensor.update(chunk)
                    whole.update(chunk)
                    cursor += len(chunk)
                if tensor.hexdigest() != declared[name].sha256:
                    raise ManifestError(f"materialized tensor digest differs: {name}")
            if stream.read(1):
                raise ManifestError("unaccounted materialized checkpoint bytes")
    except OSError as exc:
        raise ManifestError("cannot read materialized checkpoint") from exc
    identity = hashlib.sha256(
        _canonical([declared[n].to_dict() for n in sorted(declared)])
    ).hexdigest()
    if bundle.identities["target"] != identity:
        raise ManifestError(
            "logical target digest differs from complete materialized tensor inventory"
        )
    return whole.hexdigest(), cursor


def plan_weights(
    manifest: str | Path,
    *,
    capacity_bytes: int,
    materialized: str | Path | None = None,
    expected_sha256: str | None = None,
    overhead_bound_bytes: int | None = None,
) -> dict:
    """Admit a fixed materialized target against a byte limit, preserving uncertainty."""
    capacity = _count(capacity_bytes, "capacity_bytes")
    if not capacity:
        raise ManifestError("capacity_bytes must be positive")
    manifest = Path(manifest)
    bundle = verify_bundle(manifest, expected_sha256=expected_sha256)
    runtime = [f for f in bundle.files if {"load", "inference"}.intersection(f.phases)]
    recipients = [f for f in runtime if f.role == "recipient"]
    if len(recipients) > 1 or any(f.role in {"base", "adapter", "decoder"} for f in runtime):
        raise ManifestError("this plan supports a single materialized serving checkpoint")
    if recipients and materialized is None:
        materialized = _member(manifest.parent, recipients[0].path)
    if materialized is None:
        raise ManifestError("provide the decoded materialized target checkpoint")
    file_sha, weights = _inspect_weights(Path(materialized), bundle)
    if recipients and file_sha != recipients[0].sha256:
        raise ManifestError("materialized checkpoint differs from the serving recipient")
    auxiliary, missing = _auxiliaries(bundle)
    known_aux = sum(v for v in bundle.metadata.get("resident_bytes", {}).values() if v is not None)
    workspace = bundle.metadata.get("runtime_workspace_bytes")
    if workspace is not None:
        workspace = _count(workspace, "runtime_workspace_bytes")
    known = known_aux + (workspace or 0)
    unknown = list(missing)
    if workspace is None:
        unknown.append("runtime_workspace")
    # Load-only auxiliaries can retain allocations too.
    unknown.extend(f.path for f in runtime if f.role != "recipient" and "inference" not in f.phases)
    if overhead_bound_bytes is not None:
        bound = _count(overhead_bound_bytes, "overhead_bound_bytes")
        if bound < known:
            raise ManifestError("overhead bound is smaller than declared resident overhead")
    else:
        bound = None if unknown else known
    lower = weights + known
    upper = None if bound is None else weights + bound
    admission = (
        "exceeds"
        if lower > capacity
        else "fits"
        if upper is not None and upper <= capacity
        else "indeterminate"
    )
    return {
        "schema": PLAN_SCHEMA,
        "manifest_sha256": bundle.manifest_sha256,
        "target_sha256": bundle.identities["target"],
        "materialized_sha256": file_sha,
        "serving_files": [f.to_dict() for f in runtime],
        "materialized_weight_bytes": weights,
        "auxiliary_resident_bytes": auxiliary,
        "runtime_workspace_bytes": workspace,
        "unknown_overhead": sorted(unknown),
        "capacity_bytes": capacity,
        "overhead_bound_bytes": overhead_bound_bytes,
        "resident_lower_bytes": lower,
        "resident_upper_bytes": upper,
        "admission": admission,
    }


def replay_weight_plan(
    saved: str | Path, manifest: str | Path, *, materialized: str | Path | None = None
) -> dict:
    """Re-read weights and serving files; reject a changed input or saved decision."""
    try:
        with Path(saved).open("rb") as stream:
            raw = stream.read(MAX_MANIFEST_BYTES + 1)
    except OSError as exc:
        raise ManifestError("cannot read saved local weight plan") from exc
    if len(raw) > MAX_MANIFEST_BYTES:
        raise ManifestError("oversized saved local weight plan")
    old = _object(_load_json(raw), "saved plan")
    if old.get("schema") != PLAN_SCHEMA:
        raise ManifestError("unsupported local weight plan")
    result = plan_weights(
        manifest,
        capacity_bytes=old.get("capacity_bytes"),
        overhead_bound_bytes=old.get("overhead_bound_bytes"),
        materialized=materialized,
        expected_sha256=old.get("manifest_sha256"),
    )
    if _canonical(result) != _canonical(old):
        raise ManifestError("local weight plan differs on replay")
    return result
