"""Add published-codec variants concurrently in separate installed CLI processes."""

from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
from pathlib import Path
import subprocess
import sys


def produce(root):
    import numpy as np
    from quantfit.weightspace import encode

    base = {"weight": np.arange(32, dtype="<f4")}
    root.mkdir(parents=True)
    for offset in (1, 2):
        encode(base, {"weight": base["weight"] + offset}, root / str(offset))


def cli(*args):
    return json.loads(
        subprocess.check_output(
            [sys.executable, "-I", "-m", "chimeraforge", "weightspace", *map(str, args)]
        )
    )


def consume(root):
    sources = [root / str(index) / "manifest.json" for index in (1, 2)]
    database = root / "variants.sqlite"
    with ThreadPoolExecutor(2) as pool:
        receipts = list(pool.map(lambda p: cli("store-add", p, database), sources))
    inventory = cli("store-inventory", database)
    actual = {}
    for source in sources:
        for file in json.loads(source.read_bytes())["files"]:
            if set(file["phases"]) == {"build"}:
                continue
            raw = (source.parent / file["path"]).read_bytes()
            key = hashlib.sha256(raw).hexdigest()
            actual[key] = (len(raw), actual.get(key, (0, 0))[1] + 1)
    assert sorted(count for _, count in actual.values()) == [1, 1, 2]
    assert {i["sha256"]: (i["size_bytes"], i["references"]) for i in inventory["objects"]} == actual
    total = sum(size for size, _ in actual.values())
    assert (
        inventory["unique_bytes"] == sum(r["additional_transfer_bytes"] for r in receipts) == total
    )
    for i, (receipt, source) in enumerate(zip(receipts, sources, strict=True)):
        restored = cli(
            "store-restore", database, receipt["manifest_sha256"], root / f"restored-{i}"
        )
        assert Path(restored["manifest"]).read_bytes() == source.read_bytes()
        cli("verify", restored["manifest"], "--expected-sha256", receipt["manifest_sha256"])


if __name__ == "__main__":
    {"produce": produce, "consume": consume}[sys.argv[1]](Path(sys.argv[2]))
