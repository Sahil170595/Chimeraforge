"""Concurrent writers and actual durable object reuse."""

from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
import sqlite3

import pytest

from chimeraforge.weightspace import (
    ManifestError,
    add_variant,
    restore_variant,
    store_inventory,
    verify_bundle,
)


def variant(directory, extra):
    directory.mkdir()
    files = []
    for name, data, role, phases in [
        ("base", b"shared", "base", ["load"]),
        ("weights", extra, "adapter", ["load"]),
        ("donor", b"build only", "donor", ["build"]),
    ]:
        (directory / name).write_bytes(data)
        files.append(
            dict(
                path=name,
                sha256=hashlib.sha256(data).hexdigest(),
                size_bytes=len(data),
                role=role,
                phases=phases,
            )
        )
    manifest = directory / "manifest.json"
    manifest.write_text(
        json.dumps(
            dict(
                schema="weightspace-manifest/v1",
                codec={"id": "example-v1", "exact": True, "parameters": {}},
                files=files,
                tensors=[],
                identities={"target": files[1]["sha256"]},
            )
        )
    )
    return manifest


def test_concurrent_add_restore_and_isolated_corruption(tmp_path):
    db = tmp_path / "store.sqlite"
    manifests = [variant(tmp_path / "a", b"A"), variant(tmp_path / "b", b"BB")]
    with ThreadPoolExecutor(2) as pool:
        receipts = list(pool.map(lambda manifest: add_variant(db, manifest), manifests))
    assert sum(r["additional_transfer_bytes"] for r in receipts) == 9
    assert [r["cold_transfer_bytes"] for r in receipts] == [7, 8]
    inventory = store_inventory(db)
    assert inventory["unique_bytes"] == 9
    assert sorted(o["references"] for o in inventory["objects"]) == [1, 1, 2]
    assert add_variant(db, manifests[0])["additional_transfer_bytes"] == 0
    for i, receipt in enumerate(receipts):
        output = restore_variant(db, receipt["manifest_sha256"], tmp_path / f"restored-{i}")
        assert (
            verify_bundle(output).identities["target"]
            == verify_bundle(manifests[i]).identities["target"]
        )
        assert not (output.parent / "donor").exists()
    third = variant(tmp_path / "c", b"CCC")
    bad_digest = hashlib.sha256(b"CCC").hexdigest()
    with sqlite3.connect(db) as con:
        con.execute("INSERT INTO objects VALUES (?, ?)", (bad_digest, 3))
        con.execute("INSERT INTO chunks VALUES (?, 0, ?)", (bad_digest, b"BAD"))
    with pytest.raises(ManifestError, match="corrupt"):
        add_variant(db, third)
    with pytest.raises(ManifestError, match="corrupt"):
        store_inventory(db)
    for i, receipt in enumerate(receipts):
        verify_bundle(restore_variant(db, receipt["manifest_sha256"], tmp_path / f"after-{i}"))
