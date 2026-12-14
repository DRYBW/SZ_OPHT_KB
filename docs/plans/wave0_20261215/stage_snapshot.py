#!/usr/bin/env python3
"""Copy the data a core build reads into an immutable, content-addressed snapshot.

The earlier comparison pointed both sandboxes at `/mnt/D/EyeKB/{kb,clients}` by symlink. That
controls *which* data both sides read, but it does not preserve the data: a later run reads
whatever those directories hold then, so the experiment cannot be re-established from the record.

This script copies instead of linking, writes a per-file sha256 manifest, writes one tree hash over
the whole snapshot, and makes the result read-only. `build_sandbox.py` then points a sandbox at a
snapshot rather than at the live tree, so the comparison is reproducible from a named object.

Usage:
  stage_snapshot.py <src_root> <dest_dir> [--tag NAME]

Writes <dest_dir>/MANIFEST.json and <dest_dir>/TREE_SHA256.
"""
import hashlib
import json
import os
import shutil
import stat
import sys

PARTS = ["kb", "clients"]


def sha256_file(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def walk_files(root):
    for dirpath, _dirnames, filenames in os.walk(root):
        for fn in sorted(filenames):
            p = os.path.join(dirpath, fn)
            if os.path.isfile(p) and not os.path.islink(p):
                yield p


def main():
    if len(sys.argv) < 3:
        print(__doc__)
        sys.exit(2)
    src, dest = sys.argv[1], sys.argv[2]
    tag = "snapshot"
    for i, a in enumerate(sys.argv):
        if a == "--tag" and i + 1 < len(sys.argv):
            tag = sys.argv[i + 1]

    if os.path.exists(dest):
        raise SystemExit(f"{dest} already exists; snapshots are immutable, pick a new path")

    entries = []
    for part in PARTS:
        s = os.path.join(src, part)
        if not os.path.isdir(s):
            raise SystemExit(f"missing source directory: {s}")
        d = os.path.join(dest, part)
        shutil.copytree(s, d, symlinks=False, copy_function=shutil.copyfile)
        for p in walk_files(d):
            rel = os.path.relpath(p, dest)
            entries.append({"path": rel, "sha256": sha256_file(p),
                            "bytes": os.path.getsize(p)})

    entries.sort(key=lambda e: e["path"])
    tree_hash = hashlib.sha256(
        "".join(f'{e["sha256"]}  {e["path"]}\n' for e in entries).encode()
    ).hexdigest()
    manifest = {"tag": tag, "source_root": os.path.abspath(src), "parts": PARTS,
                "n_files": len(entries), "total_bytes": sum(e["bytes"] for e in entries),
                "tree_sha256": tree_hash, "files": entries}
    with open(os.path.join(dest, "MANIFEST.json"), "w", encoding="utf-8") as f:
        json.dump(manifest, f, ensure_ascii=False, indent=1)
    with open(os.path.join(dest, "TREE_SHA256"), "w", encoding="utf-8") as f:
        f.write(tree_hash + "\n")

    # make read-only after the manifest is written, so a later step cannot silently edit it
    for dirpath, dirnames, filenames in os.walk(dest):
        for fn in filenames:
            p = os.path.join(dirpath, fn)
            os.chmod(p, stat.S_IRUSR | stat.S_IRGRP | stat.S_IROTH)
        os.chmod(dirpath, stat.S_IRUSR | stat.S_IXUSR | stat.S_IRGRP | stat.S_IXGRP)

    print(f"snapshot   {dest}")
    print(f"tag        {tag}")
    print(f"files      {len(entries)}")
    print(f"bytes      {manifest['total_bytes']:,}")
    print(f"tree_sha256 {tree_hash}")


if __name__ == "__main__":
    main()