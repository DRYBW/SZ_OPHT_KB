#!/usr/bin/env python3
"""Assemble the release archive of tree assets.

For every registered tree this copies the two files the engine needs into a
staging directory laid out exactly as the registry expects, so the archive can be
unpacked straight into ``EYEKB_TREE_HOME``:

  <staging>/<registry precomp path>                 precomputed statistics
  <staging>/<marker directory>/reference_markers.h5 reference markers

It also writes MANIFEST.tsv into the staging root with the relative path, size
and sha256 of every file, so an unpacked archive can be checked without the
original.

Usage
  python package_assets.py --out <staging dir> [--zip <archive path>]
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import os
import shutil
import subprocess
import sys
import zipfile

W = os.path.dirname(os.path.abspath(__file__))
if W not in sys.path:
    sys.path.insert(0, W)

import tree_registry as TQ  # noqa: E402


def sha256(path, chunk=1 << 20):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for block in iter(lambda: fh.read(chunk), b""):
            h.update(block)
    return h.hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True, help="staging directory")
    ap.add_argument("--zip", default=None, help="also write this archive")
    ap.add_argument("--skip-existing", action="store_true",
                    help="keep files already present in the staging directory")
    a = ap.parse_args()

    home = TQ.TREE_HOME
    rows = TQ.load_registry()
    os.makedirs(a.out, exist_ok=True)

    manifest = []
    for row in rows:
        tid = row["tree_id"]
        precomp = row["precomp"]
        # use the canonical mapping, not the checkout override: the staging tree
        # must mirror the internal layout, not this directory
        mdir = TQ.resolve_path(TQ._MARKERS_REL.get(tid))
        marker = os.path.join(mdir, "reference_markers.h5") if mdir else None
        if not (precomp and os.path.exists(precomp)):
            raise SystemExit(f"{tid}: precomputed statistics not found: {precomp}")
        if not (marker and os.path.exists(marker)):
            raise SystemExit(f"{tid}: marker file not found: {marker}")

        for src, label in ((precomp, "precomputed"), (marker, "markers")):
            rel = os.path.relpath(src, home)
            if rel.startswith(".."):
                raise SystemExit(f"{tid}: {label} at {src} is outside TREE_HOME={home}")
            dst = os.path.join(a.out, rel)
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            if not (a.skip_existing and os.path.exists(dst)
                    and os.path.getsize(dst) == os.path.getsize(src)):
                shutil.copyfile(src, dst)
            manifest.append({"tree_id": tid, "kind": label, "path": rel,
                             "size": os.path.getsize(src), "sha256": sha256(src)})
            print(f"  {tid:22s} {label:11s} {os.path.getsize(src)/1e6:8.1f} MB  {rel}",
                  flush=True)

    mpath = os.path.join(a.out, "MANIFEST.tsv")
    with open(mpath, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=["tree_id", "kind", "path", "size", "sha256"],
                           delimiter="\t", lineterminator="\n")
        w.writeheader()
        w.writerows(manifest)

    total = sum(m["size"] for m in manifest)
    print(f"\n{len(rows)} trees, {len(manifest)} files, {total/1e6:.1f} MB staged in {a.out}")

    if a.zip:
        print(f"writing {a.zip} ...", flush=True)
        with zipfile.ZipFile(a.zip, "w", compression=zipfile.ZIP_STORED, allowZip64=True) as z:
            for m in manifest:
                z.write(os.path.join(a.out, m["path"]), m["path"])
            z.write(mpath, "MANIFEST.tsv")
        print(f"archive {os.path.getsize(a.zip)/1e6:.1f} MB  sha256={sha256(a.zip)}")


if __name__ == "__main__":
    sys.exit(main())