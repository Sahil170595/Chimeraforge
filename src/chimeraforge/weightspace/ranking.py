"""Rank fixed representations against locally verified bytes and explicit measurement evidence."""

from __future__ import annotations

import hashlib
import math
from pathlib import Path
import statistics

from .manifest import (
    MAX_MANIFEST_BYTES,
    ManifestError,
    _array,
    _count,
    _digest,
    _load_json,
    _object,
    verify_bundle,
)
from .planning import plan_weights
from .profile import runtime_digest
from .staging import _runtime_manifest


def _read(path):
    try:
        with path.open("rb") as stream:
            raw = stream.read(MAX_MANIFEST_BYTES + 1)
    except OSError as exc:
        raise ManifestError(f"cannot read evidence file: {path.name}") from exc
    if len(raw) > MAX_MANIFEST_BYTES:
        raise ManifestError("evidence file exceeds size limit")
    return _object(_load_json(raw), "JSON document"), hashlib.sha256(raw).hexdigest()


def _number(value, label):
    if type(value) not in {int, float} or (type(value) is float and not math.isfinite(value)):
        raise ManifestError(f"{label} must be a finite number")
    return value


def _text(value, label):
    if not isinstance(value, str) or not value.strip():
        raise ManifestError(f"{label} must be a nonempty string")
    return value


def _task(value):
    task = _object(value, "task")
    if set(task) != {"id", "dataset_sha256", "metric", "direction"} or task["direction"] not in (
        "minimize",
        "maximize",
    ):
        raise ManifestError(
            "task requires id, dataset_sha256, metric and minimize/maximize direction"
        )
    _text(task["id"], "task.id")
    _text(task["metric"], "task.metric")
    _digest(task["dataset_sha256"], "task.dataset_sha256")
    return task


def _quality(record, plan, spec, result):
    if record.get("schema") != "weightspace-quality/v1":
        raise ManifestError("unsupported quality evidence")
    if (record.get("manifest_sha256"), record.get("target_sha256")) != (
        plan["manifest_sha256"],
        plan["target_sha256"],
    ):
        return "quality_artifact_mismatch"
    if _task(record.get("task")) != spec["task"]:
        return "task_mismatch"
    score = _number(record.get("score"), "quality score")
    result["score"] = score
    threshold = spec["quality_threshold"]
    passes = score >= threshold if spec["task"]["direction"] == "maximize" else score <= threshold
    return None if passes else "quality_threshold"


def _profile(record, plan, spec, result, manifest):
    if (record.get("manifest_sha256"), record.get("target_sha256")) != (
        plan["manifest_sha256"],
        plan["target_sha256"],
    ):
        return "profile_artifact_mismatch"
    if record.get("input_sha256") != spec["input_sha256"]:
        return "profile_input_mismatch"
    if (
        record.get("runtime_sha256") != spec["runtime_sha256"]
        or runtime_digest(_object(record.get("runtime"), "runtime")) != spec["runtime_sha256"]
    ):
        return "profile_runtime_mismatch"
    recipient = any(f["role"] == "recipient" for f in plan["serving_files"])
    if recipient:
        if record.get("schema") != "weightspace-recipient-profile/v1":
            return "profile_representation_mismatch"
        bundle = verify_bundle(manifest, expected_sha256=plan["manifest_sha256"])
        runtime_files = [f for f in bundle.files if {"load", "inference"}.intersection(f.phases)]
        staged = hashlib.sha256(_runtime_manifest(bundle, runtime_files)).hexdigest()
        if record.get("staged_manifest_sha256") != staged:
            return "profile_staged_mismatch"
    elif (
        record.get("schema") != "weightspace-materialized-profile/v1"
        or record.get("materialized_sha256") != plan["materialized_sha256"]
    ):
        return "profile_representation_mismatch"
    if record.get("clock") != "perf_counter_ns":
        raise ManifestError("profile clock must be perf_counter_ns")
    samples = _array(record.get("samples"), "profile samples")
    if not samples:
        raise ManifestError("missing cold profile samples")
    durations = []
    for sample in samples:
        sample = _object(sample, "cold sample")
        cold = _count(sample.get("cold_elapsed_ns"), "cold_elapsed_ns")
        if not cold or cold < sum(
            _count(sample.get(key), key) for key in ("stage_ns", "load_ns", "first_inference_ns")
        ):
            raise ManifestError("invalid cold profile duration")
        durations.append(cold)
    result["median_cold_ns"] = statistics.median(durations)
    if spec.get("max_cold_ns") is not None and result["median_cold_ns"] > spec["max_cold_ns"]:
        return "cold_threshold"
    return None


def _candidate(row, spec, root):
    result = {"id": row["id"], "reasons": []}
    try:
        manifest = root / _text(row.get("manifest"), "manifest path")
        materialized = row.get("materialized")
        plan = plan_weights(
            manifest,
            capacity_bytes=spec["capacity_bytes"],
            materialized=None
            if materialized is None
            else root / _text(materialized, "materialized path"),
            expected_sha256=row.get("expected_sha256"),
            overhead_bound_bytes=row.get("overhead_bound_bytes"),
        )
    except (ManifestError, OSError) as exc:
        result["reasons"].append("invalid_representation")
        result["representation_error"] = str(exc)
        return result
    for field in (
        "manifest_sha256",
        "target_sha256",
        "materialized_sha256",
        "materialized_weight_bytes",
        "resident_lower_bytes",
        "resident_upper_bytes",
        "admission",
    ):
        result[field] = plan[field]
    if plan["admission"] != "fits":
        result["reasons"].append(
            "capacity_exceeded" if plan["admission"] == "exceeds" else "capacity_not_proven"
        )
    for name in ("quality", "profile"):
        if row.get(name) is None:
            result["reasons"].append(f"missing_{name}")
            continue
        try:
            record, digest = _read(root / _text(row[name], f"{name} path"))
            result[f"{name}_sha256"] = digest
            reason = (
                _quality(record, plan, spec, result)
                if name == "quality"
                else _profile(record, plan, spec, result, manifest)
            )
            if reason is not None:
                result["reasons"].append(reason)
        except (ManifestError, OSError) as exc:
            result["reasons"].append(f"invalid_{name}")
            result[f"{name}_error"] = str(exc)
    return result


def rank_variants(spec: str | Path | dict, *, root: str | Path | None = None) -> dict:
    """Rank eligible variants by upper resident bytes, median cold nanoseconds, then ID."""
    if isinstance(spec, dict):
        directory = Path(root or ".")
    else:
        path = Path(spec)
        directory = Path(root) if root is not None else path.parent
        spec, _ = _read(path)
    allowed = {
        "schema",
        "task",
        "input_sha256",
        "runtime_sha256",
        "capacity_bytes",
        "quality_threshold",
        "max_cold_ns",
        "candidates",
    }
    if spec.get("schema") != "weightspace-rank/v1" or set(spec) - allowed:
        raise ManifestError("unsupported ranking schema or options")
    _task(spec.get("task"))
    for field in ("runtime_sha256", "input_sha256"):
        _digest(spec.get(field), field)
    if not _count(spec.get("capacity_bytes"), "capacity_bytes"):
        raise ManifestError("capacity_bytes must be positive")
    _number(spec.get("quality_threshold"), "quality threshold")
    if spec.get("max_cold_ns") is not None:
        _count(spec["max_cold_ns"], "max_cold_ns")
    rows = _array(spec.get("candidates"), "candidates")
    ids = [_text(_object(row, "candidate").get("id"), "candidate ID") for row in rows]
    if not rows or len(set(ids)) != len(ids):
        raise ManifestError("expected at least one candidate and unique candidate IDs")
    candidates = [_candidate(r, spec, directory) for r in rows]
    eligible = sorted(
        (r for r in candidates if not r["reasons"]),
        key=lambda r: (r["resident_upper_bytes"], r["median_cold_ns"], r["id"]),
    )
    ranked = [r["id"] for r in eligible]
    return {
        "schema": "weightspace-ranking/v1",
        "winner": ranked[0] if ranked else None,
        "ranked": ranked,
        "constraints": {k: v for k, v in spec.items() if k not in {"schema", "candidates"}},
        "candidates": candidates,
    }
