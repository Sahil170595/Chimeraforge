"""Verified tensor bytes drive the local memory plan."""

import json
import runpy
from pathlib import Path

import pytest

from chimeraforge.weightspace import ManifestError, plan_weights, replay_weight_plan


def recipient(tmp_path, monkeypatch):
    examples = Path(__file__).resolve().parents[1] / "examples/weightspace"
    monkeypatch.syspath_prepend(str(examples))
    runpy.run_path(str(examples / "build_recipient.py"))["build"](tmp_path)
    return tmp_path / "manifest.json"


def test_fixed_representation_budget_and_replay(tmp_path, monkeypatch):
    manifest = recipient(tmp_path, monkeypatch)
    assert plan_weights(manifest, capacity_bytes=23)["admission"] == "exceeds"
    unknown = plan_weights(manifest, capacity_bytes=24)
    assert unknown["materialized_weight_bytes"] == 24
    assert unknown["admission"] == "indeterminate"
    planned = plan_weights(manifest, capacity_bytes=56, overhead_bound_bytes=32)
    assert planned["admission"] == "fits" and planned["resident_upper_bytes"] == 56
    saved = tmp_path / "plan.json"
    saved.write_text(json.dumps(planned))
    assert replay_weight_plan(saved, manifest) == planned
    (tmp_path / "weights.safetensors").write_bytes(b"changed")
    with pytest.raises(ManifestError):
        replay_weight_plan(saved, manifest)


def test_false_tensor_declaration_rejected(tmp_path, monkeypatch):
    manifest = recipient(tmp_path, monkeypatch)
    spec = json.loads(manifest.read_bytes())
    spec["tensors"][0]["shape"] = [1]
    manifest.write_text(json.dumps(spec))
    with pytest.raises(ManifestError):
        plan_weights(manifest, capacity_bytes=999)
