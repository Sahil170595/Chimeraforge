"""Distribution of cold and warm costs from real isolated recipient workers."""

from __future__ import annotations

import hashlib
import json
import math
from pathlib import Path
import statistics
import subprocess
import sys
from time import perf_counter_ns

from .manifest import ManifestError


def _distribution(values):
    ordered = sorted(values)
    return {
        "count": len(values),
        "min": ordered[0],
        "median": statistics.median(ordered),
        "p95": ordered[math.ceil(0.95 * len(ordered)) - 1],
        "max": ordered[-1],
    }


def runtime_digest(runtime: dict) -> str:
    return hashlib.sha256(
        json.dumps(runtime, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()
    ).hexdigest()


def profile_recipient(
    manifest: str | Path,
    text: str,
    *,
    cold_runs: int = 3,
    warm_calls: int = 3,
    expected_sha256: str | None = None,
    event_log: str | Path | None = None,
) -> dict:
    """Stage, load and run one fresh worker per cold sample, observing its lifetime peak RSS."""
    if type(cold_runs) is not int or not 1 <= cold_runs <= 20:
        raise ManifestError("cold_runs must be an integer from 1 through 20")
    if type(warm_calls) is not int or not 1 <= warm_calls <= 100:
        raise ManifestError("warm_calls must be an integer from 1 through 100")
    if not isinstance(text, str) or len(text.encode("utf-8")) > 65536:
        raise ManifestError("text must be a string of at most 65536 UTF-8 bytes")
    samples, events = [], []
    metadata = None
    for run in range(cold_runs):
        request = {
            "manifest": str(Path(manifest).resolve()),
            "text": text,
            "run": run,
            "expected_sha256": expected_sha256,
            "warm_calls": warm_calls,
        }
        request["start_ns"] = perf_counter_ns()
        try:
            completed = subprocess.run(
                [sys.executable, "-I", "-m", "chimeraforge.weightspace._profile_worker"],
                input=json.dumps(request).encode(),
                capture_output=True,
                timeout=120,
                check=False,
            )
        except (OSError, subprocess.TimeoutExpired) as exc:
            raise ManifestError("unable to complete cold profile worker") from exc
        if completed.returncode:
            raise ManifestError(
                completed.stderr.decode(errors="replace").strip() or "cold profile worker failed"
            )
        result = json.loads(completed.stdout)
        samples.append(result.pop("sample"))
        events.extend(result.pop("events"))
        if metadata is not None and result != metadata:
            raise ManifestError("artifact or runtime identity changed during profiling")
        metadata = result
        expected_sha256 = result["manifest_sha256"]
    assert metadata is not None
    if event_log is not None:
        try:
            with Path(event_log).open("x", encoding="utf-8") as output:
                for event in events:
                    output.write(json.dumps(event) + "\n")
        except OSError as exc:
            raise ManifestError("event log requires a writable new file") from exc
    distributions = {
        key: _distribution([s[key] for s in samples])
        for key in (
            "stage_ns",
            "load_ns",
            "first_inference_ns",
            "peak_rss_bytes",
            "cold_elapsed_ns",
        )
    }
    distributions["warm_inference_ns"] = _distribution(
        [n for s in samples for n in s["warm_inference_ns"]]
    )
    return {
        "schema": "weightspace-recipient-profile/v1",
        "input_sha256": hashlib.sha256(text.encode("utf-8")).hexdigest(),
        **metadata,
        "runtime_sha256": runtime_digest(metadata["runtime"]),
        "clock": "perf_counter_ns",
        "samples": samples,
        "distributions": distributions,
    }
