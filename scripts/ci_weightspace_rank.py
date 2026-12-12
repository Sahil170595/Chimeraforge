"""Exercise the installed ranker with actual decompression, CPU inference and task observations."""

from __future__ import annotations

import gzip
import hashlib
import json
import shutil
from pathlib import Path
import subprocess
import sys
import tempfile
from time import perf_counter_ns

import numpy as np
from safetensors.numpy import load_file, save_file

from chimeraforge.weightspace import profile_recipient, verify_bundle, verify_recipient


MIB = 1024 * 1024
RECIPIENT_OVERHEAD_BYTES = 128 * MIB
DENSE_OVERHEAD_BYTES = 512 * MIB
DENSE_COLUMNS = 20 * MIB


def sha(data):
    return hashlib.sha256(data).hexdigest()


def write(path, record):
    path.write_text(json.dumps(record), encoding="utf-8")
    return str(path)


def dense_worker(directory):
    # The dense classifier uses a count vector as wide as its materialized weights.
    started = perf_counter_ns()
    with tempfile.TemporaryDirectory() as scratch:
        decoded = Path(scratch) / "weights.safetensors"
        with gzip.open(directory / "payload.gz", "rb") as source, decoded.open("wb") as output:
            shutil.copyfileobj(source, output, length=MIB)
        staged = perf_counter_ns()
        weights = load_file(decoded)["weight"]
        loaded = perf_counter_ns()
        features = np.zeros(weights.shape[1], dtype="<f4")
        features[0] = 1  # input is the word "alpha"
        label = int(np.argmax(weights @ features))
        inferred = perf_counter_ns()
        from chimeraforge.weightspace._profile_worker import _peak_rss

        peak, _ = _peak_rss()
    return {
        "stage_ns": staged - started,
        "load_ns": loaded - staged,
        "first_inference_ns": inferred - loaded,
        "finished_ns": inferred,
        "class_index": label,
        "peak_rss_bytes": peak,
    }


def exercise(directory):
    source = directory / "recipient"
    subprocess.run(
        [
            sys.executable,
            Path(__file__).resolve().parents[1] / "examples/weightspace/build_recipient.py",
            source,
        ],
        check=True,
    )
    recipient = source / "manifest.json"
    profile = profile_recipient(recipient, "alpha", cold_runs=2, warm_calls=2)
    tight_capacity = RECIPIENT_OVERHEAD_BYTES + 512
    assert max(s["peak_rss_bytes"] for s in profile["samples"]) <= RECIPIENT_OVERHEAD_BYTES + 24
    dataset = [("alpha", 0), ("alpha alpha", 1)]
    task = {
        "id": "two-class",
        "dataset_sha256": sha(json.dumps(dataset).encode()),
        "metric": "accuracy",
        "direction": "maximize",
    }
    score = sum(
        verify_recipient(recipient, text).class_index == label for text, label in dataset
    ) / len(dataset)
    assert score == 1
    quality = {
        "schema": "weightspace-quality/v1",
        "task": task,
        "score": score,
        "manifest_sha256": profile["manifest_sha256"],
        "target_sha256": profile["target_sha256"],
    }
    small = {
        "id": "recipient",
        "manifest": str(recipient),
        "profile": write(directory / "small-profile.json", profile),
        "quality": write(directory / "small-quality.json", quality),
        "overhead_bound_bytes": RECIPIENT_OVERHEAD_BYTES,
    }

    array = np.zeros((2, DENSE_COLUMNS), dtype="<f4")
    decoded = directory / "dense.safetensors"
    save_file({"weight": array}, str(decoded))
    with decoded.open("rb") as source, gzip.open(directory / "payload.gz", "wb") as output:
        shutil.copyfileobj(source, output, length=MIB)
    payload = (directory / "payload.gz").read_bytes()
    assert len(payload) < tight_capacity < array.nbytes
    tensors = [{"name": "weight", "dtype": "F32", "shape": list(array.shape), "sha256": sha(array)}]
    identity = sha(json.dumps(tensors, sort_keys=True, separators=(",", ":")).encode())
    dense_manifest = write(
        directory / "dense.json",
        {
            "schema": "weightspace-manifest/v1",
            "codec": {"id": "gzip-safetensors-v1", "exact": True, "parameters": {}},
            "identities": {"target": identity},
            "files": [
                {
                    "path": "payload.gz",
                    "size_bytes": len(payload),
                    "sha256": sha(payload),
                    "phases": ["decode"],
                    "role": "payload",
                }
            ],
            "tensors": tensors,
        },
    )
    verified = verify_bundle(dense_manifest)
    start = perf_counter_ns()
    sample = json.loads(
        subprocess.check_output([sys.executable, "-I", __file__, "dense", directory])
    )
    sample["cold_elapsed_ns"] = sample.pop("finished_ns") - start
    assert sample.pop("class_index") == 0
    assert sample["peak_rss_bytes"] <= array.nbytes + DENSE_OVERHEAD_BYTES
    assert DENSE_COLUMNS * array.itemsize <= DENSE_OVERHEAD_BYTES
    dense_profile = {k: profile[k] for k in ("runtime", "runtime_sha256", "clock", "input_sha256")}
    with decoded.open("rb") as stream:
        materialized_sha = hashlib.file_digest(stream, "sha256").hexdigest()
    dense_profile.update(
        schema="weightspace-materialized-profile/v1",
        manifest_sha256=verified.manifest_sha256,
        target_sha256=identity,
        materialized_sha256=materialized_sha,
        samples=[sample],
    )
    weights = load_file(decoded)["weight"]
    dense_correct = 0
    for text, label in dataset:
        vector = np.zeros(weights.shape[1], dtype="<f4")
        vector[0] = text.split().count("alpha")
        dense_correct += int(np.argmax(weights @ vector)) == label
    dense_quality = {
        **quality,
        "manifest_sha256": verified.manifest_sha256,
        "target_sha256": identity,
        "score": dense_correct / len(dataset),
    }
    dense = {
        "id": "dense",
        "manifest": dense_manifest,
        "materialized": str(decoded),
        "overhead_bound_bytes": DENSE_OVERHEAD_BYTES,
        "profile": write(directory / "dense-profile.json", dense_profile),
        "quality": write(directory / "dense-quality.json", dense_quality),
    }
    wrong_task = {**quality, "task": {**task, "metric": "precision"}}
    candidates = [
        dense,
        {**small, "id": "unmeasured", "quality": None},
        {**small, "id": "other-task", "quality": write(directory / "other.json", wrong_task)},
        small,
    ]
    spec = {
        "schema": "weightspace-rank/v1",
        "candidates": candidates,
        "capacity_bytes": tight_capacity,
        "quality_threshold": 0.5,
        "runtime_sha256": profile["runtime_sha256"],
        "input_sha256": profile["input_sha256"],
        "task": task,
    }
    path = write(directory / "rank.json", spec)

    def rank():
        return json.loads(
            subprocess.check_output(
                [sys.executable, "-I", "-m", "chimeraforge", "weightspace", "rank", path]
            )
        )

    result = rank()
    assert result["winner"] == "recipient" and result["ranked"] == ["recipient"]
    reasons = {c["id"]: c["reasons"] for c in result["candidates"]}
    assert reasons == {
        "dense": ["capacity_exceeded"],
        "unmeasured": ["missing_quality"],
        "other-task": ["task_mismatch"],
        "recipient": [],
    }, reasons
    spec["capacity_bytes"] = array.nbytes + DENSE_OVERHEAD_BYTES
    write(Path(path), spec)
    assert rank()["ranked"] == ["recipient", "dense"]
    print(
        json.dumps(
            {
                "tight_capacity_bytes": tight_capacity,
                "dense_transfer_bytes": len(payload),
                "dense_weight_bytes": array.nbytes,
                "dense_peak_rss_bytes": sample["peak_rss_bytes"],
                "recipient_peak_rss_bytes": max(s["peak_rss_bytes"] for s in profile["samples"]),
                "winner": result["winner"],
            }
        )
    )


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "dense":
        print(json.dumps(dense_worker(Path(sys.argv[2]))))
    else:
        with tempfile.TemporaryDirectory() as directory:
            exercise(Path(directory))
