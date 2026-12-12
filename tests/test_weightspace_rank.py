"""Ranking requires independently matching task, input, runtime, artifact and capacity."""

import hashlib
import json

import pytest

from chimeraforge.weightspace import ManifestError, profile_recipient, rank_variants
from test_weightspace_plan import recipient


def test_rank_real_profile_and_reject_unmatched_evidence(tmp_path, monkeypatch):
    src = recipient(tmp_path / "src", monkeypatch)
    profile = profile_recipient(src, "alpha beta", cold_runs=1, warm_calls=1)
    (tmp_path / "profile.json").write_text(json.dumps(profile))
    task = {
        "id": "classes",
        "dataset_sha256": hashlib.sha256(b"held-out v1").hexdigest(),
        "metric": "accuracy",
        "direction": "maximize",
    }
    quality = {
        "schema": "weightspace-quality/v1",
        "task": task,
        "manifest_sha256": profile["manifest_sha256"],
        "target_sha256": profile["target_sha256"],
        "score": 0.75,
    }
    spec = {
        "schema": "weightspace-rank/v1",
        "capacity_bytes": 56,
        "task": task,
        "quality_threshold": 0.75,
        "input_sha256": profile["input_sha256"],
        "runtime_sha256": profile["runtime_sha256"],
    }
    (tmp_path / "quality.json").write_text(json.dumps(quality))
    template = {
        "manifest": "src/manifest.json",
        "profile": "profile.json",
        "quality": "quality.json",
        "overhead_bound_bytes": 32,
    }
    (tmp_path / "other.json").write_text(json.dumps({**quality, "task": {**task, "id": "other"}}))
    spec["candidates"] = [
        {"id": "winner", **template},
        {"id": "missing", **template, "quality": None},
        {"id": "mismatch", **template, "quality": "other.json"},
        {"id": "exceeds", **template, "overhead_bound_bytes": 128},
        {"id": "unknown", **template, "overhead_bound_bytes": None},
    ]
    assert spec["candidates"]
    result = rank_variants(spec, root=tmp_path)
    assert result["winner"] == "winner" and result["ranked"] == ["winner"]
    reasons = {c["id"]: c["reasons"] for c in result["candidates"]}
    assert "missing_quality" in reasons["missing"] and "task_mismatch" in reasons["mismatch"]
    assert reasons["exceeds"] and reasons["unknown"]
    assert rank_variants({**spec, "input_sha256": "0" * 64}, root=tmp_path)["winner"] is None
    assert rank_variants({**spec, "max_cold_ns": 1}, root=tmp_path)["winner"] is None
    with pytest.raises(ManifestError):
        rank_variants({**spec, "quality_threshold": True}, root=tmp_path)
