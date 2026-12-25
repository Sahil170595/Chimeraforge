"""Check exact live page accounting independently of the implementation's prefix index."""

from copy import deepcopy
import json
from pathlib import Path
import random

import pytest
from typer.testing import CliRunner

from chimeraforge.cli import app
from chimeraforge.replay import ReplayError, replay_prefix_pages

EXAMPLE = Path(__file__).parents[1] / "examples/replay/prefix-pages.json"


def trace():
    return json.loads(EXAMPLE.read_bytes())


def test_live_prefixes_and_private_tails():
    report = replay_prefix_pages(EXAMPLE)
    assert [r["pages"] for r in report["timeline"]] == [2, 3, 3, 2, 4, 4, 3, 0]
    assert [r["saved_pages"] for r in report["timeline"]] == [0, 1, 1, 2, 3, 1, 0, 0]
    assert report["peak_pages"] == 4
    assert report["peak_bytes"] == 128
    assert report["peak_event"] == 4
    assert report["final_pages"] == 0
    assert report["peak_private_bytes"] == 224
    assert report == replay_prefix_pages(trace())
    result = CliRunner().invoke(app, ["replay", "prefix-pages", str(EXAMPLE)])
    assert result.exit_code == 0
    assert json.loads(result.stdout) == report


@pytest.mark.parametrize("field", ["model", "adapter", "namespace"])
def test_no_cross_boundary_sharing(field):
    data = trace()
    data["events"][1][field] = "other"
    assert [r["pages"] for r in replay_prefix_pages(data)["timeline"]][:4] == [2, 4, 4, 4]


def test_linearized_interleavings_against_naive_token_prefix_sets():
    rng = random.Random(0)
    events, expected, active = [], [], {}
    for step in range(350):
        if not active or rng.random() < 0.25:
            name = str(step)
            event = dict(trace()["events"][0], id=name, adapter=rng.choice([None, "lora"]))
            active[name] = (event["adapter"], [])
        else:
            name = rng.choice(list(active))
            event = {"op": rng.choice(["append", "release"]), "id": name}
        if event["op"] == "release":
            del active[name]
        else:
            event["tokens"] = rng.choices(range(2), k=rng.randrange(1, 8))
            active[name][1].extend(event["tokens"])
        events.append(dict(event, at_ms=step))
        full = {
            (adapter, tuple(tokens[:i]))
            for adapter, tokens in active.values()
            for i in range(3, len(tokens) + 1, 3)
        }
        expected.append(len(full) + sum(bool(len(t) % 3) for _, t in active.values()))
    report = replay_prefix_pages({"events": events, "page_tokens": 3, "bytes_per_token": 8})
    assert [r["pages"] for r in report["timeline"]] == expected
    assert report["peak_bytes"] == max(expected) * 24
    assert report["final_pages"] == expected[-1]


@pytest.mark.parametrize(
    "key, value",
    [
        ("bytes_per_token", 0),
        ("page_tokens", True),
        ("page_tokens", 1.5),
        ("unused", 2),
        ("events", []),
        ("events", [{}]),
        ("events", "bad"),
    ],
)
def test_bad_documents(key, value):
    with pytest.raises(ReplayError):
        replay_prefix_pages({**trace(), key: value})


@pytest.mark.parametrize(
    "index, patch",
    [
        (0, {"id": ""}),
        (0, {"model": " "}),
        (0, {"tokens": [True]}),
        (0, {"tokens": []}),
        (0, {"tokens": [-1]}),
        (0, {"adapter": 2}),
        (1, {"id": "a"}),
        (2, {"at_ms": 0}),
        (2, {"id": "missing"}),
        (2, {"op": "drop"}),
        (6, {"id": "b"}),
        (7, {"tokens": [1]}),
    ],
)
def test_bad_event(index, patch):
    data = trace()
    original = deepcopy(data)
    data["events"][index].update(patch)
    with pytest.raises(ReplayError, match="event"):
        replay_prefix_pages(data)
    assert trace() == original


def test_cli_rejects_duplicate_keys_and_missing_file(tmp_path):
    source = tmp_path / "trace.json"
    for text in (None, '{"events":[],"events":[]}', "[]", "{"):
        if text is not None:
            source.write_text(text)
        result = CliRunner().invoke(app, ["replay", "prefix-pages", str(source)])
        assert result.exit_code == 1
        assert json.loads(result.stdout)["error"]
