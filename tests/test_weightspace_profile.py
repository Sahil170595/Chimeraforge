"""Observe real worker lifetimes and separately trace the actual function calls."""

import hashlib
import json
import sys
import time

import pytest

from chimeraforge.weightspace import ManifestError, profile_recipient
from chimeraforge.weightspace._profile_worker import measure
from test_weightspace_plan import recipient


def test_fresh_workers_and_phase_trace(tmp_path, monkeypatch):
    manifest = recipient(tmp_path / "src", monkeypatch)
    log = tmp_path / "events.jsonl"
    result = profile_recipient(manifest, "alpha beta", cold_runs=2, warm_calls=2, event_log=log)
    assert result["input_sha256"] == hashlib.sha256(b"alpha beta").hexdigest()
    samples = result["samples"]
    assert len({s["worker_pid"] for s in samples}) == 2
    rows = [json.loads(line) for line in log.read_text().splitlines()]
    for i, sample in enumerate(samples):
        events = [r for r in rows if r["run"] == i]
        assert [r["phase"] for r in events] == ["stage", "load", "first", "warm", "warm"]
        assert {r["pid"] for r in events} == {sample["worker_pid"]}
        assert [e["end_ns"] - e["start_ns"] for e in events] == [
            sample["stage_ns"],
            sample["load_ns"],
            sample["first_inference_ns"],
            *sample["warm_inference_ns"],
        ]
        assert all(e["end_ns"] <= f["start_ns"] for e, f in zip(events, events[1:]))
        assert sample["cold_elapsed_ns"] >= sum(
            [sample["stage_ns"], sample["load_ns"], sample["first_inference_ns"]]
        )
        assert sample["peak_rss_bytes"] > 0
    assert result["distributions"]["warm_inference_ns"]["count"] == 4
    with pytest.raises(ManifestError):
        profile_recipient(manifest, "alpha", cold_runs=0)


def test_actual_function_calls_match_worker_phases(tmp_path, monkeypatch):
    manifest = recipient(tmp_path / "src", monkeypatch)
    seen = []

    def observe(frame, event, arg):
        if event == "call" and frame.f_globals.get("__name__", "").startswith(
            "chimeraforge.weightspace."
        ):
            if frame.f_code.co_name in {"stage_bundle", "load_recipient", "predict"}:
                seen.append(frame.f_code.co_name)

    sys.setprofile(observe)
    try:
        run = measure(
            dict(
                manifest=str(manifest),
                expected_sha256=None,
                text="alpha",
                warm_calls=2,
                run=0,
                start_ns=time.perf_counter_ns(),
            )
        )
    finally:
        sys.setprofile(None)
    assert seen == ["stage_bundle", "load_recipient", "predict", "predict", "predict"]
    assert [e["phase"] for e in run["events"]] == ["stage", "load", "first", "warm", "warm"]
