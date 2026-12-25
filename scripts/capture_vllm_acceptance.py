"""Regenerate the synthetic traffic capture with vLLM 0.11.2's pinned native counters."""

from __future__ import annotations

import ast
from dataclasses import dataclass, field
from hashlib import sha256
import json
from pathlib import Path
import sys
import time
from types import SimpleNamespace

import prometheus_client

# vllm-project/vllm@275de34170654274616082721348b7edd9741d32 vllm/v1/spec_decode/metrics.py
SOURCE_SHA256 = "3849a23b3e95d81a07c5a4ff6d78ff99e7f5ffdcf458d7cb9d464a2651b12170"
EXAMPLES = Path(__file__).resolve().parents[1] / "examples"


def _counters(path: Path):
    raw = path.read_bytes()
    if sha256(raw).hexdigest() != SOURCE_SHA256:
        raise ValueError("expected the pinned vLLM metrics source")
    # Compile only the original counter implementation. No engine, GPU or model
    # initialization is needed to observe a sequence of draft outcomes.
    tree = ast.parse(raw)
    tree.body = [
        node
        for node in tree.body
        if isinstance(node, (ast.ClassDef, ast.FunctionDef))
        and node.name in {"SpecDecodingStats", "SpecDecodingProm", "make_per_engine"}
    ]
    namespace = {
        "dataclass": dataclass,
        "field": field,
        "prometheus_client": prometheus_client,
        "__name__": __name__,
    }
    exec(compile(tree, str(path), "exec"), namespace)
    return namespace["SpecDecodingStats"], namespace["SpecDecodingProm"]


def _snapshot():
    return {
        "at_ms": time.time_ns() // 1_000_000,
        "metrics": [
            {"name": sample.name, "labels": sample.labels, "value": sample.value}
            for metric in prometheus_client.REGISTRY.collect()
            for sample in metric.samples
            if sample.name.startswith("vllm:spec_decode_")
        ],
    }


def main():
    stats, prom = _counters(Path(sys.argv[1]))
    trace = json.loads((EXAMPLES / "speculation/steps.json").read_bytes())
    depth = max(r["proposed"] for r in trace["records"])
    observer = prom(
        SimpleNamespace(num_speculative_tokens=depth),
        ["model_name", "engine"],
        {0: ["synthetic-draft", "0"]},
    )
    baseline = stats.new(depth)
    baseline.observe_draft(depth, 1)
    observer.observe(baseline)
    before = _snapshot()
    for row in trace["records"]:
        step = stats.new(depth)
        step.observe_draft(row["proposed"], row["accepted"])
        observer.observe(step)
    time.sleep(0.01)
    capture = {"source": "vllm/0.11.2", "records": [before, _snapshot()]}
    (EXAMPLES / "replay/acceptance.json").write_text(
        json.dumps(capture, indent=2) + "\n", encoding="utf-8"
    )


if __name__ == "__main__":
    main()
