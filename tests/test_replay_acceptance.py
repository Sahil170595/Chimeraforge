"""Native Prometheus counter deltas must agree with independent raw draft data."""

from copy import deepcopy
import json
from pathlib import Path

import pytest

from chimeraforge.replay import ReplayError, replay_acceptance

ROOT = Path(__file__).parents[1] / "examples"
CAPTURE = ROOT / "replay/acceptance.json"
STEPS = ROOT / "speculation/steps.json"


def _capture():
    return json.loads(CAPTURE.read_bytes())


def test_native_capture_matches_raw_steps_with_nonzero_baseline():
    native = replay_acceptance(CAPTURE)
    raw = replay_acceptance(STEPS)
    assert (native["drafts"], native["proposed"], native["accepted"]) == (5, 20, 9)
    assert (
        native["positions"]
        == raw["positions"]
        == [
            dict(position=i, proposed=5, accepted=hits, survival=hits / 5)
            for i, hits in enumerate([4, 3, 1, 1], 1)
        ]
    )


def test_variable_proposals_have_independent_denominators():
    data = dict(
        source="steps/v1",
        records=[dict(proposed=n, accepted=k) for n, k in [(1, 0), (4, 2), (2, 2), (3, 1)]],
    )
    result = replay_acceptance(data)
    assert [r["proposed"] for r in result["positions"]] == [4, 3, 2, 1]
    assert [r["accepted"] for r in result["positions"]] == [3, 2, 0, 0]
    assert [r["survival"] for r in result["positions"]] == [0.75, 2 / 3, 0, 0]


def _set(data, name, value, pos=None, index=1):
    for row in data["records"][index]["metrics"]:
        if row["name"] == "vllm:spec_decode_num_" + name and row["labels"].get("position") == pos:
            row["value"] = value
            return
    raise AssertionError("missing sample")


def test_reset_even_if_counters_recovered():
    data = _capture()
    data["records"][1]["metrics"][1]["value"] += 0.001
    with pytest.raises(ReplayError, match="reset"):
        replay_acceptance(data)


@pytest.mark.parametrize(
    "name,value,pos",
    [
        ("drafts_total", 0, None),
        ("drafts_total", 6.5, None),
        ("draft_tokens_total", 23, None),
        ("accepted_tokens_total", 11, None),
        ("accepted_tokens_per_pos_total", 0, "0"),
        ("accepted_tokens_per_pos_total", 5, "2"),
        ("accepted_tokens_per_pos_total", 7, "0"),
        ("drafts_total", True, None),
        ("draft_tokens_total", float("nan"), None),
        ("drafts_total", 2**53, None),
        ("drafts_created", float("inf"), None),
    ],
)
def test_counter_drift(name, value, pos):
    data = _capture()
    _set(data, name, value, pos)
    with pytest.raises(ReplayError):
        replay_acceptance(data)


def test_inconsistent_delta_despite_valid_monotone_snapshots():
    data = _capture()
    # Window has accepted positions [2,3,1,1] despite monotone snapshots.
    _set(data, "accepted_tokens_per_pos_total", 3, "0")
    _set(data, "accepted_tokens_total", 8)
    with pytest.raises(ReplayError):
        replay_acceptance(data)


@pytest.mark.parametrize(
    "mutation",
    ["missing", "duplicate", "engine", "model", "zero", "timestamp", "missing_created", "position"],
)
def test_bad_identity_or_observation(mutation):
    data = _capture()
    before, after = data["records"]
    rows = after["metrics"]
    if mutation == "missing":
        rows.pop(0)
    elif mutation == "duplicate":
        rows.append(deepcopy(rows[0]))
    elif mutation == "engine":
        rows[0]["labels"]["engine"] = "9"
    elif mutation == "model":
        for row in rows:
            row["labels"]["model_name"] = "other"
    elif mutation == "zero":
        after["metrics"] = deepcopy(before["metrics"])
    elif mutation == "timestamp":
        after["at_ms"] = before["at_ms"]
    elif mutation == "position":
        rows[-1]["labels"]["position"] = "01"
    else:
        for snap in data["records"]:
            snap["metrics"].pop(1)
    with pytest.raises(ReplayError):
        replay_acceptance(data)


@pytest.mark.parametrize(
    "proposed,accepted", [(0, 0), (1, 2), (2, -1), (False, 0), (3, 1.0), (2**62, 0)]
)
def test_invalid_steps(proposed, accepted):
    with pytest.raises(ReplayError):
        replay_acceptance(
            dict(source="steps/v1", records=[dict(proposed=proposed, accepted=accepted)])
        )


def test_unknown_source():
    with pytest.raises(ReplayError):
        replay_acceptance(dict(source="vllm/latest", records=[]))


def test_zero_match_draft_still_needs_a_proposal_in_prior_snapshot():
    data = _capture()
    for snapshot in data["records"]:
        for row in snapshot["metrics"]:
            if row["name"].endswith("_drafts_total"):
                row["value"] += 1
            elif row["name"].endswith("_accepted_tokens_total"):
                row["value"] += 3
            elif row["name"].endswith("_pos_total") and row["labels"]["position"] != "0":
                row["value"] += 1
    # The delta still contains five full drafts. The baseline now claims two
    # drafts, one accepting all four tokens and one without any proposals.
    with pytest.raises(ReplayError, match="impossible"):
        replay_acceptance(data)
