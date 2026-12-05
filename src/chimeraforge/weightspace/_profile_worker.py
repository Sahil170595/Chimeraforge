"""Measure one cold recipient in this process. Used by the public offline profiler."""

from __future__ import annotations

from importlib.metadata import version
import json
import os
from pathlib import Path
import platform
import sys
import tempfile
from time import perf_counter_ns

from .serving import load_recipient
from .staging import stage_bundle


def _peak_rss():
    if sys.platform == "win32":
        import psutil

        return psutil.Process().memory_info().peak_wset, "Windows PeakWorkingSetSize"
    import resource

    value = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    return (value if sys.platform == "darwin" else value * 1024), "getrusage(RUSAGE_SELF).ru_maxrss"


def _runtime():
    cpu = platform.processor()
    cpuinfo = Path("/proc/cpuinfo")
    if sys.platform.startswith("linux") and cpuinfo.is_file():
        for line in cpuinfo.read_text(errors="replace").splitlines():
            key, _, value = line.partition(":")
            if key.strip() in {"model name", "Hardware"}:
                cpu = value.strip()
                break
    return {
        "system": platform.system(),
        "system_release": platform.release(),
        "machine": platform.machine(),
        "processor": cpu,
        "logical_cpus": os.cpu_count(),
        "python": platform.python_version(),
        "implementation": platform.python_implementation(),
        "packages": {
            name: version(name) for name in ("chimeraforge", "numpy", "safetensors", "psutil")
        },
        "thread_environment": {
            k: os.environ.get(k)
            for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS")
        },
    }


def measure(request):
    events = []
    pid = os.getpid()

    def timed(phase, function, *args, **kwargs):
        start = perf_counter_ns()
        result = function(*args, **kwargs)
        end = perf_counter_ns()
        events.append(
            {"phase": phase, "start_ns": start, "end_ns": end, "pid": pid, "run": request["run"]}
        )
        return result, end - start

    with tempfile.TemporaryDirectory(prefix="chimeraforge-profile-") as scratch:
        staged, stage_ns = timed(
            "stage",
            stage_bundle,
            request["manifest"],
            Path(scratch) / "runtime",
            expected_sha256=request["expected_sha256"],
        )
        manifest = Path(staged.directory) / "manifest.json"
        model, load_ns = timed(
            "load", load_recipient, manifest, expected_sha256=staged.manifest_sha256
        )
        first, first_ns = timed("first", model.predict, request["text"])
        cold_ns = events[-1]["end_ns"] - request["start_ns"]
        warm_ns = []
        for _ in range(request["warm_calls"]):
            prediction, duration = timed("warm", model.predict, request["text"])
            if (prediction["class_index"], prediction["logits"]) != (
                first["class_index"],
                first["logits"],
            ):
                raise ValueError("recipient prediction changed between calls")
            warm_ns.append(duration)
        peak, method = _peak_rss()
        from .manifest import _load_json

        target_sha = _load_json(manifest.read_bytes())["identities"]["target"]
    return {
        "manifest_sha256": staged.source_manifest_sha256,
        "staged_manifest_sha256": staged.manifest_sha256,
        "target_sha256": target_sha,
        "runtime": _runtime(),
        "peak_rss_method": method,
        "sample": {
            "worker_pid": pid,
            "stage_ns": stage_ns,
            "load_ns": load_ns,
            "first_inference_ns": first_ns,
            "warm_inference_ns": warm_ns,
            "peak_rss_bytes": peak,
            "cold_elapsed_ns": cold_ns,
        },
        "events": events,
    }


if __name__ == "__main__":
    try:
        print(json.dumps(measure(json.load(sys.stdin)), allow_nan=False))
    except (ImportError, OSError, ValueError) as exc:
        print(str(exc), file=sys.stderr)
        sys.exit(1)
