import json

import pytest

from chimeraforge.weightspace import ManifestError, export_recipient_compose, load_recipient
from test_weightspace_plan import recipient


def test_export_pins_generation_and_runs_same_model(tmp_path, monkeypatch):
    source = recipient(tmp_path / "source", monkeypatch)
    destination = tmp_path / "deploy"
    result = export_recipient_compose(source, destination, image="chimeraforge:ci", port=9876)
    config = json.loads((destination / "compose.yaml").read_bytes())
    service = config["services"]["recipient"]
    assert "deploy" not in service and service["ports"] == ["127.0.0.1:9876:8080"]
    mount = service["volumes"][0]
    assert mount["read_only"] and mount["target"] == "/bundle" and "generations/" in mount["source"]
    staged = destination / mount["source"] / "manifest.json"
    model = load_recipient(staged, expected_sha256=result["manifest_sha256"])
    assert model.predict("alpha beta")["logits"] == [1.5, 0.5]
    with pytest.raises(ManifestError):
        load_recipient(staged, expected_sha256="0" * 64)
    with pytest.raises(ManifestError):
        export_recipient_compose(source, destination, image="chimeraforge:ci")
