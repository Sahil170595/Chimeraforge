"""Exercise the candidate wheel's exported CPU service through Docker Compose."""

from __future__ import annotations

import hashlib
import json
import socket
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import httpx

from chimeraforge.weightspace import verify_recipient


CHECKOUT = Path(__file__).resolve().parents[1]
IMAGE = "chimeraforge:ci"
STARTUP_SECONDS = 45
DOCKER_TIMEOUT_SECONDS = 90


def docker(*args: str) -> str:
    return subprocess.check_output(
        ["docker", *args], text=True, timeout=DOCKER_TIMEOUT_SECONDS
    ).strip()


def exercise(directory: Path) -> None:
    source = directory / "source"
    manifest = source / "manifest.json"
    subprocess.run(
        [sys.executable, CHECKOUT / "examples/weightspace/build_recipient.py", source], check=True
    )
    with socket.socket() as listener:
        listener.bind(("127.0.0.1", 0))
        port = listener.getsockname()[1]

    deployment = directory / "deployment"
    cli = Path(sys.executable).with_name("chimeraforge")
    subprocess.run(
        [
            cli,
            "weightspace",
            "export-compose",
            manifest,
            deployment,
            "--image",
            IMAGE,
            "--port",
            str(port),
        ],
        check=True,
        cwd=directory,
    )
    compose = ("compose", "--project-directory", str(deployment), "--project-name", directory.name)
    config = json.loads(docker(*compose, "config", "--format", "json"))
    ((service_name, service),) = config["services"].items()
    (mount,) = service["volumes"]
    assert service["image"] == IMAGE
    assert mount["type"] == "bind" and mount["read_only"] and mount["target"] == "/bundle", mount
    staged = Path(mount["source"]) / "manifest.json"
    assert staged.is_relative_to(deployment) and staged.is_file(), staged

    expected_digest = hashlib.sha256(staged.read_bytes()).hexdigest()
    try:
        docker(*compose, "up", "--detach", "--no-build", "--pull", "never")
        container = docker(*compose, "ps", "--all", "--quiet", service_name)
        assert container, "Compose did not create the recipient container"
        with httpx.Client(
            base_url=f"http://127.0.0.1:{port}", trust_env=False, timeout=5.0
        ) as client:
            deadline = time.monotonic() + STARTUP_SECONDS
            while True:
                try:
                    health = client.get("/health").raise_for_status().json()
                    assert health["manifest_sha256"] == expected_digest, health
                    break
                except httpx.TransportError:
                    if (
                        time.monotonic() >= deadline
                        or docker("inspect", "-f", "{{.State.Running}}", container) != "true"
                    ):
                        raise
                    time.sleep(0.25)
            # The fixture maps [alpha, beta] through [[1, 0], [2, -1]] and adds [0.5, -0.5].
            for text, expected in (("ALPHA alpha", [2.5, 3.5]), ("beta", [0.5, -1.5])):
                direct = verify_recipient(manifest, text)
                result = client.post("/predict", json={"text": text})
                result.raise_for_status()
                prediction = result.json()
                assert prediction["manifest_sha256"] == expected_digest, prediction
                assert prediction["logits"] == list(direct.logits) == expected, prediction
                assert (
                    prediction["label"] == direct.label
                    and prediction["class_index"] == direct.class_index
                )

        docker(*compose, "down")
        # Whitespace changes the pinned digest while preserving valid JSON and identical weights.
        with staged.open("ab") as stream:
            stream.write(b"\n")
        docker(*compose, "up", "--detach", "--no-build", "--pull", "never")
        container = docker(*compose, "ps", "--all", "--quiet", service_name)
        exit_code = docker("wait", container)
        logs = docker(*compose, "logs", "--no-color", service_name)
        assert int(exit_code) != 0 and "manifest sha-256 mismatch" in logs.lower(), logs
        print("Compose served both classes and rejected the modified manifest at startup.")
    except Exception:
        print(docker(*compose, "logs", "--no-color"), file=sys.stderr)
        raise
    finally:
        docker(*compose, "down", "--remove-orphans")


if __name__ == "__main__":
    with tempfile.TemporaryDirectory(prefix="cf-compose-") as scratch:
        exercise(Path(scratch))
