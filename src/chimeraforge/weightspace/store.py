"""A transactional local store of verified deployment objects shared across variants."""

from __future__ import annotations

from collections import Counter
from contextlib import closing, contextmanager
import hashlib
import json
from pathlib import Path
import sqlite3
import tempfile

from .manifest import (
    CHUNK_BYTES,
    MAX_MANIFEST_BYTES,
    ManifestError,
    _digest,
    _file,
    _load_json,
    _member,
    verify_bundle,
)


@contextmanager
def _database(path, *, write=False):
    uri = Path(path).resolve().as_uri() + ("?mode=rwc" if write else "?mode=ro")
    try:
        with closing(sqlite3.connect(uri, uri=True, timeout=60)) as conn, conn:
            conn.execute("BEGIN IMMEDIATE" if write else "BEGIN")
            if write:
                conn.execute(
                    "CREATE TABLE IF NOT EXISTS objects ("
                    "digest TEXT PRIMARY KEY, size INTEGER NOT NULL)"
                )
                conn.execute(
                    "CREATE TABLE IF NOT EXISTS chunks ("
                    "digest TEXT NOT NULL, seq INTEGER NOT NULL, "
                    "data BLOB NOT NULL, PRIMARY KEY(digest, seq))"
                )
                conn.execute(
                    "CREATE TABLE IF NOT EXISTS variants ("
                    "digest TEXT PRIMARY KEY, manifest BLOB NOT NULL)"
                )
            yield conn
    except (sqlite3.Error, OSError) as exc:
        raise ManifestError(f"weight store I/O failed: {exc}") from exc


def _read_object(conn, digest, size, output=None):
    actual = hashlib.sha256()
    total = 0
    for (chunk,) in conn.execute("SELECT data FROM chunks WHERE digest=? ORDER BY seq", (digest,)):
        actual.update(chunk)
        total += len(chunk)
        if output is not None:
            output.write(chunk)
    if total != size or actual.hexdigest() != digest:
        raise ManifestError(f"corrupt store object: {digest}")


def _insert_object(conn, root, item):
    stored = conn.execute("SELECT size FROM objects WHERE digest=?", (item.sha256,)).fetchone()
    if stored is not None:
        if stored[0] != item.size_bytes:
            raise ManifestError(f"corrupt store size: {item.sha256}")
        _read_object(conn, item.sha256, item.size_bytes)
        return 0
    conn.execute("INSERT INTO objects VALUES (?, ?)", (item.sha256, item.size_bytes))
    digest = hashlib.sha256()
    size = 0
    with _member(root, item.path).open("rb") as stream:
        for seq, chunk in enumerate(iter(lambda: stream.read(CHUNK_BYTES), b"")):
            size += len(chunk)
            if size > item.size_bytes:
                raise ManifestError(f"source changed during import: {item.path}")
            digest.update(chunk)
            conn.execute("INSERT INTO chunks VALUES (?, ?, ?)", (item.sha256, seq, chunk))
    if size != item.size_bytes or digest.hexdigest() != item.sha256:
        raise ManifestError(f"source changed during import: {item.path}")
    return size


def _manifest(raw, digest):
    if hashlib.sha256(raw).hexdigest() != digest:
        raise ManifestError(f"corrupt store manifest: {digest}")
    data = _load_json(raw)
    members = [_file(f) for f in data["files"] if set(f["phases"]) != {"build"}]
    return data, members


def add_variant(
    store: str | Path, manifest: str | Path, *, expected_sha256: str | None = None
) -> dict:
    """Verify the source and commit the manifest and previously absent deployment objects."""
    path = Path(manifest)
    bundle = verify_bundle(path, expected_sha256=expected_sha256)
    with _database(store, write=True) as conn:
        with path.open("rb") as stream:
            raw = stream.read(MAX_MANIFEST_BYTES + 1)
        _, files = _manifest(raw, bundle.manifest_sha256)
        if not files:
            raise ManifestError("variant has no deployable objects")
        if any(i.path.split("/")[0].casefold() == "manifest.json" for i in files):
            raise ManifestError("deployment object collides with manifest.json")
        unique = {i.sha256: i for i in files}
        additional = sum(_insert_object(conn, path.parent, i) for i in unique.values())
        prior = conn.execute(
            "SELECT manifest FROM variants WHERE digest=?", (bundle.manifest_sha256,)
        ).fetchone()
        if prior is None:
            conn.execute("INSERT INTO variants VALUES (?, ?)", (bundle.manifest_sha256, raw))
        elif prior[0] != raw:
            raise ManifestError("corrupt store manifest")
    return {
        "schema": "weightspace-store-add/v1",
        "manifest_sha256": bundle.manifest_sha256,
        "cold_transfer_bytes": sum(i.size_bytes for i in unique.values()),
        "additional_transfer_bytes": additional,
    }


def store_inventory(store: str | Path) -> dict:
    """Read one consistent snapshot, rehash each object and count distinct referencing variants."""
    objects = []
    variants = []
    references = Counter()
    with _database(store) as conn:
        for digest, raw in conn.execute("SELECT digest, manifest FROM variants ORDER BY digest"):
            _, files = _manifest(raw, digest)
            members = {i.sha256: i.size_bytes for i in files}
            references.update(members.keys())
            variants.append(
                {
                    "manifest_sha256": digest,
                    "objects": sorted(members),
                    "cold_transfer_bytes": sum(members.values()),
                }
            )
        for digest, size in conn.execute("SELECT digest, size FROM objects ORDER BY digest"):
            _read_object(conn, digest, size)
            objects.append(
                {"sha256": digest, "size_bytes": size, "references": references.pop(digest, 0)}
            )
        if references:
            raise ManifestError("missing store object referenced by a variant")
    return {
        "schema": "weightspace-store-inventory/v1",
        "objects": objects,
        "variants": variants,
        "unique_bytes": sum(o["size_bytes"] for o in objects),
    }


def restore_variant(store: str | Path, manifest_sha256: str, destination: str | Path) -> Path:
    """Atomically restore a verified deployment closure to a new directory."""
    digest = _digest(manifest_sha256, "variant")
    target = Path(destination)
    with _database(store) as conn:
        if target.exists():
            raise ManifestError("restore destination already exists")
        row = conn.execute("SELECT manifest FROM variants WHERE digest=?", (digest,)).fetchone()
        if row is None:
            raise ManifestError("unknown store variant")
        data, files = _manifest(row[0], digest)
        target.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(dir=target.parent) as scratch:
            root = Path(scratch) / "variant"
            root.mkdir()
            for item in files:
                path = root / item.path
                path.parent.mkdir(parents=True, exist_ok=True)
                with path.open("xb") as stream:
                    _read_object(conn, item.sha256, item.size_bytes, stream)
            body = row[0]
            if len(files) != len(data["files"]):
                data["files"] = [i.to_dict() for i in files]
                body = json.dumps(data, sort_keys=True, separators=(",", ":")).encode()
            (root / "manifest.json").write_bytes(body)
            verify_bundle(root / "manifest.json")
            root.rename(target)
    return target / "manifest.json"
