"""Run each half under its separately installed wheel and check a hand-counted capacity boundary."""

import json
from pathlib import Path
import sys


def produce(root):
    import numpy as np
    from quantfit.weightspace import decode, encode

    for n in (4, 20):
        directory = root / str(n)
        directory.mkdir(parents=True)
        base = {"weight": np.zeros(n, dtype="<f4")}
        target = {"weight": np.arange(n, dtype="<f4")}
        encode(base, target, directory / "bundle")
        decode(base, directory / "bundle/manifest.json", directory / "materialized.safetensors")


def consume(root):
    from chimeraforge.weightspace import ManifestError, plan_weights, replay_weight_plan

    for n in (4, 20):
        directory = root / str(n)
        manifest = directory / "bundle/manifest.json"
        weights = directory / "materialized.safetensors"
        planned = plan_weights(
            manifest, capacity_bytes=64, materialized=weights, overhead_bound_bytes=8
        )
        assert planned["materialized_weight_bytes"] == 4 * n
        assert planned["admission"] == ("fits" if n == 4 else "exceeds")
        saved = directory / "plan.json"
        saved.write_text(json.dumps(planned))
        assert replay_weight_plan(saved, manifest, materialized=weights) == planned
        blob = next(f for f in json.loads(manifest.read_bytes())["files"] if f["role"] == "payload")
        payload = manifest.parent / blob["path"]
        raw = bytearray(payload.read_bytes())
        raw[-1] ^= 1
        payload.write_bytes(raw)
        try:
            replay_weight_plan(saved, manifest, materialized=weights)
        except ManifestError:
            pass
        else:
            raise AssertionError("modified payload was accepted")


if __name__ == "__main__":
    {"produce": produce, "consume": consume}[sys.argv[1]](Path(sys.argv[2]))
