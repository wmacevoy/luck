#!/usr/bin/env python3
"""Fetch MNIST and keep the 1s and 7s (ml/digits, DATASHEET-mnist.md).

Training files go to ml/digits/data/raw/ (untracked). Test files go straight
to the holdout, ../luck-holdout/digits/ beside the repository, and are never
written inside it (PLAN_v1, Split). Each directory gets a MANIFEST.json with
the URL, the time of the pull (UTC), and the SHA-256 of every file.

    pixi run -e test python ml/digits/fetch.py

Idempotent: a file already present with a recorded checksum is not fetched
again; a checksum that changes is an error.
"""

import gzip
import hashlib
import json
import pathlib
import sys
import urllib.request
from datetime import datetime, timezone

import numpy as np

MIRROR = "https://ossci-datasets.s3.amazonaws.com/mnist/"
HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parents[1]
RAW = HERE / "data" / "raw"
DERIVED = HERE / "data" / "derived"
HOLDOUT = REPO.parent / "luck-holdout" / "digits"
FILES = {
    RAW: ("train-images-idx3-ubyte.gz", "train-labels-idx1-ubyte.gz"),
    HOLDOUT: ("t10k-images-idx3-ubyte.gz", "t10k-labels-idx1-ubyte.gz"),
}
KEEP = (1, 7)
# DATASHEET-mnist.md, Columns: expected counts, asserted here (to verify).
EXPECT = {RAW: {1: 6742, 7: 6265}, HOLDOUT: 2163}


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def idx(path):
    """Read an IDX file (gzip): labels as uint8 vector, images as n x 784."""
    with gzip.open(path, "rb") as f:
        data = f.read()
    magic = int.from_bytes(data[:4], "big")
    if magic == 2049:
        n = int.from_bytes(data[4:8], "big")
        return np.frombuffer(data, np.uint8, n, 8)
    if magic == 2051:
        n, r, c = (int.from_bytes(data[i:i + 4], "big") for i in (4, 8, 12))
        return np.frombuffer(data, np.uint8, n * r * c, 16).reshape(n, r * c)
    raise ValueError(f"{path}: not an IDX file (magic {magic})")


def fetch(where, names):
    where.mkdir(parents=True, exist_ok=True)
    man_path = where / "MANIFEST.json"
    man = json.loads(man_path.read_text()) if man_path.exists() else {"files": {}}
    changed = False
    for name in names:
        dest = where / name
        if not dest.exists():
            url = MIRROR + name
            print(f"fetch {url} -> {dest}")
            with urllib.request.urlopen(url, timeout=60) as r:
                dest.write_bytes(r.read())
            dest.chmod(0o444)
            man["files"][name] = {"url": url, "sha256": sha256(dest),
                                  "pulled": datetime.now(timezone.utc).isoformat(timespec="seconds")}
            changed = True
        elif name in man["files"] and sha256(dest) != man["files"][name]["sha256"]:
            sys.exit(f"{dest}: checksum differs from MANIFEST.json")
    if changed:
        if man_path.exists():
            man_path.chmod(0o644)
        man_path.write_text(json.dumps(man, indent=2) + "\n")
        man_path.chmod(0o444)
    return man


def keep(where, img, lab, out, dest):
    """Filter to 1s and 7s; save as npz (in dest) with the original indices."""
    x, y = idx(where / img), idx(where / lab)
    dest.mkdir(parents=True, exist_ok=True)
    sel = np.isin(y, KEEP)
    np.savez_compressed(dest / out, x=x[sel], y=(y[sel] == 7).astype(np.int8),
                        index=np.flatnonzero(sel))
    return y[sel]


def main():
    for where, names in FILES.items():
        fetch(where, names)
    y = keep(RAW, *FILES[RAW], "train17.npz", DERIVED)
    counts = {k: int(np.sum(y == k)) for k in KEEP}
    assert counts == EXPECT[RAW], f"train counts {counts} != datasheet {EXPECT[RAW]}"
    # The holdout: only its total is checked, so its class balance is not looked at here.
    n = len(keep(HOLDOUT, *FILES[HOLDOUT], "test17.npz", HOLDOUT))
    assert n == EXPECT[HOLDOUT], f"holdout count {n} != datasheet {EXPECT[HOLDOUT]}"
    print(f"train: {counts[1]} ones, {counts[7]} sevens, in {RAW}")
    print(f"holdout: {n} images, in {HOLDOUT}")


if __name__ == "__main__":
    main()
