"""Native SafeTensors header admission with asymmetric linear layers."""

import hashlib
import json

import pytest

from chimeraforge.weightspace import ManifestError, admit_adapter

np = pytest.importorskip("numpy")
save_file = pytest.importorskip("safetensors.numpy").save_file

REVISION = "a" * 40


def fixture(root, *, wrong_shape=False, missing=False, config=None):
    base = root / "base.safetensors"
    save_file({"proj.weight": np.zeros((3, 5), dtype=np.float32)}, base)
    name = "base_model.model." + ("missing" if missing else "proj")
    save_file(
        {
            name + ".lora_A.weight": np.zeros((2, 5), dtype=np.float16),
            name + ".lora_B.weight": np.ones((4 if wrong_shape else 3, 2), dtype=np.float16),
        },
        root / "adapter_model.safetensors",
    )
    (root / "adapter_config.json").write_text(
        json.dumps(
            {
                "peft_type": "LORA",
                "base_model_name_or_path": "example/model",
                "revision": REVISION,
                "r": 2,
                "lora_alpha": 4,
                "target_modules": ["proj"],
                "bias": "none",
                **(config or {}),
            }
        )
    )
    return base, hashlib.sha256(base.read_bytes()).hexdigest()


def admit(path, root, pin):
    return admit_adapter(
        path, root, base_repo="example/model", base_revision=REVISION, base_sha256=pin
    )


def test_actual_dimensions_and_dtype_bytes(tmp_path):
    path, pin = fixture(tmp_path)
    result = admit(path, tmp_path, pin)
    assert result.tensor_bytes == 2 * (2 * 5 + 3 * 2)
    assert result.targets == ("proj",)
    assert result.scale == 2
    assert result.base_sha256 == pin
    assert result.replay_requirement() == {
        "model": pin,
        "adapter": f"{result.adapter_sha256}:{result.config_sha256}",
        "rank": 2,
        "tensor_bytes": 32,
    }
    assert (
        result.adapter_sha256
        == hashlib.sha256((tmp_path / "adapter_model.safetensors").read_bytes()).hexdigest()
    )


@pytest.mark.parametrize(
    "kwargs",
    [
        {"wrong_shape": True},
        {"missing": True},
        {"config": {"revision": "main"}},
        {"config": {"use_dora": True}},
        {"config": {"layers_to_transform": 0}},
        {"config": {"arrow_config": {}}},
        {"config": {"init_lora_weights": "mica"}},
        {"config": {"lora_dropout": 1.1}},
        {"config": {"lora_dropout": "0.0"}},
        {"config": {"rank_pattern": {"proj": 1}}},
        {"config": {"target_modules": ["proj", "absent"]}},
    ],
)
def test_reject_incompatible(tmp_path, kwargs):
    path, pin = fixture(tmp_path, **kwargs)
    with pytest.raises(ManifestError):
        admit(path, tmp_path, pin)


def test_wrong_base_digest(tmp_path):
    path, _ = fixture(tmp_path)
    with pytest.raises(ManifestError, match="SHA-256"):
        admit(path, tmp_path, "0" * 64)


def test_stored_adapter_load_sizes_exclude_the_resident_base(tmp_path):
    from chimeraforge.replay import ReplayError, stored_adapter
    from chimeraforge.weightspace import add_variant

    base, pin = fixture(tmp_path)
    admission = admit(base, tmp_path, pin)
    store = tmp_path / "variants.db"
    manifest = tmp_path / "manifest.json"
    members = []
    for path, role in [
        (base, "base"),
        (tmp_path / "adapter_model.safetensors", "adapter"),
        (tmp_path / "adapter_config.json", "config"),
    ]:
        raw = path.read_bytes()
        members.append(
            dict(
                path=path.name,
                role=role,
                size_bytes=len(raw),
                sha256=hashlib.sha256(raw).hexdigest(),
                phases=["load"],
            )
        )
    data = dict(
        schema="weightspace-manifest/v1",
        codec={"id": "example-v1", "exact": True, "parameters": {}},
        files=members,
        tensors=[],
        identities={"target": admission.adapter_sha256},
    )
    manifest.write_text(json.dumps(data))
    receipt = add_variant(store, manifest)
    entry = stored_adapter(store, receipt["manifest_sha256"], admission, transfer_ns=7)
    assert entry == {
        "id": receipt["manifest_sha256"],
        "model": pin,
        "tensor_bytes": 32,
        "cold_transfer_bytes": receipt["cold_transfer_bytes"] - base.stat().st_size,
        "transfer_ns": 7,
    }
    members.pop()
    manifest.write_text(json.dumps(data))
    incomplete = add_variant(store, manifest)
    with pytest.raises(ReplayError, match="objects"):
        stored_adapter(store, incomplete["manifest_sha256"], admission, transfer_ns=None)
