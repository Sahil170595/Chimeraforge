"""Export and run a staged, digest-pinned linear recipient over loopback HTTP."""

from __future__ import annotations

from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
import tempfile

from ._recipient_worker import LoadedRecipient
from .manifest import ManifestError, _digest, _load_json
from .recipient import _request
from .staging import _verify_generation, stage_bundle

MAX_REQUEST_BYTES = 64 * 1024
CONTAINER_PORT = 8080


def load_recipient(manifest: str | Path, *, expected_sha256: str) -> LoadedRecipient:
    """Verify a closed generation and load its weights once."""
    path = Path(manifest)
    digest = _digest(expected_sha256, "staged manifest")
    if path.name != "manifest.json":
        raise ManifestError("a staged generation requires manifest.json")
    try:
        _verify_generation(path, digest)
        request, _, _ = _request(path.parent, digest)
        return LoadedRecipient(request)
    except ImportError as exc:
        raise ManifestError("install chimeraforge[weightspace] for recipient inference") from exc
    except (OSError, ValueError) as exc:
        raise ManifestError(str(exc)) from exc


def export_recipient_compose(
    manifest: str | Path,
    destination: str | Path,
    *,
    image: str,
    port: int = CONTAINER_PORT,
    expected_sha256: str | None = None,
) -> dict:
    """Publish Compose and the exact serving generation as one new directory."""
    from chimeraforge.deploy import _image

    try:
        image = _image(image)
    except ValueError as exc:
        raise ManifestError(str(exc)) from exc
    if type(port) is not int or not 1 <= port <= 65535:
        raise ManifestError("invalid published port")
    destination = Path(destination).absolute()
    source = Path(manifest).resolve()
    if (
        destination.exists()
        or source.is_relative_to(destination.resolve())
        or destination.resolve().is_relative_to(source.parent)
    ):
        raise ManifestError("export requires a new destination outside the source bundle")
    try:
        destination.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(prefix=".recipient-", dir=destination.parent) as temporary:
            export = Path(temporary) / "export"
            staged = stage_bundle(source, export / "runtime", expected_sha256=expected_sha256)
            path = Path(staged.directory)
            load_recipient(path / "manifest.json", expected_sha256=staged.manifest_sha256)
            service = {
                "image": image,
                "entrypoint": ["chimeraforge"],
                "command": [
                    "weightspace",
                    "serve",
                    "/bundle/manifest.json",
                    "--expected-sha256",
                    staged.manifest_sha256,
                    "--host",
                    "0.0.0.0",
                    "--port",
                    str(CONTAINER_PORT),
                ],
                "ports": [f"127.0.0.1:{port}:{CONTAINER_PORT}"],
                "read_only": True,
                "volumes": [
                    {
                        "type": "bind",
                        "source": "./" + path.relative_to(export).as_posix(),
                        "target": "/bundle",
                        "read_only": True,
                        "bind": {"create_host_path": False},
                    }
                ],
            }
            (export / "compose.yaml").write_text(
                json.dumps({"services": {"recipient": service}}, indent=2) + "\n", encoding="utf-8"
            )
            export.rename(destination)
    except OSError as exc:
        raise ManifestError("cannot publish CPU recipient deployment") from exc
    return {
        "manifest_sha256": staged.manifest_sha256,
        "source_manifest_sha256": staged.source_manifest_sha256,
        "compose": str(destination / "compose.yaml"),
    }


def serve_recipient(
    manifest: str | Path,
    *,
    expected_sha256: str,
    host: str = "127.0.0.1",
    port: int = CONTAINER_PORT,
) -> None:
    """Serve the verified, loaded CPU classifier until the server is stopped."""
    model = load_recipient(manifest, expected_sha256=expected_sha256)
    if type(port) is not int or not 1 <= port <= 65535:
        raise ManifestError("invalid serving port")

    class Handler(BaseHTTPRequestHandler):
        timeout = 10

        def reply(self, status: int, obj: dict) -> None:
            data = json.dumps(obj, allow_nan=False).encode()
            self.send_response(status)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

        def do_GET(self) -> None:
            if self.path == "/health":
                self.reply(200, {"status": "ready", "manifest_sha256": expected_sha256})
            else:
                self.reply(404, {"error": "unknown route"})

        def do_POST(self) -> None:
            if self.path != "/predict":
                self.reply(404, {"error": "unknown route"})
                return
            try:
                size = int(self.headers.get("Content-Length", "-1"))
                if not 0 < size <= MAX_REQUEST_BYTES:
                    raise ValueError("invalid request size")
                request = _load_json(self.rfile.read(size))
                if (
                    not isinstance(request, dict)
                    or set(request) != {"text"}
                    or not isinstance(request["text"], str)
                ):
                    raise ValueError("expected a text string")
                prediction = model.predict(request["text"])
            except (ValueError, OSError) as exc:
                self.reply(400, {"error": str(exc)})
                return
            self.reply(
                200,
                {
                    "manifest_sha256": expected_sha256,
                    **{k: prediction[k] for k in ("class_index", "label", "logits")},
                },
            )

    try:
        with ThreadingHTTPServer((host, port), Handler) as server:
            server.serve_forever()
    except OSError as exc:
        raise ManifestError("unable to bind or run recipient service") from exc
