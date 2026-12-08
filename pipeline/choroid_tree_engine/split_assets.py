#!/usr/bin/env python3
"""Split the staged tree assets into one archive per tree.

A single archive of the whole set is fragile over a slow link: one connection has
to stay alive for the entire transfer. One archive per tree keeps each transfer
short, and lets someone fetch only the trees they actually use.

Each archive carries the files at their registry-relative paths, so every one of
them unpacks into EYEKB_TREE_HOME independently:

  plans/.../<precomp>.h5
  plans/.../<marker dir>/reference_markers.h5
  MANIFEST.tsv              (this tree only)

Usage
  python split_assets.py --staging <dir> --out <dir>
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import os
import sys
import zipfile

W = os.path.dirname(os.path.abspath(__file__))
if W not in sys.path:
    sys.path.insert(0, W)


def sha256(path, chunk=1 << 20):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for block in iter(lambda: fh.read(chunk), b""):
            h.update(block)
    return h.hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--staging", required=True, help="directory made by package_assets.py")
    ap.add_argument("--out", required=True, help="where to write the per-tree archives")
    a = ap.parse_args()

    rows = []
    with open(os.path.join(a.staging, "MANIFEST.tsv"), newline="") as fh:
        for r in csv.DictReader(fh, delimiter="\t"):
            rows.append(r)

    by_tree = {}
    for r in rows:
        by_tree.setdefault(r["tree_id"], []).append(r)

    os.makedirs(a.out, exist_ok=True)
    index = []
    for tid in sorted(by_tree):
        entries = by_tree[tid]
        name = f"tree-{tid}.zip"
        dest = os.path.join(a.out, name)
        with zipfile.ZipFile(dest, "w", compression=zipfile.ZIP_STORED, allowZip64=True) as z:
            for e in entries:
                z.write(os.path.join(a.staging, e["path"]), e["path"])
            # this tree's own manifest, written as bytes so it is one file among the rest
            lines = ["tree_id\tkind\tpath\tsize\tsha256"]
            for e in entries:
                lines.append("\t".join([e["tree_id"], e["kind"], e["path"],
                                        str(e["size"]), e["sha256"]]))
            z.writestr("MANIFEST.tsv", "\n".join(lines) + "\n")
        size = os.path.getsize(dest)
        index.append({"asset": name, "tree_id": tid, "bytes": size,
                      "sha256": sha256(dest)})
        print(f"  {name:34s} {size/1e6:8.1f} MB", flush=True)

    with open(os.path.join(a.out, "ASSET_INDEX.tsv"), "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=["asset", "tree_id", "bytes", "sha256"],
                           delimiter="\t", lineterminator="\n")
        w.writeheader()
        w.writerows(index)
    total = sum(i["bytes"] for i in index)
    print(f"\n{len(index)} archives, {total/1e6:.1f} MB total")


if __name__ == "__main__":
    sys.exit(main())